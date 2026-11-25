#!/usr/bin/env python3
"""footprint 監視スクリプトの smoke test。

pytest 等の追加依存は使わず、Python 標準ライブラリのみで構成する。
`CHECK_ROOT` / `CHECK_CONFIG_PATH` / `CHECK_BASELINE_PATH` 環境変数で
mock 環境に向けて subprocess 実行し、stdout/stderr/exit code を assert する。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPTS_DIR.parent
CHECK_FOOTPRINT = SCRIPTS_DIR / "check_global_footprint.py"
CHECK_SIZE = SCRIPTS_DIR / "check-size.py"


def write_minimal_tree(root: Path, *, core_tokens: int = 50, topics_tokens: int = 50, entrypoints_tokens: int = 50) -> None:
    """テスト用の最小ツリー (core.md / topics/x.md / entrypoints/x.md) を生成する。

    各引数は概ねの token 量を制御するための文字数の目安。
    `gpt-5` の o200k_base エンコーダで日本語 1 文字 ~1-2 token 程度のため、
    本テストでは厳密な値は問わず「ファイルが存在し group 集計される」点を検証する。
    """
    (root / "policy").mkdir(parents=True, exist_ok=True)
    (root / "topics" / "demo").mkdir(parents=True, exist_ok=True)
    (root / "entrypoints").mkdir(parents=True, exist_ok=True)

    (root / "core.md").write_text("# core\n" + ("x" * core_tokens) + "\n", encoding="utf-8")
    (root / "topics" / "demo" / "a.md").write_text(
        "# topic a\n" + ("y" * topics_tokens) + "\n", encoding="utf-8"
    )
    (root / "entrypoints" / "e.md").write_text(
        "# entry\n" + ("z" * entrypoints_tokens) + "\n", encoding="utf-8"
    )


def write_baseline_matching(root: Path) -> None:
    """現状のツリーに完全一致する baseline を作る (差分なし)。"""
    env = os.environ.copy()
    env["CHECK_ROOT"] = str(root)
    env["CHECK_CONFIG_PATH"] = str(root / "policy" / "checks.json")
    env["CHECK_BASELINE_PATH"] = str(root / "policy" / "global-footprint-baseline.json")

    # check_global_footprint をモジュールとして importable にするため PYTHONPATH を SCRIPTS_DIR に
    env["PYTHONPATH"] = str(SCRIPTS_DIR) + os.pathsep + env.get("PYTHONPATH", "")

    # 直接 collect_metrics を呼ぶための inline スクリプト
    snippet = (
        "import json, os\n"
        "from datetime import datetime, timezone\n"
        "from pathlib import Path\n"
        "import check_global_footprint as m\n"
        "data = m.collect_metrics()\n"
        "data['generated_at'] = datetime.now(timezone.utc).isoformat()\n"
        "Path(os.environ['CHECK_BASELINE_PATH']).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\\n', encoding='utf-8')\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", snippet],
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"baseline 生成失敗: {result.stderr}")


def run_check_footprint(root: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["CHECK_ROOT"] = str(root)
    env["CHECK_CONFIG_PATH"] = str(root / "policy" / "checks.json")
    env["CHECK_BASELINE_PATH"] = str(root / "policy" / "global-footprint-baseline.json")
    return subprocess.run(
        [sys.executable, str(CHECK_FOOTPRINT)],
        env=env,
        capture_output=True,
        text=True,
    )


def run_check_size(root: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["CHECK_ROOT"] = str(root)
    env["CHECK_CONFIG_PATH"] = str(root / "policy" / "checks.json")
    return subprocess.run(
        [sys.executable, str(CHECK_SIZE)],
        env=env,
        capture_output=True,
        text=True,
    )


def write_config(root: Path, config: dict) -> None:
    (root / "policy").mkdir(parents=True, exist_ok=True)
    (root / "policy" / "checks.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def get_current_group_tokens(root: Path, group: str) -> int:
    """現状ツリーの指定 group の token_count を取得する。"""
    env = os.environ.copy()
    env["CHECK_ROOT"] = str(root)
    env["CHECK_CONFIG_PATH"] = str(root / "policy" / "checks.json")
    env["CHECK_BASELINE_PATH"] = str(root / "policy" / "global-footprint-baseline.json")
    env["PYTHONPATH"] = str(SCRIPTS_DIR) + os.pathsep + env.get("PYTHONPATH", "")

    snippet = (
        "import json\n"
        "import check_global_footprint as m\n"
        f"data = m.collect_metrics()\n"
        f"print(data['groups']['{group}']['token_count'])\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", snippet],
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"token 計測失敗: {result.stderr}")
    return int(result.stdout.strip())


# ----------------------------- test cases -----------------------------


def test_case_1_no_group_limits_backward_compat() -> None:
    """ケース 1: group_limits 不在 → 既存挙動 (baseline 差分なし → exit 0, WARN なし)"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)
        write_config(root, {})  # group_limits 不在
        write_baseline_matching(root)

        result = run_check_footprint(root)

        assert result.returncode == 0, f"exit code: {result.returncode}, stderr: {result.stderr}"
        assert "[ERROR]" not in result.stdout, f"unexpected ERROR: {result.stdout}"
        assert "[WARN]" not in result.stdout, f"unexpected WARN: {result.stdout}"
        assert "差分はありません" in result.stdout
        print("[PASS] case 1: group_limits 不在で既存挙動 (exit 0, WARN 0)")


def test_case_2_group_limits_near_soft_warn() -> None:
    """ケース 2: 残マージン < 5% → WARN 出力 1 件、exit 0"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)
        write_config(root, {})  # まず空で書いて token を計測
        actual = get_current_group_tokens(root, "core")

        # 残マージン < 5% を確実に発火させるため soft = actual + ceil(actual * 0.04) 程度
        # actual=N, soft=S, margin = (S-N)/S * 100。S=N+1 で margin=1/(N+1)*100。
        # N=11 なら 8.3% で NG。S=N にすると margin=0% で発火。
        # ここでは soft=actual で 0% margin にする (current <= soft も成立)。
        soft = actual
        hard = soft * 2
        config = {
            "group_limits": [
                {"name": "core 合算", "group": "core", "soft": {"token_count": soft}, "hard": {"token_count": hard}}
            ]
        }
        write_config(root, config)
        write_baseline_matching(root)

        result = run_check_footprint(root)

        assert result.returncode == 0, f"exit code: {result.returncode}, stdout: {result.stdout}"
        assert "[ERROR]" not in result.stdout, f"unexpected ERROR: {result.stdout}"
        assert "soft 直前に到達" in result.stdout, f"expected near-soft WARN, got: {result.stdout}"
        print("[PASS] case 2: 残マージン < 5% で WARN 1 件、exit 0")


def test_case_3_group_limits_over_soft() -> None:
    """ケース 3: current > soft → WARN 1 件、exit 0"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)
        write_config(root, {})
        actual = get_current_group_tokens(root, "core")

        soft = max(1, actual - 5)
        hard = actual + 1000
        config = {
            "group_limits": [
                {"name": "core 合算", "group": "core", "soft": {"token_count": soft}, "hard": {"token_count": hard}}
            ]
        }
        write_config(root, config)
        write_baseline_matching(root)

        result = run_check_footprint(root)

        assert result.returncode == 0, f"exit code: {result.returncode}, stdout: {result.stdout}"
        assert "[ERROR]" not in result.stdout
        assert f"soft={soft} を超過" in result.stdout, f"expected over-soft WARN: {result.stdout}"
        print("[PASS] case 3: current > soft で WARN 1 件、exit 0")


def test_case_4_group_limits_over_hard() -> None:
    """ケース 4: current > hard → ERROR 出力、exit 1"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)
        write_config(root, {})
        actual = get_current_group_tokens(root, "core")

        soft = max(1, actual - 10)
        hard = max(1, actual - 5)
        config = {
            "group_limits": [
                {"name": "core 合算", "group": "core", "soft": {"token_count": soft}, "hard": {"token_count": hard}}
            ]
        }
        write_config(root, config)
        write_baseline_matching(root)

        result = run_check_footprint(root)

        assert result.returncode == 1, f"expected exit 1, got {result.returncode}: {result.stdout}"
        assert f"hard={hard} を超過" in result.stdout, f"expected over-hard ERROR: {result.stdout}"
        print("[PASS] case 4: current > hard で ERROR, exit 1")


def test_case_5_group_limits_invalid() -> None:
    """ケース 5: 不整合 (soft > hard, unknown group) → ERROR, exit 1"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)
        # ケース 5a: soft > hard
        config = {
            "group_limits": [
                {"name": "bad", "group": "core", "soft": {"token_count": 500}, "hard": {"token_count": 100}}
            ]
        }
        write_config(root, config)
        write_baseline_matching(root)

        result = run_check_footprint(root)
        assert result.returncode == 1, f"expected exit 1 (soft>hard), got {result.returncode}: {result.stdout}"
        assert "invalid limits" in result.stdout, f"expected invalid limits ERROR: {result.stdout}"

        # ケース 5b: unknown group
        config = {
            "group_limits": [
                {"name": "unknown", "group": "nope", "soft": {"token_count": 100}, "hard": {"token_count": 200}}
            ]
        }
        write_config(root, config)

        result = run_check_footprint(root)
        assert result.returncode == 1, f"expected exit 1 (unknown group), got {result.returncode}: {result.stdout}"
        assert "unknown group" in result.stdout, f"expected unknown group ERROR: {result.stdout}"

        print("[PASS] case 5: 不整合 (soft>hard, unknown group) で ERROR, exit 1")


def test_case_6_check_size_aggregate_near_soft() -> None:
    """ケース 6: check-size.py の aggregate_limits 残マージン < 5% → WARN"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)

        # core.md の token 数を取得して、aggregate の soft をギリギリに設定
        write_config(root, {})  # group_limits 不在
        actual = get_current_group_tokens(root, "core")

        soft = actual  # 0% margin で WARN 発火を確実にする
        hard = soft * 2
        config = {
            "size_limits": [
                {
                    "name": "Core",
                    "glob": "core.md",
                    "soft": {"token_count": 99999},
                    "hard": {"token_count": 999999},
                },
                {
                    "name": "Topics",
                    "glob": "topics/**/*.md",
                    "soft": {"token_count": 99999},
                    "hard": {"token_count": 999999},
                },
                {
                    "name": "Entrypoints",
                    "glob": "entrypoints/*.md",
                    "soft": {"token_count": 99999},
                    "hard": {"token_count": 999999},
                },
            ],
            "aggregate_limits": [
                {
                    "name": "test 集合",
                    "files": ["core.md"],
                    "soft": {"token_count": soft},
                    "hard": {"token_count": hard},
                }
            ],
        }
        write_config(root, config)

        result = run_check_size(root)

        # exit code は既存挙動に従う (warning のみなら 0)
        assert "soft 直前に到達" in result.stdout, f"expected near-soft WARN: {result.stdout}"
        print("[PASS] case 6: check-size.py aggregate_limits で残マージン < 5% WARN")


def test_case_7_group_limits_missing_threshold() -> None:
    """soft / hard 片方欠落時に missing threshold WARN が出る (Codex レビュー指摘対応)。"""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        write_minimal_tree(root)
        write_config(
            root,
            {
                "group_limits": [
                    {
                        "name": "soft 欠落セット",
                        "group": "core",
                        "hard": {"token_count": 10000},
                    },
                    {
                        "name": "hard 欠落セット",
                        "group": "topics",
                        "soft": {"token_count": 10000},
                    },
                ]
            },
        )
        write_baseline_matching(root)
        result = run_check_footprint(root)

        assert result.returncode == 0, f"expected exit 0, got {result.returncode}: {result.stdout}"
        assert "missing threshold" in result.stdout, f"expected missing threshold WARN: {result.stdout}"
        # soft 欠落・hard 欠落の両方が WARN として出ているはず
        assert result.stdout.count("missing threshold") >= 2, (
            f"expected at least 2 missing threshold WARN, got: {result.stdout}"
        )
        print("[PASS] case 7: soft/hard 片方欠落で missing threshold WARN 2 件")


def test_case_8_baseline_update_respects_check_root() -> None:
    """update_global_footprint_baseline.py が CHECK_ROOT 設定時に
    repo の baseline を上書きせず、一時 root の baseline に書き込むこと (Codex 指摘対応)。"""
    update_script = SCRIPTS_DIR / "update_global_footprint_baseline.py"
    repo_baseline = ROOT_DIR / "policy" / "global-footprint-baseline.json"
    repo_baseline_before = repo_baseline.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        write_minimal_tree(root)

        env = os.environ.copy()
        env["CHECK_ROOT"] = str(root)
        env["CHECK_CONFIG_PATH"] = str(root / "policy" / "checks.json")
        env["CHECK_BASELINE_PATH"] = str(root / "policy" / "global-footprint-baseline.json")

        result = subprocess.run(
            [sys.executable, str(update_script)],
            env=env,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"expected exit 0, got {result.returncode}: {result.stderr}"

        # 一時 root に baseline が書き込まれている
        tmp_baseline = root / "policy" / "global-footprint-baseline.json"
        assert tmp_baseline.exists(), f"baseline should be written to tmp root: {tmp_baseline}"

        # stderr に承認制警告が表示されている
        assert "AI エージェントは独自判断で実行しないでください" in result.stderr, (
            f"approval warning missing in stderr: {result.stderr}"
        )

    # repo の baseline が変更されていない
    repo_baseline_after = repo_baseline.read_text(encoding="utf-8")
    assert repo_baseline_before == repo_baseline_after, (
        "repo baseline must not be modified when CHECK_ROOT points elsewhere"
    )
    print("[PASS] case 8: CHECK_ROOT 下で baseline 更新が tmp に閉じ、承認警告も表示")


def test_case_9_project_template_is_excluded() -> None:
    """project-template 配下が global footprint に混入しないこと。"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)
        template_docs = root / "skills/generating-project-docs/project-template" / "template" / "docs"
        template_docs.mkdir(parents=True)
        (template_docs / "rules.md").write_text("# template rules\n", encoding="utf-8")

        env = os.environ.copy()
        env["CHECK_ROOT"] = str(root)
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import json; from scripts.check_global_footprint import collect_metrics; "
                "print(json.dumps(collect_metrics()))",
            ],
            cwd=ROOT_DIR,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        metrics = json.loads(result.stdout)
        assert not any(
            path.startswith("skills/generating-project-docs/project-template/") for path in metrics["files"]
        ), metrics["files"]
        assert metrics["groups"]["all"]["file_count"] == 3, metrics["groups"]
        print("[PASS] case 9: project-template は global footprint 対象外")


def test_case_10_tokenizer_model_mismatch_is_error() -> None:
    """baseline と current の tokenizer が異なる比較を拒否すること。"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_minimal_tree(root)
        write_config(root, {})
        write_baseline_matching(root)
        baseline_path = root / "policy" / "global-footprint-baseline.json"
        baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
        baseline["model"] = "different-model"
        baseline_path.write_text(json.dumps(baseline), encoding="utf-8")

        result = run_check_footprint(root)

        assert result.returncode == 1, result.stdout
        assert "tokenizer model 不一致" in result.stdout, result.stdout
        print("[PASS] case 10: tokenizer model mismatch is rejected")


def main() -> int:
    cases = [
        test_case_1_no_group_limits_backward_compat,
        test_case_2_group_limits_near_soft_warn,
        test_case_3_group_limits_over_soft,
        test_case_4_group_limits_over_hard,
        test_case_5_group_limits_invalid,
        test_case_6_check_size_aggregate_near_soft,
        test_case_7_group_limits_missing_threshold,
        test_case_8_baseline_update_respects_check_root,
        test_case_9_project_template_is_excluded,
        test_case_10_tokenizer_model_mismatch_is_error,
    ]

    failed = 0
    for case in cases:
        try:
            case()
        except AssertionError as e:
            print(f"[FAIL] {case.__name__}: {e}", file=sys.stderr)
            failed += 1
        except Exception as e:
            print(f"[ERROR] {case.__name__}: {type(e).__name__}: {e}", file=sys.stderr)
            failed += 1

    total = len(cases)
    passed = total - failed
    print(f"\n=== footprint monitoring smoke test: {passed}/{total} passed ===")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
