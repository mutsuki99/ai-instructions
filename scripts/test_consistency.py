#!/usr/bin/env python3
"""check-consistency.py の構造検証 smoke test。"""

from __future__ import annotations

import importlib.util
import tempfile
from pathlib import Path


SCRIPT = Path(__file__).with_name("check-consistency.py")
SPEC = importlib.util.spec_from_file_location("check_consistency", SCRIPT)
assert SPEC and SPEC.loader
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def make_root(*, nested: bool = False) -> Path:
    root = Path(tempfile.mkdtemp(prefix="consistency-test-"))
    topic = root / "topics" / "dev"
    topic.mkdir(parents=True)
    if nested:
        topic = topic / "nested"
        topic.mkdir()
    (topic / "sample.md").write_text("# sample\n", encoding="utf-8")
    tick = "`"
    (root / "README.md").write_text(f"| {tick}topics/dev/{tick} | dev |\n", encoding="utf-8")
    (root / "core.md").write_text(f"- {tick}topics/dev/{tick}\n", encoding="utf-8")
    return root


def run_structure(root: Path, required_files: list[str]) -> list[str]:
    checker.ROOT = root
    result = checker.CheckResult()
    config = {
        "required_files": required_files,
        "index_checks": {
            "topics_dir": "topics",
            "readme_file": "README.md",
            "core_file": "core.md",
        },
    }
    checker.check_required_files(config, result)
    checker.check_registered_topic_files(config, result)
    checker.check_topic_indexes(config, result)
    return result.errors


def run_sync(root: Path, entrypoint_text: str) -> list[str]:
    checker.ROOT = root
    (root / "topics" / "git").mkdir(parents=True)
    (root / "entrypoints").mkdir()
    (root / "topics" / "git" / "workflow.md").write_text(
        "canonical source\n", encoding="utf-8"
    )
    (root / "entrypoints" / "commit.md").write_text(
        entrypoint_text, encoding="utf-8"
    )
    result = checker.CheckResult()
    checker.check_codex_app_sync(
        {
            "codex_app_sync": [
                {
                    "name": "fixture",
                    "entrypoint": "entrypoints/commit.md",
                    "sources": ["topics/git/workflow.md"],
                    "source_markers": {
                        "topics/git/workflow.md": ["branch-check"]
                    },
                    "required_keywords": ["required-keyword"],
                }
            ]
        },
        result,
    )
    return result.errors


def main() -> int:
    valid = make_root()
    errors = run_structure(valid, ["topics/dev/sample.md"])
    assert not errors, errors
    print("[PASS] registered one-level topic")

    unregistered = make_root()
    errors = run_structure(unregistered, [])
    assert any("required_files 未登録" in error for error in errors), errors
    print("[PASS] unregistered topic is rejected")

    nested = make_root(nested=True)
    errors = run_structure(nested, ["topics/dev/nested/sample.md"])
    assert any("2 段以上" in error for error in errors), errors
    print("[PASS] nested topic is rejected")

    synced = Path(tempfile.mkdtemp(prefix="consistency-sync-test-"))
    errors = run_sync(synced, "required-keyword\nbranch-check\n")
    assert not errors, errors
    print("[PASS] source marker sync")

    missing_marker = Path(tempfile.mkdtemp(prefix="consistency-sync-test-"))
    errors = run_sync(missing_marker, "required-keyword\n")
    assert any("source marker が不足" in error for error in errors), errors
    print("[PASS] missing source marker is rejected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
