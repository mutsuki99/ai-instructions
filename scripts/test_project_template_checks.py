#!/usr/bin/env python3
"""project-template 検証スクリプトの smoke tests。"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "scripts" / "check-project-template.py"
TEMPLATE_COMPONENT = "skills/generating-project-docs/project-template"
TEMPLATE_COPY_ROOT = f"{TEMPLATE_COMPONENT}/template"
DOC_LIFECYCLE_REQUIRED_FILES = {
    "global": ["topics/dev/doc-lifecycle.md"],
    "template": [
        f"{TEMPLATE_COPY_ROOT}/AGENTS.md",
        f"{TEMPLATE_COPY_ROOT}/docs/README.md",
        f"{TEMPLATE_COPY_ROOT}/docs/conventions/documentation.md",
        f"{TEMPLATE_COPY_ROOT}/docs/design/README.md",
        f"{TEMPLATE_COPY_ROOT}/docs/operation/README.md",
        f"{TEMPLATE_COPY_ROOT}/docs/scratch/README.md",
        f"{TEMPLATE_COPY_ROOT}/docs/spec/README.md",
    ],
}


def scope_digest(root: Path, patterns: list[str]) -> str:
    digest = hashlib.sha256()
    paths = sorted(
        {
            path
            for pattern in patterns
            for path in root.glob(pattern)
            if path.is_file()
        },
        key=lambda path: path.relative_to(root).as_posix(),
    )
    for path in paths:
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def record_review(
    root: Path,
    *,
    decision: str = "synchronized",
    rationale: str = "fixture review",
) -> None:
    config_path = root / "policy" / "checks.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    relationship = config["cross_scope_checks"]["relationships"][0]
    relationship["review"] = {
        "decision": decision,
        "rationale": rationale,
        "digests": {
            scope: scope_digest(root, relationship[f"{scope}_globs"])
            for scope in ("global", "template")
        },
    }
    config_path.write_text(
        json.dumps(config, ensure_ascii=False), encoding="utf-8"
    )


def write_fixture(root: Path) -> None:
    component = root / TEMPLATE_COMPONENT
    template = component / "template"
    docs = template / "docs"
    docs.mkdir(parents=True)
    (root / "core.md").write_text(
        "1. **セキュリティ**\n"
        "2. **正しさ**\n"
        "3. **保守性**\n"
        "4. **速度**\n",
        encoding="utf-8",
    )
    (component / "AGENTS.md").write_text("# component\n", encoding="utf-8")
    (template / "AGENTS.md").write_text("# template\n", encoding="utf-8")
    (template / "CLAUDE.md").symlink_to("AGENTS.md")
    (template / ".gitignore").write_text(
        "CLAUDE.local.md\n", encoding="utf-8"
    )
    (template / ".worktreeinclude").write_text(
        "# 対応ツールが作成する worktree へ引き継ぐファイル\n"
        "CLAUDE.local.md\n",
        encoding="utf-8",
    )
    (template / "README.md").write_text(
        "# template\n\n[docs](docs/README.md)\n", encoding="utf-8"
    )
    (docs / "README.md").write_text("# docs\n", encoding="utf-8")
    (docs / "development.md").write_text(
        "1. **セキュリティ**\n"
        "2. **正しさ**\n"
        "3. **保守性**\n"
        "4. **速度**\n",
        encoding="utf-8",
    )
    (component / "docs").mkdir()
    (component / "docs" / "rule-overlap-map.md").write_text(
        "| ID | 領域 |\n"
        "|---|---|\n"
        "| `quality-priority` | 品質優先度 |\n",
        encoding="utf-8",
    )

    policy = root / "policy"
    policy.mkdir()
    config = {
        "project_template_checks": {
            "component_root": TEMPLATE_COMPONENT,
            "copy_root": TEMPLATE_COPY_ROOT,
            "required_files": [
                "AGENTS.md",
                "template/.gitignore",
                "template/.worktreeinclude",
                "template/AGENTS.md",
                "template/README.md",
                "template/docs/README.md",
            ],
            "required_symlinks": {"template/CLAUDE.md": "AGENTS.md"},
            "forbidden_names": [".git", "CLAUDE.local.md", ".serena"],
            "forbidden_content_patterns": [
                {"name": "local path", "pattern": "/Users/"},
                {
                    "name": "private key",
                    "pattern": "-----BEGIN [A-Z ]*PRIVATE KEY-----",
                },
            ],
        },
        "cross_scope_checks": {
            "allowed_decisions": [
                "synchronized",
                "no_change_needed",
                "intentional_difference",
            ],
            "allowed_contract_modes": [
                "semantic_parity",
                "scoped_adaptation",
            ],
            "overlap_map": f"{TEMPLATE_COMPONENT}/docs/rule-overlap-map.md",
            "relationships": [
                {
                    "id": "quality-priority",
                    "global_globs": ["core.md"],
                    "template_globs": [
                        f"{TEMPLATE_COPY_ROOT}/docs/development.md"
                    ],
                    "contract": {
                        "mode": "semantic_parity",
                        "shared_invariants": ["品質優先順位を一致させる。"],
                        "global_only": [],
                        "template_only": [],
                        "forbidden_transfer": ["規約本文を機械コピーしない。"],
                    },
                    "review": {},
                }
            ],
            "stable_invariants": [
                {
                    "id": "quality-priority-order",
                    "relationship_id": "quality-priority",
                    "type": "ordered_markers",
                    "files": {
                        "core.md": [
                            "1. **セキュリティ**",
                            "2. **正しさ**",
                            "3. **保守性**",
                            "4. **速度**",
                        ],
                        f"{TEMPLATE_COPY_ROOT}/docs/development.md": [
                            "1. **セキュリティ**",
                            "2. **正しさ**",
                            "3. **保守性**",
                            "4. **速度**",
                        ],
                    },
                }
            ],
        },
    }
    (policy / "checks.json").write_text(
        json.dumps(config, ensure_ascii=False), encoding="utf-8"
    )
    record_review(root)


def run_checker(
    root: Path, *args: str
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["CHECK_ROOT"] = str(root)
    env["CHECK_CONFIG_PATH"] = str(root / "policy" / "checks.json")
    return subprocess.run(
        [sys.executable, str(CHECKER), *args],
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )


def init_git_baseline(root: Path) -> str:
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.name", "Fixture"], cwd=root, check=True)
    subprocess.run(
        ["git", "config", "user.email", "fixture@example.invalid"],
        cwd=root,
        check=True,
    )
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "-qm", "fixture baseline"], cwd=root, check=True)
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def write_defer_manifest(root: Path, base_revision: str) -> Path:
    config = json.loads((root / "policy" / "checks.json").read_text(encoding="utf-8"))
    relationship = config["cross_scope_checks"]["relationships"][0]
    files = ["core.md"]
    manifest = {
        "base_revision": base_revision,
        "unit": "fixture change unit",
        "global_checks": "Global checker and security checks were reviewed.",
        "unreviewed_template_comparison": "Template semantic comparison remains pending.",
        "relationships": [
            {
                "id": relationship["id"],
                "global_digest": scope_digest(root, relationship["global_globs"]),
            }
        ],
        "global_files": {
            path: hashlib.sha256((root / path).read_bytes()).hexdigest()
            for path in files
        },
    }
    path = root / "defer-manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path


def prepare_deferred_fixture(root: Path) -> tuple[Path, bytes]:
    write_fixture(root)
    original_policy = (root / "policy" / "checks.json").read_bytes()
    base_revision = init_git_baseline(root)
    core = root / "core.md"
    core.write_text(core.read_text(encoding="utf-8") + "\nGlobal implementation change.\n")
    return write_defer_manifest(root, base_revision), original_policy


def assert_result(
    result: subprocess.CompletedProcess[str], *, succeeds: bool, contains: str
) -> None:
    output = result.stdout + result.stderr
    expected = 0 if succeeds else 1
    assert result.returncode == expected, output
    assert contains in output, output


def test_valid_fixture() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        assert_result(run_checker(root), succeeds=True, contains="[OK]")


def test_missing_required_file() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / TEMPLATE_COPY_ROOT / "README.md").unlink()
        assert_result(run_checker(root), succeeds=False, contains="必須ファイル")


def test_missing_worktreeinclude_file() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / TEMPLATE_COPY_ROOT / ".worktreeinclude").unlink()
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="template/.worktreeinclude",
        )


def test_missing_worktreeinclude_entry() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        include = root / TEMPLATE_COPY_ROOT / ".worktreeinclude"
        include.write_text("# コメントのみ\n", encoding="utf-8")
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="CLAUDE.local.md を必須項目",
        )


def test_extra_worktreeinclude_entry() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        include = root / TEMPLATE_COPY_ROOT / ".worktreeinclude"
        include.write_text(
            "CLAUDE.local.md\n.env\n", encoding="utf-8"
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="追加項目",
        )


def test_worktreeinclude_entry_not_ignored() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        gitignore = root / TEMPLATE_COPY_ROOT / ".gitignore"
        gitignore.write_text(".env\n", encoding="utf-8")
        assert_result(
            run_checker(root),
            succeeds=False,
            contains=".gitignore にも必要",
        )


def test_wrong_required_symlink() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        link = root / TEMPLATE_COPY_ROOT / "CLAUDE.md"
        link.unlink()
        link.symlink_to("README.md")
        assert_result(run_checker(root), succeeds=False, contains="symlink target")


def test_forbidden_local_path() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / TEMPLATE_COMPONENT / ".serena").mkdir()
        assert_result(run_checker(root), succeeds=False, contains="禁止パス")


def test_broken_markdown_link() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        readme = root / TEMPLATE_COPY_ROOT / "README.md"
        readme.write_text("[missing](docs/missing.md)\n", encoding="utf-8")
        assert_result(run_checker(root), succeeds=False, contains="リンク切れ")


def test_escaping_markdown_link() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        readme = root / TEMPLATE_COPY_ROOT / "README.md"
        readme.write_text("[outside](../../AGENTS.md)\n", encoding="utf-8")
        assert_result(run_checker(root), succeeds=False, contains="コピー範囲外")


def test_escaping_symlink() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / TEMPLATE_COPY_ROOT / "escape").symlink_to(
            "../../outside"
        )
        assert_result(run_checker(root), succeeds=False, contains="symlink がコピー範囲外")


def test_sensitive_content() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        readme = root / TEMPLATE_COPY_ROOT / "README.md"
        readme.write_text("local: /Users/example/project\n", encoding="utf-8")
        assert_result(run_checker(root), succeeds=False, contains="local path")


def test_unreviewed_one_sided_change() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / "core.md").write_text(
            (root / "core.md").read_text(encoding="utf-8") + "\nupdated\n",
            encoding="utf-8",
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="未レビューの cross-scope 変更",
        )


def test_synchronized_two_sided_change() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        for rel in (
            "core.md",
            f"{TEMPLATE_COPY_ROOT}/docs/development.md",
        ):
            path = root / rel
            path.write_text(
                path.read_text(encoding="utf-8") + "\nsynchronized update\n",
                encoding="utf-8",
            )
        record_review(root, decision="synchronized", rationale="both scopes updated")
        assert_result(run_checker(root), succeeds=True, contains="[OK]")


def test_reviewed_intentional_one_sided_change() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        path = root / "core.md"
        path.write_text(
            path.read_text(encoding="utf-8") + "\nglobal-only detail\n",
            encoding="utf-8",
        )
        record_review(
            root,
            decision="intentional_difference",
            rationale="global-only execution detail",
        )
        assert_result(run_checker(root), succeeds=True, contains="[OK]")


def test_stable_invariant_drift() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        path = root / TEMPLATE_COPY_ROOT / "docs" / "development.md"
        path.write_text(
            "1. **速度**\n"
            "2. **正しさ**\n"
            "3. **保守性**\n"
            "4. **セキュリティ**\n",
            encoding="utf-8",
        )
        record_review(
            root,
            decision="intentional_difference",
            rationale="fixture tries to waive a stable invariant",
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="安定不変条件",
        )


def test_unrelated_change_is_ignored() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / "unrelated.txt").write_text("changed\n", encoding="utf-8")
        assert_result(run_checker(root), succeeds=True, contains="[OK]")


def test_overlap_map_registration_drift() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / TEMPLATE_COMPONENT / "docs" / "rule-overlap-map.md").write_text(
            "| ID | 領域 |\n|---|---|\n",
            encoding="utf-8",
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="対応表に未記載",
        )


def test_missing_contract_field() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        config_path = root / "policy" / "checks.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        del config["cross_scope_checks"]["relationships"][0]["contract"][
            "forbidden_transfer"
        ]
        config_path.write_text(
            json.dumps(config, ensure_ascii=False), encoding="utf-8"
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="contract.forbidden_transfer",
        )


def test_invalid_contract_mode() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        config_path = root / "policy" / "checks.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["cross_scope_checks"]["relationships"][0]["contract"][
            "mode"
        ] = "full_copy"
        config_path.write_text(
            json.dumps(config, ensure_ascii=False), encoding="utf-8"
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="contract.mode",
        )


def test_empty_scope_globs() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        config_path = root / "policy" / "checks.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["cross_scope_checks"]["relationships"][0]["template_globs"] = []
        config_path.write_text(
            json.dumps(config, ensure_ascii=False), encoding="utf-8"
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="template_globs が空",
        )


def test_scope_glob_boundary() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        config_path = root / "policy" / "checks.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["cross_scope_checks"]["relationships"][0]["global_globs"] = [
            f"{TEMPLATE_COPY_ROOT}/AGENTS.md"
        ]
        config_path.write_text(
            json.dumps(config, ensure_ascii=False), encoding="utf-8"
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="global_globs の配布境界外",
        )


def add_relationship_coverage_invariant(
    root: Path,
    *,
    template_files: list[str] | None = None,
) -> None:
    config_path = root / "policy" / "checks.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config["cross_scope_checks"]["stable_invariants"].append(
        {
            "id": "quality-priority-coverage",
            "relationship_id": "quality-priority",
            "type": "relationship_file_coverage",
            "files": {
                "global": ["core.md"],
                "template": template_files
                or [f"{TEMPLATE_COPY_ROOT}/docs/development.md"],
            },
        }
    )
    config_path.write_text(
        json.dumps(config, ensure_ascii=False), encoding="utf-8"
    )


def test_relationship_file_coverage() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        add_relationship_coverage_invariant(root)
        assert_result(run_checker(root), succeeds=True, contains="[OK]")


def test_relationship_file_coverage_drift() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        add_relationship_coverage_invariant(
            root,
            template_files=[f"{TEMPLATE_COPY_ROOT}/AGENTS.md"],
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="relationship coverage が不足",
        )


def test_unknown_stable_invariant_relationship() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        config_path = root / "policy" / "checks.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["cross_scope_checks"]["stable_invariants"][0][
            "relationship_id"
        ] = "missing"
        config_path.write_text(
            json.dumps(config, ensure_ascii=False), encoding="utf-8"
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="未登録 relationship",
        )


def assert_protocol_coverage_survives_review_update(
    relationship_id: str, invariant_id: str
) -> None:
    """対応ファイルの脱落は、digestを更新しても検出される。"""
    production = json.loads((ROOT / "policy" / "checks.json").read_text())
    relations = production["cross_scope_checks"]["relationships"]
    invariants = production["cross_scope_checks"]["stable_invariants"]
    source = next(item for item in relations if item["id"] == relationship_id)
    coverage = next(
        item for item in invariants if item["id"] == invariant_id
    )
    omissions = [None]
    omissions.extend(
        (scope, filename)
        for scope in ("global", "template")
        for filename in coverage["files"][scope]
    )
    for omission in omissions:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root)
            path = root / "policy" / "checks.json"
            config = json.loads(path.read_text())
            relation = json.loads(json.dumps(source))
            for scope in ("global", "template"):
                for filename in coverage["files"][scope]:
                    target = root / filename
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text("# Protocol fixture\n")
            if omission:
                scope, filename = omission
                relation[f"{scope}_globs"].remove(filename)
            relation["review"]["digests"] = {
                scope: scope_digest(root, relation[f"{scope}_globs"])
                for scope in ("global", "template")
            }
            config["cross_scope_checks"]["relationships"].append(relation)
            config["cross_scope_checks"]["stable_invariants"].append(coverage)
            path.write_text(json.dumps(config, ensure_ascii=False))
            overlap = root / TEMPLATE_COMPONENT / "docs" / "rule-overlap-map.md"
            overlap.write_text(overlap.read_text() + f"| `{relationship_id}` | Protocol |\n")
            assert_result(
                run_checker(root),
                succeeds=omission is None,
                contains="relationship coverage が不足" if omission else "[OK]",
            )


def test_sdd_protocol_coverage_survives_review_update() -> None:
    assert_protocol_coverage_survives_review_update("sdd-tdd", "sdd-protocol-coverage")


def test_error_logging_coverage_survives_review_update() -> None:
    assert_protocol_coverage_survives_review_update(
        "error-logging", "error-logging-file-coverage"
    )


def test_doc_lifecycle_coverage_survives_review_update() -> None:
    """文書記録の対応ファイル脱落は、digest更新後も検出する。"""
    production = json.loads((ROOT / "policy" / "checks.json").read_text())
    cross_scope = production["cross_scope_checks"]
    source = next(
        (item for item in cross_scope["relationships"] if item["id"] == "doc-lifecycle"),
        None,
    )
    coverage = next(
        (item for item in cross_scope["stable_invariants"] if item["id"] == "doc-lifecycle-file-coverage"),
        None,
    )
    assert source is not None, "doc-lifecycle relationship must remain registered"
    assert coverage is not None, "doc-lifecycle coverage must remain registered"
    for scope, files in DOC_LIFECYCLE_REQUIRED_FILES.items():
        assert set(files) <= set(source[f"{scope}_globs"]), f"doc-lifecycle {scope} globs lost a required path"
        assert set(files) <= set(coverage["files"][scope]), f"doc-lifecycle {scope} coverage lost a required path"

    omissions = [None]
    omissions.extend(
        (scope, filename)
        for scope, files in DOC_LIFECYCLE_REQUIRED_FILES.items()
        for filename in files
    )
    for omission in omissions:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root)
            for files in DOC_LIFECYCLE_REQUIRED_FILES.values():
                for filename in files:
                    target = root / filename
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text("# doc lifecycle fixture\n", encoding="utf-8")

            config_path = root / "policy" / "checks.json"
            config = json.loads(config_path.read_text(encoding="utf-8"))
            relation = json.loads(json.dumps(source))
            if omission:
                scope, filename = omission
                relation[f"{scope}_globs"].remove(filename)
            relation["review"]["digests"] = {
                scope: scope_digest(root, relation[f"{scope}_globs"])
                for scope in ("global", "template")
            }
            config["cross_scope_checks"]["relationships"].append(relation)
            config["cross_scope_checks"]["stable_invariants"].append(coverage)
            config_path.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
            overlap = root / TEMPLATE_COMPONENT / "docs" / "rule-overlap-map.md"
            overlap.write_text(
                overlap.read_text(encoding="utf-8") + "| `doc-lifecycle` | 文書記録 |\n",
                encoding="utf-8",
            )
            assert_result(
                run_checker(root),
                succeeds=omission is None,
                contains="relationship coverage が不足" if omission else "[OK]",
            )


def test_role_review_relationship_coverage_survives_review_update() -> None:
    """role-reviewはrelationshipとcoverageの両方から脱落できない。"""
    production = json.loads((ROOT / "policy" / "checks.json").read_text())
    cross_scope = production["cross_scope_checks"]
    source = next(
        item for item in cross_scope["relationships"] if item["id"] == "review"
    )
    coverage = next(
        item
        for item in cross_scope["stable_invariants"]
        if item["id"] == "review-file-coverage"
    )
    role_review = "topics/agent/role-review.md"
    global_files = ["topics/dev/review.md", role_review]
    template_files = [
        f"{TEMPLATE_COPY_ROOT}/AGENTS.md",
        f"{TEMPLATE_COPY_ROOT}/docs/conventions/git.md",
        f"{TEMPLATE_COPY_ROOT}/docs/conventions/review.md",
    ]
    assert role_review in source["global_globs"]
    assert set(global_files) <= set(coverage["files"]["global"])
    assert set(template_files) <= set(source["template_globs"])
    assert set(template_files) <= set(coverage["files"]["template"])

    omissions = [None, role_review]
    for omission in omissions:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root)
            for filename in [*global_files, *template_files]:
                target = root / filename
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("# review fixture\n", encoding="utf-8")

            config_path = root / "policy" / "checks.json"
            config = json.loads(config_path.read_text(encoding="utf-8"))
            relation = json.loads(json.dumps(source))
            invariant = json.loads(json.dumps(coverage))
            if omission:
                relation["global_globs"].remove(omission)
            relation["review"]["digests"] = {
                scope: scope_digest(root, relation[f"{scope}_globs"])
                for scope in ("global", "template")
            }
            config["cross_scope_checks"]["relationships"].append(relation)
            config["cross_scope_checks"]["stable_invariants"].append(invariant)
            config_path.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
            overlap = root / TEMPLATE_COMPONENT / "docs" / "rule-overlap-map.md"
            overlap.write_text(
                overlap.read_text(encoding="utf-8") + "| `review` | review rules |\n",
                encoding="utf-8",
            )
            assert_result(
                run_checker(root),
                succeeds=omission is None,
                contains="relationship coverage が不足" if omission else "[OK]",
            )

def test_json_snapshot() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        result = run_checker(root, "--json")
        assert result.returncode == 0, result.stdout + result.stderr
        payload = json.loads(result.stdout)
        assert payload["status"] == "ok"
        assert payload["errors"] == []
        assert payload["review_pending"] == []
        relationship = payload["relationships"][0]
        assert relationship["id"] == "quality-priority"
        assert relationship["contract"]["mode"] == "semantic_parity"
        assert relationship["changed_scopes"] == []
        assert relationship["global_files"] == ["core.md"]


def test_allow_review_pending() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        path = root / "core.md"
        path.write_text(
            path.read_text(encoding="utf-8") + "\nupdated\n",
            encoding="utf-8",
        )
        result = run_checker(root, "--allow-review-pending")
        assert_result(
            result,
            succeeds=True,
            contains="[WARN] [quality-priority] 未レビューの cross-scope 変更",
        )
        json_result = run_checker(
            root,
            "--json",
            "--allow-review-pending",
        )
        assert json_result.returncode == 0, json_result.stdout + json_result.stderr
        payload = json.loads(json_result.stdout)
        assert payload["status"] == "review_pending"
        assert len(payload["review_pending"]) == 1


def test_defer_global_review_success() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest, original_policy = prepare_deferred_fixture(root)
        result = run_checker(root, "--json", "--defer-global-review", str(manifest.relative_to(root)))
        assert result.returncode == 0, result.stdout + result.stderr
        payload = json.loads(result.stdout)
        assert payload["status"] == "deferred_global_review"
        assert len(payload["review_pending"]) == 1
        assert payload["deferred_global_review"]["unit"] == "fixture change unit"
        assert payload["deferred_global_review"]["global_files"] == {
            "core.md": hashlib.sha256((root / "core.md").read_bytes()).hexdigest()
        }
        assert (root / "policy" / "checks.json").read_bytes() == original_policy

        extra = root / "topics" / "agent" / "unregistered.md"
        extra.parent.mkdir(parents=True)
        extra.write_text("explicitly recorded global check target\n", encoding="utf-8")
        manifest_data = json.loads(manifest.read_text())
        manifest_data["global_files"]["topics/agent/unregistered.md"] = hashlib.sha256(
            extra.read_bytes()
        ).hexdigest()
        manifest.write_text(json.dumps(manifest_data), encoding="utf-8")
        explicit_extra = run_checker(root, "--defer-global-review", manifest.name)
        assert explicit_extra.returncode == 0, explicit_extra.stdout + explicit_extra.stderr


def test_defer_global_review_records_both_sides_of_staged_rename() -> None:
    for omitted_path in (None, "topics/agent/old.md", "topics/agent/new.md"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root)
            old_path = root / "topics" / "agent" / "old.md"
            old_path.parent.mkdir(parents=True)
            old_path.write_text("rename fixture\n", encoding="utf-8")
            base_revision = init_git_baseline(root)
            subprocess.run(
                ["git", "mv", "topics/agent/old.md", "topics/agent/new.md"],
                cwd=root,
                check=True,
            )
            core = root / "core.md"
            core.write_text(core.read_text(encoding="utf-8") + "global change\n")
            manifest_path = write_defer_manifest(root, base_revision)
            manifest = json.loads(manifest_path.read_text())
            manifest["global_files"]["topics/agent/old.md"] = None
            manifest["global_files"]["topics/agent/new.md"] = hashlib.sha256(
                (root / "topics" / "agent" / "new.md").read_bytes()
            ).hexdigest()
            if omitted_path:
                del manifest["global_files"][omitted_path]
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            result = run_checker(
                root,
                "--json",
                "--defer-global-review",
                manifest_path.name,
            )
            if omitted_path:
                assert result.returncode == 1, result.stdout + result.stderr
                assert "global変更path/contentと一致しません" in (result.stdout + result.stderr)
                continue
            assert result.returncode == 0, result.stdout + result.stderr
            payload = json.loads(result.stdout)
            recorded = payload["deferred_global_review"]["global_files"]
            assert recorded["topics/agent/old.md"] is None
            assert recorded["topics/agent/new.md"] == hashlib.sha256(
                (root / "topics" / "agent" / "new.md").read_bytes()
            ).hexdigest()


def test_defer_global_review_rejects_other_relationship_and_bad_manifest() -> None:
    for mutate in (
        lambda manifest: manifest["relationships"].__setitem__(0, {"id": "unknown", "global_digest": "0" * 64}),
        lambda manifest: manifest["relationships"].__setitem__(0, {"id": "quality-priority"}),
    ):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest_path, _ = prepare_deferred_fixture(root)
            manifest = json.loads(manifest_path.read_text())
            mutate(manifest)
            manifest_path.write_text(json.dumps(manifest))
            result = run_checker(root, "--defer-global-review", manifest_path.name)
            assert result.returncode == 1, result.stdout + result.stderr
            assert "manifest" in (result.stdout + result.stderr)

    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
        root = Path(tmp)
        manifest_path, _ = prepare_deferred_fixture(root)
        external_manifest = Path(outside) / "manifest.json"
        external_manifest.write_bytes(manifest_path.read_bytes())
        manifest_path.unlink()
        manifest_path.symlink_to(external_manifest)
        result = run_checker(root, "--defer-global-review", manifest_path.name)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "リポジトリ内に存在しません" in (result.stdout + result.stderr)

    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
        root = Path(tmp)
        manifest_path, _ = prepare_deferred_fixture(root)
        external_file = Path(outside) / "rule.md"
        external_file.write_text("external\n", encoding="utf-8")
        escaped_global = root / "topics" / "agent" / "escaped.md"
        escaped_global.parent.mkdir(parents=True)
        escaped_global.symlink_to(external_file)
        result = run_checker(root, "--defer-global-review", manifest_path.name)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "global変更pathがリポジトリ外を指しています" in (result.stdout + result.stderr)


def test_defer_global_review_rejects_template_and_unregistered_global_changes() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest_path, _ = prepare_deferred_fixture(root)
        template_file = root / TEMPLATE_COPY_ROOT / "docs" / "development.md"
        template_file.write_text(
            template_file.read_text(encoding="utf-8") + "\ntemplate changed\n",
            encoding="utf-8",
        )
        result = run_checker(root, "--defer-global-review", manifest_path.name)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "template scopeにも未レビュー変更" in (result.stdout + result.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest_path, _ = prepare_deferred_fixture(root)
        extra = root / "topics" / "agent" / "unregistered.md"
        extra.parent.mkdir(parents=True)
        extra.write_text("unregistered global path\n", encoding="utf-8")
        result = run_checker(root, "--defer-global-review", manifest_path.name)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "global変更path/contentと一致しません" in (result.stdout + result.stderr)


def test_defer_global_review_rejects_no_change_and_digest_mismatch() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        base_revision = init_git_baseline(root)
        manifest_path = write_defer_manifest(root, base_revision)
        manifest = json.loads(manifest_path.read_text())
        manifest["global_files"] = {}
        manifest_path.write_text(json.dumps(manifest))
        result = run_checker(root, "--defer-global-review", manifest_path.name)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "global_files は無変更指定を避けるため空にできません" in (result.stdout + result.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest_path, _ = prepare_deferred_fixture(root)
        manifest = json.loads(manifest_path.read_text())
        manifest["relationships"][0]["global_digest"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest))
        result = run_checker(root, "--defer-global-review", manifest_path.name)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "global_digest が現在値と一致しません" in (result.stdout + result.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest_path, _ = prepare_deferred_fixture(root)
        core = root / "core.md"
        core.write_text(core.read_text(encoding="utf-8") + "changed after manifest\n")
        result = run_checker(root, "--defer-global-review", manifest_path.name)
        assert result.returncode == 1, result.stdout + result.stderr
        assert "global変更path/contentと一致しません" in (result.stdout + result.stderr)


def test_defer_global_review_requires_targeted_mode() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest_path, _ = prepare_deferred_fixture(root)
        result = run_checker(root)
        assert result.returncode == 1, result.stdout + result.stderr
        combined = run_checker(
            root,
            "--allow-review-pending",
            "--defer-global-review",
            manifest_path.name,
        )
        assert combined.returncode == 2, combined.stdout + combined.stderr
        duplicate = run_checker(
            root,
            "--defer-global-review",
            manifest_path.name,
            "--defer-global-review",
            manifest_path.name,
        )
        assert duplicate.returncode == 2, duplicate.stdout + duplicate.stderr

    check_all = (ROOT / "scripts" / "check-all.sh").read_text(encoding="utf-8")
    assert 'check-project-template.py" --defer-global-review "$DEFER_GLOBAL_REVIEW_MANIFEST"' in check_all
    assert "cannot be combined" in check_all
    rejected = subprocess.run(
        [
            str(ROOT / "scripts" / "check-all.sh"),
            "--allow-cross-scope-review-pending",
            "--defer-global-review",
            "manifest.json",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert rejected.returncode == 2, rejected.stdout + rejected.stderr


def test_legacy_template_copy_path() -> None:
    legacy_component = ROOT / "project-template"
    assert legacy_component.is_symlink(), "旧コンポーネントパスは互換 symlink"
    assert os.readlink(legacy_component) == TEMPLATE_COMPONENT
    legacy_copy_root = legacy_component / "template"
    assert legacy_copy_root.is_dir()
    assert legacy_copy_root.resolve() == (ROOT / TEMPLATE_COPY_ROOT).resolve()


def main() -> int:
    tests = [
        test_valid_fixture,
        test_legacy_template_copy_path,
        test_missing_required_file,
        test_missing_worktreeinclude_file,
        test_missing_worktreeinclude_entry,
        test_extra_worktreeinclude_entry,
        test_worktreeinclude_entry_not_ignored,
        test_wrong_required_symlink,
        test_forbidden_local_path,
        test_broken_markdown_link,
        test_escaping_markdown_link,
        test_escaping_symlink,
        test_sensitive_content,
        test_unreviewed_one_sided_change,
        test_synchronized_two_sided_change,
        test_reviewed_intentional_one_sided_change,
        test_stable_invariant_drift,
        test_unrelated_change_is_ignored,
        test_overlap_map_registration_drift,
        test_missing_contract_field,
        test_invalid_contract_mode,
        test_empty_scope_globs,
        test_scope_glob_boundary,
        test_relationship_file_coverage,
        test_relationship_file_coverage_drift,
        test_sdd_protocol_coverage_survives_review_update,
        test_error_logging_coverage_survives_review_update,
        test_doc_lifecycle_coverage_survives_review_update,
        test_role_review_relationship_coverage_survives_review_update,
        test_unknown_stable_invariant_relationship,
        test_json_snapshot,
        test_allow_review_pending,
        test_defer_global_review_success,
        test_defer_global_review_records_both_sides_of_staged_rename,
        test_defer_global_review_rejects_other_relationship_and_bad_manifest,
        test_defer_global_review_rejects_template_and_unregistered_global_changes,
        test_defer_global_review_rejects_no_change_and_digest_mismatch,
        test_defer_global_review_requires_targeted_mode,
    ]
    for test in tests:
        test()
        print(f"[PASS] {test.__name__}")
    print(f"project-template checks smoke test: {len(tests)}/{len(tests)} passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
