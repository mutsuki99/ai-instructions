#!/usr/bin/env python3
"""project-template コンポーネントの境界とコピー成果物を検証する。"""

from __future__ import annotations

import hashlib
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
OVERLAP_RULE_ID = re.compile(r"^\|\s*`([a-z0-9][a-z0-9-]*)`\s*\|", re.MULTILINE)


def load_config() -> dict:
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as error:
        print(f"[ERROR] 検証設定を読み込めません: {CONFIG_PATH}: {error}")
        raise SystemExit(2) from error

    if not isinstance(config.get("project_template_checks"), dict):
        print("[ERROR] policy に project_template_checks がありません")
        raise SystemExit(2)
    if not isinstance(config.get("cross_scope_checks"), dict):
        print("[ERROR] policy に cross_scope_checks がありません")
        raise SystemExit(2)
    return config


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


def expand_globs(
    patterns: list[str],
    *,
    relationship_id: str,
    scope: str,
    errors: list[str],
) -> list[Path]:
    paths: set[Path] = set()
    for pattern in patterns:
        pattern_path = Path(pattern)
        if pattern_path.is_absolute() or ".." in pattern_path.parts:
            errors.append(
                f"[{relationship_id}] {scope}_globs はリポジトリ内の相対パスに限定します: "
                f"{pattern}"
            )
            continue
        matches = {path for path in ROOT.glob(pattern) if path.is_file()}
        if not matches:
            errors.append(
                f"[{relationship_id}] {scope}_globs がファイルに一致しません: {pattern}"
            )
        paths.update(matches)
    return sorted(paths, key=lambda path: path.relative_to(ROOT).as_posix())


def scope_digest(paths: list[Path]) -> str:
    """パスの追加・削除・改名も検出する content digest を返す。"""
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def check_overlap_map(
    config: dict,
    relationship_ids: set[str],
    errors: list[str],
) -> None:
    rel = config.get("overlap_map", "")
    path = ROOT / rel
    if not rel or not path.is_file():
        errors.append(f"cross-scope 対応表が存在しません: {rel or '<未設定>'}")
        return
    documented_ids = set(OVERLAP_RULE_ID.findall(path.read_text(encoding="utf-8")))
    missing = sorted(relationship_ids - documented_ids)
    extra = sorted(documented_ids - relationship_ids)
    if missing:
        errors.append(
            "cross-scope 対応表に未記載の relationship があります: "
            f"{', '.join(missing)}"
        )
    if extra:
        errors.append(
            "cross-scope 対応表に policy 未登録の relationship があります: "
            f"{', '.join(extra)}"
        )


def check_cross_scope_reviews(config: dict, errors: list[str]) -> None:
    allowed_decisions = set(config.get("allowed_decisions", []))
    relationships = config.get("relationships", [])
    if not allowed_decisions:
        errors.append("cross_scope_checks.allowed_decisions が未定義です")
    if not isinstance(relationships, list) or not relationships:
        errors.append("cross_scope_checks.relationships が未定義です")
        return

    relationship_ids: set[str] = set()
    for relationship in relationships:
        relationship_id = relationship.get("id", "")
        if not relationship_id:
            errors.append("cross-scope relationship に id がありません")
            continue
        if relationship_id in relationship_ids:
            errors.append(f"cross-scope relationship id が重複しています: {relationship_id}")
            continue
        relationship_ids.add(relationship_id)

        paths_by_scope = {
            scope: expand_globs(
                relationship.get(f"{scope}_globs", []),
                relationship_id=relationship_id,
                scope=scope,
                errors=errors,
            )
            for scope in ("global", "template")
        }
        current_digests = {
            scope: scope_digest(paths)
            for scope, paths in paths_by_scope.items()
        }
        review = relationship.get("review", {})
        decision = review.get("decision")
        rationale = review.get("rationale", "")
        reviewed_digests = review.get("digests", {})
        if decision not in allowed_decisions:
            errors.append(
                f"[{relationship_id}] cross-scope 判断種別が不正です: "
                f"{decision or '<未設定>'}"
            )
        if not isinstance(rationale, str) or not rationale.strip():
            errors.append(f"[{relationship_id}] cross-scope 判断理由が未記録です")

        changed_scopes = [
            scope
            for scope in ("global", "template")
            if reviewed_digests.get(scope) != current_digests[scope]
        ]
        if changed_scopes:
            errors.append(
                f"[{relationship_id}] 未レビューの cross-scope 変更を検出: "
                f"{', '.join(changed_scopes)}。反対側と対応表を確認し、"
                "review の判断・理由・digests を更新してください "
                f"(global={current_digests['global']}, "
                f"template={current_digests['template']})"
            )

    check_overlap_map(config, relationship_ids, errors)


def check_stable_invariants(config: dict, errors: list[str]) -> None:
    for invariant in config.get("stable_invariants", []):
        invariant_id = invariant.get("id", "stable-invariant")
        invariant_type = invariant.get("type")
        if invariant_type != "ordered_markers":
            errors.append(
                f"[{invariant_id}] 未対応の安定不変条件 type です: {invariant_type}"
            )
            continue
        files = invariant.get("files", {})
        if not isinstance(files, dict) or not files:
            errors.append(f"[{invariant_id}] 安定不変条件の files が未定義です")
            continue
        for rel, markers in files.items():
            path = ROOT / rel
            if not path.is_file():
                errors.append(
                    f"[{invariant_id}] 安定不変条件の対象が存在しません: {rel}"
                )
                continue
            if not isinstance(markers, list) or not markers:
                errors.append(
                    f"[{invariant_id}] 安定不変条件の marker が未定義です: {rel}"
                )
                continue
            text = path.read_text(encoding="utf-8")
            cursor = 0
            for marker in markers:
                position = text.find(marker, cursor)
                if position < 0:
                    errors.append(
                        f"[{invariant_id}] 安定不変条件が drift しています: "
                        f"{rel} -> {marker}"
                    )
                    break
                cursor = position + len(marker)


def main() -> int:
    config = load_config()
    template_config = config["project_template_checks"]
    cross_scope_config = config["cross_scope_checks"]
    component = ROOT / template_config.get("component_root", "project-template")
    copy_root = ROOT / template_config.get(
        "copy_root", "project-template/template"
    )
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

    check_required_paths(template_config, component, errors)
    check_forbidden_names(template_config, component, errors)
    check_symlinks(copy_root, errors)
    check_markdown_links(copy_root, errors)
    check_sensitive_content(template_config, component, errors)
    check_cross_scope_reviews(cross_scope_config, errors)
    check_stable_invariants(cross_scope_config, errors)

    print("=== project-template 検証 ===")
    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        print(f"結果: 失敗（ERROR {len(errors)}件）")
        return 1

    print(
        "[OK] 必須ファイル、symlink、リンク、スコープ境界、"
        "cross-scope review を確認しました。"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
