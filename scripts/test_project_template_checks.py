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
    component = root / "project-template"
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
            "component_root": "project-template",
            "copy_root": "project-template/template",
            "required_files": [
                "AGENTS.md",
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
            "overlap_map": "project-template/docs/rule-overlap-map.md",
            "relationships": [
                {
                    "id": "quality-priority",
                    "global_globs": ["core.md"],
                    "template_globs": [
                        "project-template/template/docs/development.md"
                    ],
                    "review": {},
                }
            ],
            "stable_invariants": [
                {
                    "id": "quality-priority-order",
                    "type": "ordered_markers",
                    "files": {
                        "core.md": [
                            "1. **セキュリティ**",
                            "2. **正しさ**",
                            "3. **保守性**",
                            "4. **速度**",
                        ],
                        "project-template/template/docs/development.md": [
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


def run_checker(root: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["CHECK_ROOT"] = str(root)
    env["CHECK_CONFIG_PATH"] = str(root / "policy" / "checks.json")
    return subprocess.run(
        [sys.executable, str(CHECKER)],
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )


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
        (root / "project-template" / "template" / "README.md").unlink()
        assert_result(run_checker(root), succeeds=False, contains="必須ファイル")


def test_wrong_required_symlink() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        link = root / "project-template" / "template" / "CLAUDE.md"
        link.unlink()
        link.symlink_to("README.md")
        assert_result(run_checker(root), succeeds=False, contains="symlink target")


def test_forbidden_local_path() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / "project-template" / ".serena").mkdir()
        assert_result(run_checker(root), succeeds=False, contains="禁止パス")


def test_broken_markdown_link() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        readme = root / "project-template" / "template" / "README.md"
        readme.write_text("[missing](docs/missing.md)\n", encoding="utf-8")
        assert_result(run_checker(root), succeeds=False, contains="リンク切れ")


def test_escaping_markdown_link() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        readme = root / "project-template" / "template" / "README.md"
        readme.write_text("[outside](../../AGENTS.md)\n", encoding="utf-8")
        assert_result(run_checker(root), succeeds=False, contains="コピー範囲外")


def test_escaping_symlink() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        (root / "project-template" / "template" / "escape").symlink_to(
            "../../outside"
        )
        assert_result(run_checker(root), succeeds=False, contains="symlink がコピー範囲外")


def test_sensitive_content() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_fixture(root)
        readme = root / "project-template" / "template" / "README.md"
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
            "project-template/template/docs/development.md",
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
        path = root / "project-template" / "template" / "docs" / "development.md"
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
        (root / "project-template" / "docs" / "rule-overlap-map.md").write_text(
            "| ID | 領域 |\n|---|---|\n",
            encoding="utf-8",
        )
        assert_result(
            run_checker(root),
            succeeds=False,
            contains="対応表に未記載",
        )


def main() -> int:
    tests = [
        test_valid_fixture,
        test_missing_required_file,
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
    ]
    for test in tests:
        test()
        print(f"[PASS] {test.__name__}")
    print(f"project-template checks smoke test: {len(tests)}/{len(tests)} passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
