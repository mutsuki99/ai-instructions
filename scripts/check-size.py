#!/usr/bin/env python3
"""ファイル肥大化チェック（soft/hard 閾値）。"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import tiktoken

ROOT = Path(os.environ.get("CHECK_ROOT", Path(__file__).resolve().parent.parent))
CONFIG_PATH = Path(os.environ.get("CHECK_CONFIG_PATH", ROOT / "policy" / "checks.json"))
MODEL_NAME = "gpt-5"
NEAR_SOFT_MARGIN_PERCENT = 5.0


def load_config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"[ERROR] 設定ファイルが見つかりません: {CONFIG_PATH}")
        sys.exit(2)


def resolve_encoder():
    try:
        return tiktoken.encoding_for_model(MODEL_NAME)
    except KeyError:
        return tiktoken.get_encoding("o200k_base")


def count_metrics(text: str, encoder) -> dict[str, int]:
    return {
        "lines": len(text.splitlines()),
        "token_count": len(encoder.encode(text)),
    }


def section_suggestions(path: Path, text: str) -> list[str]:
    lines = text.splitlines()
    heads: list[tuple[int, str]] = []
    in_code_block = False
    for i, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if line.startswith("## "):
            heads.append((i, line[3:].strip()))

    if not heads:
        return [
            "見出し（`##`）が少ないため、責務ごとにセクションを分割してください。",
            "必要なら新規 `topics/<category>/<topic>.md` へ移し、README/core の一覧も同時更新してください。",
        ]

    spans: list[tuple[int, str]] = []
    for idx, (start, title) in enumerate(heads):
        end = heads[idx + 1][0] - 1 if idx + 1 < len(heads) else len(lines)
        span = max(0, end - start + 1)
        spans.append((span, title))

    spans.sort(reverse=True)
    top = spans[:2]
    msg = [
        "長いセクションを優先して整理すると効果的です。",
    ]
    for span, title in top:
        msg.append(f"候補: `## {title}`（約 {span} 行）")
    return msg


def check_aggregate_limits(
    config: dict,
    encoder,
    errors: list[str],
    warnings: list[str],
) -> None:
    rules = config.get("aggregate_limits", [])
    for rule in rules:
        files = rule.get("files", [])
        metrics = {"lines": 0, "token_count": 0}
        missing_files: list[str] = []

        for rel in files:
            path = ROOT / rel
            if not path.is_file():
                missing_files.append(rel)
                continue
            text = path.read_text(encoding="utf-8")
            counted = count_metrics(text, encoder)
            for key in metrics:
                metrics[key] += counted.get(key, 0)

        for rel in missing_files:
            errors.append(
                f"aggregate={rule.get('name', 'unnamed')}: ファイルが見つかりません: {rel}"
            )

        soft = rule.get("soft", {})
        hard = rule.get("hard", {})
        keys = set(soft.keys()) | set(hard.keys())
        ordered_keys = sorted(keys, key=lambda k: ({"lines": 0, "token_count": 1}.get(k, 99), k))
        for key in ordered_keys:
            if key not in metrics:
                warnings.append(
                    f"aggregate={rule.get('name', 'unnamed')}: 未対応の指標 `{key}` が設定されています"
                )
                continue
            value = metrics[key]
            h = hard.get(key)
            s = soft.get(key)
            if h is not None and value > h:
                errors.append(
                    f"aggregate={rule.get('name', 'unnamed')}: {key}={value} が hard={h} を超過"
                )
            elif s is not None and value > s:
                warnings.append(
                    f"aggregate={rule.get('name', 'unnamed')}: {key}={value} が soft={s} を超過"
                )
            elif s is not None and value <= s and key == "token_count" and s > 0:
                remaining = s - value
                margin_percent = (remaining / s) * 100
                if margin_percent < NEAR_SOFT_MARGIN_PERCENT:
                    warnings.append(
                        f"aggregate={rule.get('name', 'unnamed')}: {key}={value} が soft={s} まで残り "
                        f"{remaining}t ({margin_percent:.1f}%)、soft 直前に到達"
                    )


def main() -> int:
    config = load_config()
    rules = config.get("size_limits", [])
    encoder = resolve_encoder()

    # ルール順に適用し、同一ファイルは最初にマッチしたルールを使う
    matched: dict[Path, dict] = {}
    for rule in rules:
        for path in sorted(ROOT.glob(rule["glob"])):
            if path.is_file() and path not in matched:
                matched[path] = rule

    print("=== サイズチェック ===")
    print(f"[INFO] token_count は `{MODEL_NAME}`（encoding: {encoder.name}）で算出します。")

    errors: list[str] = []
    warnings: list[str] = []
    suggestion_map: dict[str, list[str]] = {}

    for path in sorted(matched):
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        metrics = count_metrics(text, encoder)
        rule = matched[path]
        soft = rule.get("soft", {})
        hard = rule.get("hard", {})

        triggered = False
        keys = set(soft.keys()) | set(hard.keys())
        ordered_keys = sorted(keys, key=lambda k: ({"lines": 0, "token_count": 1}.get(k, 99), k))
        for key in ordered_keys:
            if key not in metrics:
                warnings.append(
                    f"{rel}: 未対応の指標 `{key}` が設定されています（rule={rule.get('name', rule['glob'])}）"
                )
                continue
            value = metrics[key]
            h = hard.get(key)
            s = soft.get(key)

            if h is not None and value > h:
                errors.append(
                    f"{rel}: {key}={value} が hard={h} を超過（rule={rule.get('name', rule['glob'])}）"
                )
                triggered = True
            elif s is not None and value > s:
                warnings.append(
                    f"{rel}: {key}={value} が soft={s} を超過（rule={rule.get('name', rule['glob'])}）"
                )
                triggered = True

        if triggered:
            suggestion_map[rel] = section_suggestions(path, text)

    check_aggregate_limits(
        config=config,
        encoder=encoder,
        errors=errors,
        warnings=warnings,
    )

    if not errors and not warnings:
        print("[OK] すべてのファイルが閾値内です。")
        return 0

    for msg in errors:
        print(f"[ERROR] {msg}")
    for msg in warnings:
        print(f"[WARN] {msg}")

    if suggestion_map:
        print("\n--- 整理/分割の提案 ---")
        for rel, suggestions in suggestion_map.items():
            print(f"[提案] {rel}")
            for s in suggestions:
                print(f"  - {s}")

    if errors:
        print(f"\n結果: 失敗（ERROR {len(errors)}件, WARN {len(warnings)}件）")
        return 1

    print(f"\n結果: 成功（WARN {len(warnings)}件）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
