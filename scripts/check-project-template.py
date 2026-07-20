#!/usr/bin/env python3
"""project-template コンポーネントの境界とコピー成果物を検証する。"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(os.environ.get("CHECK_ROOT", Path(__file__).resolve().parent.parent))
CONFIG_PATH = Path(os.environ.get("CHECK_CONFIG_PATH", ROOT / "policy" / "checks.json"))
INLINE_LINK = re.compile(r"\]\(([^)]+)\)")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")


def load_config() -> dict:
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as error:
        print(f"[ERROR] 検証設定を読み込めません: {CONFIG_PATH}: {error}")
        raise SystemExit(2) from error

    checks = config.get("project_template_checks")
    if not isinstance(checks, dict):
        print("[ERROR] policy に project_template_checks がありません")
        raise SystemExit(2)
    return checks


def is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def extract_link_target(raw: str) -> str:
    target = raw.strip()
    if not target:
        return ""
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split(None, 1)[0]
    return target.split("#", 1)[0]


def check_required_paths(config: dict, component: Path, errors: list[str]) -> None:
    for rel in config.get("required_files", []):
        path = component / rel
        if not path.is_file():
            errors.append(f"必須ファイルが存在しません: {path.relative_to(ROOT)}")

    for rel, expected in config.get("required_symlinks", {}).items():
        path = component / rel
        if not path.is_symlink():
            errors.append(f"必須 symlink が存在しません: {path.relative_to(ROOT)}")
            continue
        actual = os.readlink(path)
        if actual != expected:
            errors.append(
                f"symlink target が不正です: {path.relative_to(ROOT)}: "
                f"expected={expected}, actual={actual}"
            )


def check_forbidden_names(config: dict, component: Path, errors: list[str]) -> None:
    forbidden = set(config.get("forbidden_names", []))
    for path in component.rglob("*"):
        if path.name in forbidden:
            errors.append(f"禁止パスが混入しています: {path.relative_to(ROOT)}")


def check_symlinks(copy_root: Path, errors: list[str]) -> None:
    resolved_root = copy_root.resolve()
    for path in copy_root.rglob("*"):
        if not path.is_symlink():
            continue
        resolved = path.resolve(strict=False)
        if not is_within(resolved, resolved_root):
            errors.append(
                f"symlink がコピー範囲外を指しています: {path.relative_to(ROOT)}"
            )
        elif not path.exists():
            errors.append(f"symlink がリンク切れです: {path.relative_to(ROOT)}")


def check_markdown_links(copy_root: Path, errors: list[str]) -> None:
    resolved_root = copy_root.resolve()
    for path in sorted(copy_root.rglob("*.md")):
        in_fence = False
        for line_number, line in enumerate(
            path.read_text(encoding="utf-8").splitlines(), start=1
        ):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            scan = INLINE_CODE.sub("", line)
            for match in INLINE_LINK.finditer(scan):
                raw = match.group(1)
                target_text = extract_link_target(raw)
                if not target_text:
                    continue
                parsed = urlsplit(target_text)
                if parsed.scheme or parsed.netloc:
                    continue
                target_path = Path(target_text)
                if target_path.is_absolute():
                    errors.append(
                        f"絶対パスリンクです: {path.relative_to(ROOT)}:{line_number}: {raw}"
                    )
                    continue
                resolved = (path.parent / target_path).resolve(strict=False)
                if not is_within(resolved, resolved_root):
                    errors.append(
                        f"リンクがコピー範囲外です: "
                        f"{path.relative_to(ROOT)}:{line_number}: {raw}"
                    )
                elif not resolved.exists():
                    errors.append(
                        f"リンク切れです: {path.relative_to(ROOT)}:{line_number}: {raw}"
                    )


def check_sensitive_content(config: dict, component: Path, errors: list[str]) -> None:
    patterns = [
        (rule.get("name", "forbidden content"), re.compile(rule["pattern"]))
        for rule in config.get("forbidden_content_patterns", [])
    ]
    for path in sorted(component.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_number, line in enumerate(text.splitlines(), start=1):
            for name, pattern in patterns:
                if pattern.search(line):
                    errors.append(
                        f"禁止内容 ({name}) を検出: "
                        f"{path.relative_to(ROOT)}:{line_number}"
                    )


def main() -> int:
    config = load_config()
    component = ROOT / config.get("component_root", "project-template")
    copy_root = ROOT / config.get("copy_root", "project-template/template")
    errors: list[str] = []

    if not component.is_dir():
        errors.append(f"component root が存在しません: {component.relative_to(ROOT)}")
    if not copy_root.is_dir():
        errors.append(f"copy root が存在しません: {copy_root.relative_to(ROOT)}")
    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        return 1

    resolved_component = component.resolve()
    resolved_copy = copy_root.resolve()
    if not is_within(resolved_copy, resolved_component) or resolved_copy == resolved_component:
        errors.append("copy root は component root 直下の独立した成果物である必要があります")

    check_required_paths(config, component, errors)
    check_forbidden_names(config, component, errors)
    check_symlinks(copy_root, errors)
    check_markdown_links(copy_root, errors)
    check_sensitive_content(config, component, errors)

    print("=== project-template 検証 ===")
    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        print(f"結果: 失敗（ERROR {len(errors)}件）")
        return 1

    print("[OK] 必須ファイル、symlink、リンク、スコープ境界を確認しました。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
