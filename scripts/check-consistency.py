#!/usr/bin/env python3
"""ルールドキュメントの整合性チェック。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "policy" / "checks.json"


class CheckResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def load_config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"[ERROR] 設定ファイルが見つかりません: {CONFIG_PATH}")
        sys.exit(2)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def iter_globbed_files(globs: Iterable[str]) -> list[Path]:
    files: set[Path] = set()
    for pattern in globs:
        files.update(ROOT.glob(pattern))
    return sorted(p for p in files if p.is_file())


def check_required_files(config: dict, result: CheckResult) -> None:
    for rel in config.get("required_files", []):
        path = ROOT / rel
        if not path.exists():
            result.error(f"必須ファイルが存在しません: {rel}")


def check_registered_topic_files(config: dict, result: CheckResult) -> None:
    """topics 配下の Markdown が required_files に明示登録されているか確認する。"""
    registered = {
        rel
        for rel in config.get("required_files", [])
        if rel.startswith("topics/") and rel.endswith(".md")
    }
    actual = {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "topics").glob("**/*.md")
        if path.is_file()
    }
    for rel in sorted(actual - registered):
        result.error(f"topics の Markdown が required_files 未登録です: {rel}")


def check_must_include(config: dict, result: CheckResult) -> None:
    for rule in config.get("must_include", []):
        rule_name = rule.get("name", "must_include")
        rel = rule["file"]
        path = ROOT / rel
        if not path.exists():
            result.error(f"[{rule_name}] 対象ファイルが存在しません: {rel}")
            continue

        text = read_text(path)
        for pat in rule.get("patterns", []):
            if pat not in text:
                result.error(f"[{rule_name}] 必須パターンが不足: {rel} -> {pat}")


def check_codex_app_sync(config: dict, result: CheckResult) -> None:
    for rule in config.get("codex_app_sync", []):
        rule_name = rule.get("name", "codex_app_sync")
        entrypoint_rel = rule["entrypoint"]
        entrypoint_path = ROOT / entrypoint_rel
        if not entrypoint_path.exists():
            result.error(f"[{rule_name}] entrypoint が存在しません: {entrypoint_rel}")
            continue

        entrypoint_text = read_text(entrypoint_path)
        for keyword in rule.get("required_keywords", []):
            if keyword not in entrypoint_text:
                result.error(
                    f"[{rule_name}] required_keywords が不足: "
                    f"{entrypoint_rel} -> {keyword}"
                )

        source_markers = rule.get("source_markers", {})
        for source_rel in rule.get("sources", []):
            source_path = ROOT / source_rel
            if not source_path.exists():
                result.error(f"[{rule_name}] source が存在しません: {source_rel}")
                continue

            markers = source_markers.get(source_rel, [])
            if not markers:
                result.warn(
                    f"[{rule_name}] source_markers が未定義です: {source_rel}"
                )
                continue
            for marker in markers:
                if marker not in entrypoint_text:
                    result.error(
                        f"[{rule_name}] source marker が不足: "
                        f"{source_rel} -> {entrypoint_rel} -> {marker}"
                    )


def check_forbidden_patterns(config: dict, result: CheckResult) -> None:
    for rule in config.get("forbidden_patterns", []):
        rule_name = rule.get("name", "forbidden_patterns")
        allow_regexes = [re.compile(p) for p in rule.get("allow_if_line_matches", [])]
        targets = iter_globbed_files(rule.get("globs", []))

        for path in targets:
            rel = path.relative_to(ROOT).as_posix()
            for i, line in enumerate(read_text(path).splitlines(), start=1):
                for pat in rule.get("patterns", []):
                    if pat in line:
                        if any(rx.search(line) for rx in allow_regexes):
                            continue
                        result.error(
                            f"[{rule_name}] 禁止パターンを検出: {rel}:{i} -> {pat}"
                        )


def check_reference_paths(config: dict, result: CheckResult) -> None:
    for rule in config.get("reference_checks", []):
        rule_name = rule.get("name", "reference_checks")
        extract_regexes = [re.compile(p) for p in rule.get("extract_patterns", [])]
        targets = iter_globbed_files(rule.get("globs", []))

        for path in targets:
            rel = path.relative_to(ROOT).as_posix()
            for i, line in enumerate(read_text(path).splitlines(), start=1):
                for regex in extract_regexes:
                    for match in regex.finditer(line):
                        ref = match.groupdict().get("path", match.group(0))
                        ref_path = ROOT / ref
                        if ref_path.exists():
                            continue
                        result.error(
                            f"[{rule_name}] 参照先が存在しません: {rel}:{i} -> {ref}"
                        )


def _extract_readme_topic_dirs(readme_text: str) -> set[str]:
    """README からトピックのサブディレクトリ名を抽出する。

    以下の形式に対応:
    - リスト形式: `- `topics/git/` … Git 運用`
    - 表形式:     `| `topics/git/` | Git 運用 | ... |`
    """
    return set(
        re.findall(
            r"`topics/([a-z][a-z0-9_-]*)/?`",
            readme_text,
        )
    )


def _extract_core_topic_dirs(core_text: str) -> set[str]:
    """core.md の Index からトピックのサブディレクトリ名を抽出する。

    `- topics/git/ … Git 運用` や
    `- `topics/git/workflow.md` … Git 運用の入口` のような参照を想定。
    """
    return set(
        re.findall(
            r"^-\s+`?topics/([a-z][a-z0-9_-]*)/(?:[^`\s]+)?`?(?:\s+[：:….].*)?\s*$",
            core_text,
            flags=re.MULTILINE,
        )
    )


def check_topic_indexes(config: dict, result: CheckResult) -> None:
    idx_cfg = config.get("index_checks", {})
    topics_dir = ROOT / idx_cfg.get("topics_dir", "topics")
    readme_file = ROOT / idx_cfg.get("readme_file", "README.md")
    core_file = ROOT / idx_cfg.get("core_file", "core.md")

    if not topics_dir.exists():
        result.error(f"topics ディレクトリが見つかりません: {topics_dir.relative_to(ROOT)}")
        return

    # topics/ 直下のサブディレクトリ（.md を含むもの）を収集
    actual_dirs: set[str] = set()
    for child in sorted(topics_dir.iterdir()):
        if child.is_dir() and any(child.rglob("*.md")):
            actual_dirs.add(child.name)

    # topics/ 直下に直接 .md ファイルが残っていないか確認
    stray_files = sorted(p.name for p in topics_dir.glob("*.md") if p.is_file())
    if stray_files:
        result.error(
            f"topics/ 直下に .md ファイルが残っています（サブディレクトリへ移動してください）: "
            f"{', '.join(stray_files)}"
        )

    nested_files = sorted(
        path.relative_to(topics_dir).as_posix()
        for path in topics_dir.glob("**/*.md")
        if path.is_file() and len(path.relative_to(topics_dir).parts) != 2
    )
    if nested_files:
        result.error(
            "topics/ はカテゴリ/ファイルの1段構成のみ許可し、2 段以上を禁止します: "
            f"{', '.join(nested_files)}"
        )

    if not readme_file.exists() or not core_file.exists():
        result.error("README.md または core.md が見つからないため index チェックを実行できません")
        return

    readme_dirs = _extract_readme_topic_dirs(read_text(readme_file))
    core_dirs = _extract_core_topic_dirs(read_text(core_file))

    for label, listed in (("README", readme_dirs), ("core", core_dirs)):
        missing = sorted(actual_dirs - listed)
        extra = sorted(listed - actual_dirs)
        if missing:
            result.error(f"{label} に未記載の topics サブディレクトリがあります: {', '.join(missing)}")
        if extra:
            result.error(f"{label} に実在しない topics サブディレクトリ記載があります: {', '.join(extra)}")


def check_spot_rules_contract(config: dict, result: CheckResult) -> None:
    """core.md の任意スポットルール読込と ignore を検査する。"""
    contract = config.get("spot_rules_contract")
    if not contract:
        return

    core_rel = contract["core_file"]
    core_file = ROOT / core_rel
    if not core_file.is_file():
        result.error(f"[spot_rules] core ファイルが存在しません: {core_rel}")
        return

    core_text = read_text(core_file)
    core_marker = contract["core_marker"]
    if core_marker not in core_text:
        result.error(f"[spot_rules] core に任意ファイルの参照がありません: {core_marker}")

    readme_rel = contract["readme_file"]
    readme_file = ROOT / readme_rel
    if not readme_file.is_file():
        result.error(f"[spot_rules] README が存在しません: {readme_rel}")
    elif contract["readme_marker"] not in read_text(readme_file):
        result.error(f"[spot_rules] README に任意ファイルの説明がありません: {contract['readme_marker']}")

    ignore_rel = contract["gitignore_file"]
    ignore_file = ROOT / ignore_rel
    ignore_pattern = contract["gitignore_pattern"]
    if not ignore_file.is_file():
        result.error(f"[spot_rules] ignore ファイルが存在しません: {ignore_rel}")
    elif ignore_pattern not in read_text(ignore_file).splitlines():
        result.error(f"[spot_rules] ルート限定 ignore 規則がありません: {ignore_pattern}")


def print_result(result: CheckResult) -> int:
    print("=== 整合性チェック ===")

    if not result.errors and not result.warnings:
        print("[OK] すべての整合性チェックを通過しました。")
        return 0

    for msg in result.errors:
        print(f"[ERROR] {msg}")
    for msg in result.warnings:
        print(f"[WARN] {msg}")

    if result.errors:
        print(f"\n結果: 失敗（ERROR {len(result.errors)}件, WARN {len(result.warnings)}件）")
        return 1

    print(f"\n結果: 成功（WARN {len(result.warnings)}件）")
    return 0


def main() -> int:
    config = load_config()
    result = CheckResult()

    check_required_files(config, result)
    check_registered_topic_files(config, result)
    check_must_include(config, result)
    check_codex_app_sync(config, result)
    check_forbidden_patterns(config, result)
    check_reference_paths(config, result)
    check_topic_indexes(config, result)
    check_spot_rules_contract(config, result)

    return print_result(result)


if __name__ == "__main__":
    raise SystemExit(main())
