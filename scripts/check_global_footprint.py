#!/usr/bin/env python3
"""グローバルルールの増減を監視する。"""

from __future__ import annotations

import json
import os
from pathlib import Path

import tiktoken

ROOT = Path(os.environ.get("CHECK_ROOT", Path(__file__).resolve().parent.parent))
BASELINE_PATH = Path(
    os.environ.get("CHECK_BASELINE_PATH", ROOT / "policy" / "global-footprint-baseline.json")
)
CONFIG_PATH = Path(os.environ.get("CHECK_CONFIG_PATH", ROOT / "policy" / "checks.json"))
MODEL_NAME = "gpt-5"
TARGET_GLOBS = ("core.md", "topics/**/*.md", "entrypoints/*.md")
KNOWN_GROUPS = ("core", "topics", "entrypoints", "all")
NEAR_SOFT_MARGIN_PERCENT = 5.0


def resolve_encoder():
    try:
        return tiktoken.encoding_for_model(MODEL_NAME)
    except KeyError:
        return tiktoken.get_encoding("o200k_base")


def collect_metrics() -> dict:
    encoder = resolve_encoder()
    files: dict[str, dict[str, int]] = {}
    seen: set[Path] = set()

    for pattern in TARGET_GLOBS:
        for path in sorted(ROOT.glob(pattern)):
            if not path.is_file() or path in seen:
                continue
            seen.add(path)
            rel = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            files[rel] = {
                "lines": len(text.splitlines()),
                "token_count": len(encoder.encode(text)),
            }

    def summarize(paths: list[str]) -> dict[str, int]:
        return {
            "file_count": len(paths),
            "lines": sum(files[p]["lines"] for p in paths),
            "token_count": sum(files[p]["token_count"] for p in paths),
        }

    core_paths = [p for p in files if p == "core.md"]
    topic_paths = [p for p in files if p.startswith("topics/")]
    entry_paths = [p for p in files if p.startswith("entrypoints/")]
    all_paths = sorted(files.keys())

    return {
        "model": MODEL_NAME,
        "files": files,
        "groups": {
            "core": summarize(core_paths),
            "topics": summarize(topic_paths),
            "entrypoints": summarize(entry_paths),
            "all": summarize(all_paths),
        },
    }


def compare(baseline: dict, current: dict) -> list[str]:
    msgs: list[str] = []

    b_files = set(baseline.get("files", {}).keys())
    c_files = set(current.get("files", {}).keys())

    added = sorted(c_files - b_files)
    removed = sorted(b_files - c_files)
    if added:
        msgs.append(f"ファイル追加: {', '.join(added)}")
    if removed:
        msgs.append(f"ファイル削除: {', '.join(removed)}")

    for group in ("core", "topics", "entrypoints", "all"):
        b = baseline.get("groups", {}).get(group, {})
        c = current.get("groups", {}).get(group, {})
        for key in ("file_count", "lines", "token_count"):
            bv = int(b.get(key, 0))
            cv = int(c.get(key, 0))
            delta = cv - bv
            if delta:
                sign = "+" if delta > 0 else ""
                msgs.append(f"{group}.{key}: {bv} -> {cv} ({sign}{delta})")

    return msgs


def load_config() -> dict:
    """policy/checks.json を読み込む。存在しない場合は空 dict を返す。"""
    if not CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def evaluate_group_limits(
    config: dict,
    current: dict,
    errors: list[str],
    warnings: list[str],
) -> None:
    """policy/checks.json の group_limits を評価し、errors/warnings に追記する。

    既存の baseline 差分監視とは独立した絶対ガード。
    """
    rules = config.get("group_limits", [])
    if not isinstance(rules, list):
        return

    groups = current.get("groups", {})

    for rule in rules:
        name = rule.get("name", "unnamed")
        group = rule.get("group")
        soft = rule.get("soft", {})
        hard = rule.get("hard", {})

        if group not in KNOWN_GROUPS:
            errors.append(
                f"[group_limits] {name}: unknown group `{group}` (expected one of {list(KNOWN_GROUPS)})"
            )
            continue

        if not isinstance(soft, dict) or not isinstance(hard, dict):
            errors.append(f"[group_limits] {name}: invalid soft/hard 定義")
            continue

        keys = set(soft.keys()) | set(hard.keys())
        if not keys:
            warnings.append(f"[group_limits] {name}: missing threshold (soft/hard 共に未定義)")
            continue

        current_metrics = groups.get(group, {})
        for key in sorted(keys):
            s = soft.get(key)
            h = hard.get(key)

            # spec §6: soft / hard 不在は WARN で missing threshold を報告
            # 片方でも欠落していたら警告し、該当 key の閾値判定はスキップ
            if s is None or h is None:
                soft_repr = "absent" if s is None else s
                hard_repr = "absent" if h is None else h
                warnings.append(
                    f"[group_limits] {name}: missing threshold "
                    f"({key}: soft={soft_repr}, hard={hard_repr})"
                )
                continue

            if s > h:
                errors.append(
                    f"[group_limits] {name}: invalid limits, soft={s} > hard={h} ({key})"
                )
                continue

            value = current_metrics.get(key)
            if value is None:
                warnings.append(
                    f"[group_limits] {name}: 集計に `{key}` が存在しません"
                )
                continue

            if value > h:
                errors.append(
                    f"[group_limits] {name}: current={value}t が hard={h} を超過 ({key})"
                )
            elif value > s:
                warnings.append(
                    f"[group_limits] {name}: current={value}t が soft={s} を超過 ({key})"
                )
            else:
                # 残マージン WARN: token_count 指標のみ対象
                if key == "token_count" and s > 0:
                    remaining = s - value
                    margin_percent = (remaining / s) * 100
                    if margin_percent < NEAR_SOFT_MARGIN_PERCENT:
                        warnings.append(
                            f"[group_limits] {name}: current={value}t が soft={s} まで残り "
                            f"{remaining}t ({margin_percent:.1f}%)、soft 直前に到達"
                        )


def main() -> int:
    print("=== グローバルルール増減モニタ ===")

    config = load_config()
    current = collect_metrics()

    errors: list[str] = []
    warnings: list[str] = []

    # group_limits は baseline 差分の有無と独立に評価する
    evaluate_group_limits(config, current, errors, warnings)

    for msg in errors:
        print(f"[ERROR] {msg}")
    for msg in warnings:
        print(f"[WARN]  {msg}")

    if not BASELINE_PATH.exists():
        print(f"[ERROR] ベースラインが見つかりません: {BASELINE_PATH}")
        print("[INFO] まず `uv run python scripts/update_global_footprint_baseline.py` を実行してください。")
        return 1

    baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    baseline_model = baseline.get("model")
    current_model = current.get("model")
    if baseline_model != current_model:
        print(
            "[ERROR] tokenizer model 不一致: "
            f"baseline={baseline_model!r}, current={current_model!r}"
        )
        print("[INFO] model を確認し、承認済みの baseline 再計算を行ってください。")
        return 1
    changes = compare(baseline, current)

    if changes:
        for msg in changes:
            print(f"[WARN] {msg}")
        print("\n[INFO] 変更が意図通りなら、`uv run python scripts/update_global_footprint_baseline.py` でベースラインを更新してください（AI 自動実行禁止、ユーザー明示承認必須）。")
    elif not errors and not warnings:
        print("[OK] ベースラインとの差分はありません。")

    if errors:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
