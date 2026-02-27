#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "== ルールドキュメント検証を開始します =="
python3 "$ROOT_DIR/scripts/check-consistency.py"
python3 "$ROOT_DIR/scripts/check-size.py"
echo "== ルールドキュメント検証が完了しました =="
