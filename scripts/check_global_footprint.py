#!/usr/bin/env python3
"""グローバルルールの増減を監視する。"""

from __future__ import annotations

import json
from pathlib import Path

import tiktoken

ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = ROOT / "policy" / "global-footprint-baseline.json"
MODEL_NAME = "gpt-5"
TARGET_GLOBS = ("core.md", "topics/**/*.md", "entrypoints/*.md")


def resolve_encoder():
    try:
        return tiktoken.encoding_for_model(MODEL_NAME)
    except KeyError:
        return tiktoken.get_encoding("o200k_base")


def collect_metrics() -> dict:
    encoder = resolve_encoder()
    files: dict[str, dict[str, int]] = {}
    seen: set[Path] = set()

    for pattern in TARGET_GLOBS:
        for path in sorted(ROOT.glob(pattern)):
            if not path.is_file() or path in seen:
                continue
            seen.add(path)
            rel = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            files[rel] = {
                "lines": len(text.splitlines()),
                "token_count": len(encoder.encode(text)),
            }

    def summarize(paths: list[str]) -> dict[str, int]:
        return {
            "file_count": len(paths),
            "lines": sum(files[p]["lines"] for p in paths),
            "token_count": sum(files[p]["token_count"] for p in paths),
        }

    core_paths = [p for p in files if p == "core.md"]
    topic_paths = [p for p in files if p.startswith("topics/")]
    entry_paths = [p for p in files if p.startswith("entrypoints/")]
    all_paths = sorted(files.keys())

    return {
        "model": MODEL_NAME,
        "files": files,
        "groups": {
            "core": summarize(core_paths),
            "topics": summarize(topic_paths),
            "entrypoints": summarize(entry_paths),
            "all": summarize(all_paths),
        },
    }


def compare(baseline: dict, current: dict) -> list[str]:
    msgs: list[str] = []

    b_files = set(baseline.get("files", {}).keys())
    c_files = set(current.get("files", {}).keys())

    added = sorted(c_files - b_files)
    removed = sorted(b_files - c_files)
    if added:
        msgs.append(f"ファイル追加: {', '.join(added)}")
    if removed:
        msgs.append(f"ファイル削除: {', '.join(removed)}")

    for group in ("core", "topics", "entrypoints", "all"):
        b = baseline.get("groups", {}).get(group, {})
        c = current.get("groups", {}).get(group, {})
        for key in ("file_count", "lines", "token_count"):
            bv = int(b.get(key, 0))
            cv = int(c.get(key, 0))
            delta = cv - bv
            if delta:
                sign = "+" if delta > 0 else ""
                msgs.append(f"{group}.{key}: {bv} -> {cv} ({sign}{delta})")

    return msgs


def main() -> int:
    print("=== グローバルルール増減モニタ ===")

    if not BASELINE_PATH.exists():
        print(f"[ERROR] ベースラインが見つかりません: {BASELINE_PATH.relative_to(ROOT)}")
        print("[INFO] まず `uv run python scripts/update_global_footprint_baseline.py` を実行してください。")
        return 1

    baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    current = collect_metrics()
    changes = compare(baseline, current)

    if not changes:
        print("[OK] ベースラインとの差分はありません。")
        return 0

    for msg in changes:
        print(f"[WARN] {msg}")

    print("\n[INFO] 変更が意図通りなら、`uv run python scripts/update_global_footprint_baseline.py` でベースラインを更新してください。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
