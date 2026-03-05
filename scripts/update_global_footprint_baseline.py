#!/usr/bin/env python3
"""グローバルルール増減監視のベースラインを更新する。"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from check_global_footprint import collect_metrics

ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = ROOT / "policy" / "global-footprint-baseline.json"


def main() -> int:
    data = collect_metrics()
    data["generated_at"] = datetime.now(timezone.utc).isoformat()

    BASELINE_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    all_group = data["groups"]["all"]
    print("=== グローバルルール増減モニタ（ベースライン更新）===")
    print(f"[OK] {BASELINE_PATH.relative_to(ROOT)} を更新しました。")
    print(
        "[INFO] all: "
        f"files={all_group['file_count']} "
        f"lines={all_group['lines']} "
        f"token_count={all_group['token_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
