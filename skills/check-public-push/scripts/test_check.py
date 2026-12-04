#!/usr/bin/env python3
"""Exercise the unpublished range, including deleted and merge-only content."""

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check


class EmailAttributionTest(unittest.TestCase):
    def test_only_the_confirmed_claude_attribution_is_exempt(self):
        claude_email = "noreply" + "@anthropic.com"
        other_email = "contributor" + "@example.net"
        trailer = f"Co-authored-by: Claude <{claude_email}>"
        text = "\n".join([
            f"    - `{trailer}`",
            f"        {trailer}",
            f"Contact: {claude_email}",
            f"Co-authored-by: Contributor <{claude_email}>",
            f"Co-authored-by: Claude <{other_email}>",
            f"{trailer} {other_email}",
            f"Contact: {other_email}",
        ])

        self.assertEqual(list(check.findings(text, [], set())), [
            ("email", 3), ("email", 4), ("email", 5), ("email", 6), ("email", 7),
        ])
        self.assertEqual(list(check.findings(trailer, [], set(), is_path=True)), [("email", 1)])


class RangeTest(unittest.TestCase):
    def test_unpublished_objects_and_redacted_output(self):
        project = Path(__file__).resolve().parents[3]
        scratch = project / "tmp"
        scratch.mkdir(exist_ok=True)
        previous_cwd = Path.cwd()
        with tempfile.TemporaryDirectory(dir=scratch) as work, patch.dict(os.environ, {
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "1+fixture@users.noreply.github.com",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "1+fixture@users.noreply.github.com",
        }):
            sandbox = Path(work)
            (sandbox / "repo").mkdir()
            (sandbox / "scanner").mkdir()
            os.chdir(sandbox / "repo")
            try:
                self.exercise_range(sandbox / "scanner")
            finally:
                os.chdir(previous_cwd)

    def exercise_range(self, scanner):
        git = check.git
        git("init", "-b", "main")
        Path("policy").mkdir()
        term = "Fixture-Restricted-Project"
        policy = Path(check.POLICY_PATH)
        policy.write_text(json.dumps({"forbidden_patterns": [
            {"name": check.INTERNAL_PROJECT_RULE, "patterns": [term]},
        ]}, indent=2))
        Path("published.txt").write_text(f"Already published {term}\n")
        git("add", ".")
        git("commit", "-m", "Published baseline")
        base = git("rev-parse", "HEAD").decode().strip()

        Path("safe.txt").write_text("General instructions\n")
        policy.write_text(policy.read_text() + "\n")
        git("add", "safe.txt", check.POLICY_PATH)
        git("commit", "-m", "Safe change")
        clean = git("rev-parse", "HEAD").decode().strip()
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(check.scan_range(base, clean, scanner), (1, 2, 0))
        self.assertEqual(output.getvalue(), "")

        git("switch", "-c", "feature")
        token = "ghp_" + "J5k9M2p3N4q7R6t1U8v0W2x3Y4z7B6c9F0D1"
        Path("removed.txt").write_text(f"token = {token}\n")
        git("add", "removed.txt")
        git("commit", "-m", "Fixture credential")
        removed = git("rev-parse", "HEAD").decode().strip()
        git("rm", "removed.txt")
        git("commit", "-m", "Delete fixture credential")
        git("switch", "main")
        git("merge", "--no-ff", "--no-commit", "feature")
        Path(f"{term}.txt").write_text(f"Reference to {term}\n")
        Path("image.png").write_bytes(b"\x00opaque fixture")
        git("add", ".")
        git("commit", "-m", f"Merge with {term}")
        tip = git("rev-parse", "HEAD").decode().strip()

        with redirect_stdout(io.StringIO()) as output:
            commits, _, count = check.scan_range(base, tip, scanner)
        report = output.getvalue()
        self.assertEqual(commits, 4)
        self.assertEqual(count, 5)
        self.assertRegex(report, rf"commit={removed} .* source=blob .*kind=gitleaks")
        self.assertRegex(report, rf"commit={tip} source=metadata .*kind=internal-project")
        self.assertRegex(report, rf"commit={tip} .* source=path .*kind=internal-project")
        self.assertRegex(report, rf"commit={tip} .* source=blob .*kind=internal-project")
        self.assertRegex(report, rf"commit={tip} .* source=blob .*kind=manual-content-review")
        self.assertFalse(token in report or term in report or "removed.txt" in report)


if __name__ == "__main__":
    unittest.main()
