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


def _extract_markdown_headings(text: str, *, min_level: int) -> list[str]:
    headings: list[str] = []
    for line in text.splitlines():
        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if not match:
            continue
        if len(match.group(1)) < min_level:
            continue
        heading = re.sub(r"\s+#+\s*$", "", match.group(2)).strip()
        if heading:
            headings.append(heading)
    return headings


def _normalize_for_partial_match(text: str) -> str:
    normalized = text.lower()
    normalized = re.sub(r"[`*_~\[\](){}<>「」『』【】]", "", normalized)
    normalized = re.sub(r"[\s:：/\\|・,，.。､、_-]+", "", normalized)
    return normalized


def _heading_is_reflected(
    source_heading: str, entrypoint_text: str, entrypoint_headings: list[str]
) -> bool:
    if source_heading in entrypoint_text:
        return True

    normalized_source = _normalize_for_partial_match(source_heading)
    if not normalized_source:
        return False

    normalized_entry = _normalize_for_partial_match(entrypoint_text)
    if normalized_source in normalized_entry:
        return True

    for entry_heading in entrypoint_headings:
        normalized_entry_heading = _normalize_for_partial_match(entry_heading)
        if not normalized_entry_heading:
            continue
        if (
            normalized_source in normalized_entry_heading
            or normalized_entry_heading in normalized_source
        ):
            return True
    return False


def check_codex_app_sync(config: dict, result: CheckResult) -> None:
    for rule in config.get("codex_app_sync", []):
        rule_name = rule.get("name", "codex_app_sync")
        entrypoint_rel = rule["entrypoint"]
        entrypoint_path = ROOT / entrypoint_rel
        if not entrypoint_path.exists():
            result.error(f"[{rule_name}] entrypoint が存在しません: {entrypoint_rel}")
            continue

        entrypoint_text = read_text(entrypoint_path)
        entrypoint_headings = _extract_markdown_headings(entrypoint_text, min_level=2)

        for keyword in rule.get("required_keywords", []):
            if keyword not in entrypoint_text:
                result.error(
                    f"[{rule_name}] required_keywords が不足: "
                    f"{entrypoint_rel} -> {keyword}"
                )

        for source_rel in rule.get("sources", []):
            source_path = ROOT / source_rel
            if not source_path.exists():
                result.error(f"[{rule_name}] source が存在しません: {source_rel}")
                continue

            source_headings = _extract_markdown_headings(
                read_text(source_path), min_level=2
            )
            reflected_count = sum(
                1
                for heading in source_headings
                if _heading_is_reflected(
                    heading, entrypoint_text, entrypoint_headings
                )
            )

            if source_headings and reflected_count == 0:
                result.warn(
                    f"[{rule_name}] source の見出しが一切反映されていません: "
                    f"{source_rel} -> {entrypoint_rel}"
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
    check_must_include(config, result)
    check_codex_app_sync(config, result)
    check_forbidden_patterns(config, result)
    check_reference_paths(config, result)
    check_topic_indexes(config, result)

    return print_result(result)


if __name__ == "__main__":
    raise SystemExit(main())
