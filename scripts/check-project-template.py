#!/usr/bin/env python3
"""project-template コンポーネントの境界とコピー成果物を検証する。"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(os.environ.get("CHECK_ROOT", Path(__file__).resolve().parent.parent))
CONFIG_PATH = Path(os.environ.get("CHECK_CONFIG_PATH", ROOT / "policy" / "checks.json"))
TEMPLATE_COMPONENT = "skills/generating-project-docs/project-template"
TEMPLATE_COPY_ROOT = f"{TEMPLATE_COMPONENT}/template"
INLINE_LINK = re.compile(r"\]\(([^)]+)\)")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")
OVERLAP_RULE_ID = re.compile(r"^\|\s*`([a-z0-9][a-z0-9-]*)`\s*\|", re.MULTILINE)
CONTRACT_LIST_FIELDS = (
    "shared_invariants",
    "global_only",
    "template_only",
    "forbidden_transfer",
)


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


def active_pattern_lines(path: Path) -> list[str]:
    return [
        line
        for raw in path.read_text(encoding="utf-8").splitlines()
        if (line := raw.strip()) and not line.startswith("#")
    ]


def check_worktreeinclude(copy_root: Path, errors: list[str]) -> None:
    include_path = copy_root / ".worktreeinclude"
    gitignore_path = copy_root / ".gitignore"
    if not include_path.is_file() or not gitignore_path.is_file():
        return

    required_entry = "CLAUDE.local.md"
    entries = active_pattern_lines(include_path)
    if required_entry not in entries:
        errors.append(
            ".worktreeinclude は CLAUDE.local.md を必須項目として含めてください"
        )

    extra_entries = [entry for entry in entries if entry != required_entry]
    if extra_entries:
        errors.append(
            ".worktreeinclude のテンプレート既定値に追加項目があります: "
            f"{', '.join(extra_entries)}"
        )
    if entries.count(required_entry) > 1:
        errors.append(
            ".worktreeinclude の CLAUDE.local.md 項目が重複しています"
        )

    ignored_entries = set(active_pattern_lines(gitignore_path))
    if required_entry not in ignored_entries:
        errors.append(
            ".worktreeinclude の CLAUDE.local.md は .gitignore にも必要です"
        )


def expand_globs(
    patterns: list[str],
    *,
    relationship_id: str,
    scope: str,
    errors: list[str],
) -> list[Path]:
    paths: set[Path] = set()
    if not isinstance(patterns, list) or not patterns:
        errors.append(f"[{relationship_id}] {scope}_globs が空です")
        return []
    for pattern in patterns:
        if not isinstance(pattern, str) or not pattern:
            errors.append(
                f"[{relationship_id}] {scope}_globs に空または文字列以外の値があります"
            )
            continue
        pattern_path = Path(pattern)
        if pattern_path.is_absolute() or ".." in pattern_path.parts:
            errors.append(
                f"[{relationship_id}] {scope}_globs はリポジトリ内の相対パスに限定します: "
                f"{pattern}"
            )
            continue
        if scope == "global" and not (
            pattern == "core.md"
            or pattern.startswith("topics/")
            or pattern.startswith("entrypoints/")
        ):
            errors.append(
                f"[{relationship_id}] global_globs の配布境界外です: {pattern}"
            )
            continue
        if scope == "template" and not pattern.startswith(f"{TEMPLATE_COPY_ROOT}/"):
            errors.append(
                f"[{relationship_id}] template_globs のコピー境界外です: {pattern}"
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


def is_global_distribution_path(path: str) -> bool:
    parts = Path(path).parts
    return (
        path == "core.md"
        or (len(parts) >= 3 and parts[0] == "topics" and path.endswith(".md"))
        or (len(parts) == 2 and parts[0] == "entrypoints" and path.endswith(".md"))
    )


def changed_global_files(base_revision: str, errors: list[str]) -> dict[str, str | None]:
    if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", base_revision):
        errors.append("manifest base_revision は完全なcommit hashで指定してください")
        return {}
    try:
        resolved = subprocess.run(
            ["git", "rev-parse", "--verify", f"{base_revision}^{{commit}}"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if resolved != base_revision:
            errors.append("manifest base_revision は解決結果と一致する固定commit hashではありません")
            return {}
        tracked = subprocess.run(
            [
                "git",
                "diff",
                "--no-renames",
                "--name-only",
                "-z",
                base_revision,
                "--",
                "core.md",
                "topics",
                "entrypoints",
            ],
            cwd=ROOT,
            check=True,
            capture_output=True,
        ).stdout
        untracked = subprocess.run(
            ["git", "ls-files", "--others", "-z", "--", "core.md", "topics", "entrypoints"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as error:
        errors.append(f"保留manifestのbase_revision/変更ファイルを確認できません: {error}")
        return {}
    result: dict[str, str | None] = {}
    for raw in (tracked + b"\0" + untracked).split(b"\0"):
        if not raw:
            continue
        path = raw.decode("utf-8", errors="surrogateescape")
        if not is_global_distribution_path(path):
            continue
        file_path = ROOT / path
        try:
            resolved_path = file_path.resolve()
        except (OSError, RuntimeError):
            errors.append(f"global変更pathを解決できません: {path}")
            continue
        if not is_within(resolved_path, ROOT.resolve()):
            errors.append(f"global変更pathがリポジトリ外を指しています: {path}")
            continue
        if not file_path.is_file():
            result[path] = None
            continue
        try:
            result[path] = hashlib.sha256(file_path.read_bytes()).hexdigest()
        except OSError as error:
            errors.append(f"global変更pathを読み取れません: {path}")
    return result


def load_defer_manifest(manifest_arg: str, errors: list[str]) -> dict | None:
    path = Path(manifest_arg)
    if path.is_absolute() or ".." in path.parts or not manifest_arg:
        errors.append("defer manifest はリポジトリ内の相対パスで指定してください")
        return None
    try:
        manifest_path = (ROOT / path).resolve()
    except (OSError, RuntimeError):
        errors.append("defer manifest のpathを解決できません")
        return None
    if not is_within(manifest_path, ROOT.resolve()) or not manifest_path.is_file():
        errors.append("defer manifest がリポジトリ内に存在しません")
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"defer manifest を読み込めません: {error}")
        return None
    required = {
        "base_revision",
        "unit",
        "global_checks",
        "unreviewed_template_comparison",
        "relationships",
        "global_files",
    }
    if not isinstance(manifest, dict) or required != manifest.keys():
        errors.append("defer manifest の項目が不足または未定義です")
        return None
    for field in ("base_revision", "unit", "global_checks", "unreviewed_template_comparison"):
        if not isinstance(manifest[field], str) or not manifest[field].strip():
            errors.append(f"defer manifest の {field} は空でない文字列が必要です")
    if not isinstance(manifest["relationships"], list) or not manifest["relationships"]:
        errors.append("defer manifest の relationships は空でない配列が必要です")
    if not isinstance(manifest["global_files"], dict):
        errors.append("defer manifest の global_files はpathとsha256/nullのobjectが必要です")
    if errors:
        return None
    return manifest


def check_defer_manifest(
    manifest_arg: str,
    relationship_snapshots: list[dict],
    review_pending: list[str],
    errors: list[str],
) -> dict | None:
    manifest = load_defer_manifest(manifest_arg, errors)
    if manifest is None:
        return None

    relationship_entries = manifest["relationships"]
    ids: list[str] = []
    for entry in relationship_entries:
        if not isinstance(entry, dict) or set(entry) != {"id", "global_digest"}:
            errors.append("manifest relationships は id と global_digest だけを持つobjectが必要です")
            continue
        if not isinstance(entry["id"], str) or not entry["id"].strip():
            errors.append("manifest relationship id が不正です")
            continue
        if not isinstance(entry["global_digest"], str) or not entry["global_digest"].strip():
            errors.append(f"[{entry['id']}] manifest global_digest が不正です")
            continue
        ids.append(entry["id"])
    if len(ids) != len(set(ids)):
        errors.append("manifest relationship id が重複しています")

    global_files = manifest["global_files"]
    if not global_files:
        errors.append("manifest global_files は無変更指定を避けるため空にできません")
    if any(
        not isinstance(path, str)
        or not path
        or not is_global_distribution_path(path)
        or Path(path).is_absolute()
        or ".." in Path(path).parts
        or (digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)))
        for path, digest in global_files.items()
    ):
        errors.append("manifest global_files に不正なpathまたはsha256/null以外の値があります")
    if errors:
        return None

    base_revision = manifest["base_revision"]
    actual_changed = changed_global_files(base_revision, errors)
    if global_files != actual_changed:
        errors.append(
            "manifest global_files がbase_revisionからのglobal変更path/contentと一致しません "
            f"(manifest={global_files}, actual={actual_changed})"
        )

    snapshots = {snapshot["id"]: snapshot for snapshot in relationship_snapshots}
    pending_ids = {
        match.group(1)
        for item in review_pending
        if (match := re.match(r"\[([^]]+)\]", item))
    }
    selected_ids = set(ids)
    if not selected_ids or selected_ids != pending_ids:
        errors.append(
            "manifest relationships は実際のpending relationship集合と一致しません "
            f"(manifest={sorted(selected_ids)}, pending={sorted(pending_ids)})"
        )

    config = load_config()["cross_scope_checks"]
    relationship_configs = {
        relationship.get("id"): relationship
        for relationship in config.get("relationships", [])
        if isinstance(relationship, dict)
    }
    entries_by_id = {
        entry["id"]: entry
        for entry in relationship_entries
        if isinstance(entry, dict) and isinstance(entry.get("id"), str)
    }
    for relationship_id in selected_ids:
        snapshot = snapshots.get(relationship_id)
        entry = entries_by_id.get(relationship_id)
        relationship = relationship_configs.get(relationship_id)
        if snapshot is None or entry is None or relationship is None:
            errors.append(f"manifest に未登録relationshipがあります: {relationship_id}")
            continue
        if set(snapshot["changed_scopes"]) != {"global"}:
            errors.append(f"[{relationship_id}] globalのみのdriftではありません")
        if snapshot["current_digests"]["template"] != snapshot["review"]["reviewed_digests"].get("template"):
            errors.append(f"[{relationship_id}] template scopeにも未レビュー変更があります")
        if entry["global_digest"] != snapshot["current_digests"]["global"]:
            errors.append(f"[{relationship_id}] manifest global_digest が現在値と一致しません")
    return {
        "status": "deferred_global_review",
        "unit": manifest["unit"],
        "global_checks": manifest["global_checks"],
        "unreviewed_template_comparison": manifest["unreviewed_template_comparison"],
        "relationships": relationship_entries,
        "global_files": dict(sorted(global_files.items())),
    }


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


def validate_contract(
    relationship: dict,
    *,
    relationship_id: str,
    allowed_modes: set[str],
    errors: list[str],
) -> None:
    contract = relationship.get("contract")
    if not isinstance(contract, dict):
        errors.append(f"[{relationship_id}] contract が未定義です")
        return

    mode = contract.get("mode")
    if mode not in allowed_modes:
        errors.append(
            f"[{relationship_id}] contract.mode が不正です: "
            f"{mode or '<未設定>'}"
        )

    for field in CONTRACT_LIST_FIELDS:
        value = contract.get(field)
        if not isinstance(value, list):
            errors.append(
                f"[{relationship_id}] contract.{field} は配列で定義してください"
            )
            continue
        if field in {"shared_invariants", "forbidden_transfer"} and not value:
            errors.append(
                f"[{relationship_id}] contract.{field} が空です"
            )
        if any(not isinstance(item, str) or not item.strip() for item in value):
            errors.append(
                f"[{relationship_id}] contract.{field} に空または文字列以外の値があります"
            )


def check_cross_scope_reviews(
    config: dict,
    errors: list[str],
    review_pending: list[str],
) -> tuple[set[str], list[dict]]:
    allowed_decisions = set(config.get("allowed_decisions", []))
    allowed_contract_modes = set(config.get("allowed_contract_modes", []))
    relationships = config.get("relationships", [])
    if not allowed_decisions:
        errors.append("cross_scope_checks.allowed_decisions が未定義です")
    if not allowed_contract_modes:
        errors.append("cross_scope_checks.allowed_contract_modes が未定義です")
    if not isinstance(relationships, list) or not relationships:
        errors.append("cross_scope_checks.relationships が未定義です")
        return set(), []

    relationship_ids: set[str] = set()
    snapshots: list[dict] = []
    for relationship in relationships:
        if not isinstance(relationship, dict):
            errors.append("cross-scope relationship は object で定義してください")
            continue
        relationship_id = relationship.get("id", "")
        if not relationship_id:
            errors.append("cross-scope relationship に id がありません")
            continue
        if relationship_id in relationship_ids:
            errors.append(f"cross-scope relationship id が重複しています: {relationship_id}")
            continue
        relationship_ids.add(relationship_id)
        validate_contract(
            relationship,
            relationship_id=relationship_id,
            allowed_modes=allowed_contract_modes,
            errors=errors,
        )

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
            review_pending.append(
                f"[{relationship_id}] 未レビューの cross-scope 変更を検出: "
                f"{', '.join(changed_scopes)}。反対側と対応表を確認し、"
                "review の判断・理由・digests を更新してください "
                f"(global={current_digests['global']}, "
                f"template={current_digests['template']})"
            )
        snapshots.append(
            {
                "id": relationship_id,
                "contract": relationship.get("contract"),
                "review": {
                    "decision": decision,
                    "rationale": rationale,
                    "reviewed_digests": reviewed_digests,
                },
                "current_digests": current_digests,
                "changed_scopes": changed_scopes,
                "global_files": [
                    path.relative_to(ROOT).as_posix()
                    for path in paths_by_scope["global"]
                ],
                "template_files": [
                    path.relative_to(ROOT).as_posix()
                    for path in paths_by_scope["template"]
                ],
            }
        )

    check_overlap_map(config, relationship_ids, errors)
    return relationship_ids, snapshots


def check_stable_invariants(
    config: dict,
    relationship_ids: set[str],
    relationship_snapshots: list[dict],
    errors: list[str],
) -> None:
    snapshots_by_id = {
        snapshot["id"]: snapshot for snapshot in relationship_snapshots
    }
    for invariant in config.get("stable_invariants", []):
        invariant_id = invariant.get("id", "stable-invariant")
        relationship_id = invariant.get("relationship_id")
        if relationship_id not in relationship_ids:
            errors.append(
                f"[{invariant_id}] 未登録 relationship を参照しています: "
                f"{relationship_id or '<未設定>'}"
            )
        invariant_type = invariant.get("type")
        if invariant_type == "relationship_file_coverage":
            files = invariant.get("files", {})
            if not isinstance(files, dict):
                errors.append(
                    f"[{invariant_id}] relationship coverage の files が未定義です"
                )
                continue
            snapshot = snapshots_by_id.get(relationship_id)
            if snapshot is None:
                continue
            for scope in ("global", "template"):
                expected = files.get(scope)
                if not isinstance(expected, list) or not expected:
                    errors.append(
                        f"[{invariant_id}] relationship coverage の "
                        f"{scope} files が未定義です"
                    )
                    continue
                if any(
                    not isinstance(path, str) or not path.strip()
                    for path in expected
                ):
                    errors.append(
                        f"[{invariant_id}] relationship coverage の "
                        f"{scope} files に不正な値があります"
                    )
                    continue
                actual = set(snapshot[f"{scope}_files"])
                missing = sorted(set(expected) - actual)
                if missing:
                    errors.append(
                        f"[{invariant_id}] relationship coverage が不足しています: "
                        f"{scope} -> {', '.join(missing)}"
                    )
            continue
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="project-template と cross-scope 契約を検証する"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="relationship snapshot と検証結果を JSON で出力する",
    )
    parser.add_argument(
        "--allow-review-pending",
        action="store_true",
        help="未レビュー digest のみなら警告として成功終了する",
    )
    parser.add_argument(
        "--defer-global-review",
        action="append",
        metavar="MANIFEST.json",
        help="明示manifestに記録したglobal変更だけ意味比較を保留する",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.allow_review_pending and args.defer_global_review:
        print("[ERROR] --allow-review-pending と --defer-global-review は併用できません")
        return 2
    if args.defer_global_review and len(args.defer_global_review) != 1:
        print("[ERROR] --defer-global-review は一度だけ指定してください")
        return 2
    config = load_config()
    template_config = config["project_template_checks"]
    cross_scope_config = config["cross_scope_checks"]
    component = ROOT / template_config.get("component_root", TEMPLATE_COMPONENT)
    copy_root = ROOT / template_config.get("copy_root", TEMPLATE_COPY_ROOT)
    errors: list[str] = []
    review_pending: list[str] = []
    relationship_snapshots: list[dict] = []

    if not component.is_dir():
        errors.append(f"component root が存在しません: {component.relative_to(ROOT)}")
    if not copy_root.is_dir():
        errors.append(f"copy root が存在しません: {copy_root.relative_to(ROOT)}")
    if not errors:
        resolved_component = component.resolve()
        resolved_copy = copy_root.resolve()
        if (
            not is_within(resolved_copy, resolved_component)
            or resolved_copy == resolved_component
        ):
            errors.append(
                "copy root は component root 直下の独立した成果物である必要があります"
            )

        check_required_paths(template_config, component, errors)
        check_forbidden_names(template_config, component, errors)
        check_symlinks(copy_root, errors)
        check_markdown_links(copy_root, errors)
        check_sensitive_content(template_config, component, errors)
        check_worktreeinclude(copy_root, errors)
        relationship_ids, relationship_snapshots = check_cross_scope_reviews(
            cross_scope_config,
            errors,
            review_pending,
        )
        check_stable_invariants(
            cross_scope_config,
            relationship_ids,
            relationship_snapshots,
            errors,
        )

    deferred_global_review = None
    if args.defer_global_review:
        deferred_global_review = check_defer_manifest(
            args.defer_global_review[0],
            relationship_snapshots,
            review_pending,
            errors,
        )

    status = (
        "error"
        if errors
        else "deferred_global_review"
        if deferred_global_review
        else "review_pending"
        if review_pending
        else "ok"
    )
    if args.json:
        print(
            json.dumps(
                {
                    "status": status,
                    "errors": errors,
                    "review_pending": review_pending,
                    "deferred_global_review": deferred_global_review,
                    "relationships": relationship_snapshots,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print("=== project-template 検証 ===")
        for error in errors:
            print(f"[ERROR] {error}")
        pending_label = (
            "DEFERRED"
            if deferred_global_review and not errors
            else "WARN"
            if args.allow_review_pending
            else "ERROR"
        )
        for pending in review_pending:
            print(f"[{pending_label}] {pending}")
        if errors:
            print(f"結果: 失敗（ERROR {len(errors)}件）")
        elif review_pending and not args.allow_review_pending and not deferred_global_review:
            print(f"結果: 失敗（ERROR {len(review_pending)}件）")
        elif review_pending:
            if deferred_global_review:
                print(
                    "結果: global検査成功・templateとの意味比較は保留 "
                    f"（cross-scope review pending {len(review_pending)}件）"
                )
            else:
                print(
                    "結果: 成功"
                    f"（cross-scope review pending {len(review_pending)}件）"
                )
        else:
            print(
                "[OK] 必須ファイル、symlink、リンク、スコープ境界、"
                "cross-scope review を確認しました。"
            )

    if errors:
        return 1
    if review_pending and deferred_global_review:
        return 0
    if review_pending and not args.allow_review_pending:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
