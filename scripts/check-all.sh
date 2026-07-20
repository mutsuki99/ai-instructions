#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "== ルールドキュメント検証を開始します =="
uv run python "$ROOT_DIR/scripts/check-consistency.py"
uv run python "$ROOT_DIR/scripts/test_consistency.py"
uv run python "$ROOT_DIR/scripts/check-project-template.py"
uv run python "$ROOT_DIR/scripts/test_project_template_checks.py"
"$ROOT_DIR/scripts/hooks/test-doc-classify-precommit.sh"
"$ROOT_DIR/scripts/hooks/test-worktree-edit-guard.sh"
uv run python "$ROOT_DIR/scripts/check-size.py"
uv run python "$ROOT_DIR/scripts/check_global_footprint.py"
uv run python "$ROOT_DIR/scripts/test_footprint_monitoring.py"
echo "== ルールドキュメント検証が完了しました =="
