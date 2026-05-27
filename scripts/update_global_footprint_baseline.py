#!/usr/bin/env python3
"""グローバルルール増減監視のベースラインを更新する。"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import check_global_footprint as footprint
from check_global_footprint import collect_metrics

# CHECK_ROOT / CHECK_BASELINE_PATH 環境変数オーバーライドを check_global_footprint と
# 共有することで、collect_metrics が読む root と書き込み先 baseline のずれを防ぐ。
ROOT = footprint.ROOT
BASELINE_PATH = footprint.BASELINE_PATH


def print_approval_warning() -> None:
    """承認制を運用ルールで担保するための警告を標準エラーへ出力する。"""
    print("[WARN] このスクリプトは baseline を上書きします。", file=sys.stderr)
    print("[WARN] AI エージェントは独自判断で実行しないでください。", file=sys.stderr)
    print("[WARN] ユーザーが差分を確認し明示承認した場合のみ実行してください。", file=sys.stderr)
    print("[WARN] 詳細: local/global-rule-monitoring.md", file=sys.stderr)


def main() -> int:
    print_approval_warning()

    data = collect_metrics()
    data["generated_at"] = datetime.now(timezone.utc).isoformat()

    BASELINE_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    all_group = data["groups"]["all"]
    print("=== グローバルルール増減モニタ（ベースライン更新）===")
    # CHECK_BASELINE_PATH を CHECK_ROOT 外に向けた場合 relative_to は落ちるため、
    # ValueError を catch して絶対パス表示にフォールバックする。
    try:
        display_path = BASELINE_PATH.relative_to(ROOT)
    except ValueError:
        display_path = BASELINE_PATH
    print(f"[OK] {display_path} を更新しました。")
    print(
        "[INFO] all: "
        f"files={all_group['file_count']} "
        f"lines={all_group['lines']} "
        f"token_count={all_group['token_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
