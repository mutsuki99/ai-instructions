#!/usr/bin/env python3
"""project-template 検証スクリプトの smoke tests。"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "scripts" / "check-project-template.py"


def write_fixture(root: Path) -> None:
    component = root / "project-template"
    template = component / "template"
    docs = template / "docs"
    docs.mkdir(parents=True)
    (component / "AGENTS.md").write_text("# component\n", encoding="utf-8")
    (template / "AGENTS.md").write_text("# template\n", encoding="utf-8")
    (template / "CLAUDE.md").symlink_to("AGENTS.md")
    (template / "README.md").write_text(
        "# template\n\n[docs](docs/README.md)\n", encoding="utf-8"
    )
    (docs / "README.md").write_text("# docs\n", encoding="utf-8")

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
        }
    }
    (policy / "checks.json").write_text(
        json.dumps(config, ensure_ascii=False), encoding="utf-8"
    )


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
    ]
    for test in tests:
        test()
        print(f"[PASS] {test.__name__}")
    print(f"project-template checks smoke test: {len(tests)}/{len(tests)} passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
