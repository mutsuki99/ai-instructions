#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ALLOW_CROSS_SCOPE_REVIEW_PENDING=0

if [[ "${1:-}" == "--allow-cross-scope-review-pending" ]]; then
  ALLOW_CROSS_SCOPE_REVIEW_PENDING=1
  shift
fi
if [[ "$#" -ne 0 ]]; then
  echo "usage: $0 [--allow-cross-scope-review-pending]" >&2
  exit 2
fi

echo "== ルールドキュメント検証を開始します =="
uv run python "$ROOT_DIR/scripts/check-consistency.py"
uv run python "$ROOT_DIR/scripts/test_consistency.py"
if [[ "$ALLOW_CROSS_SCOPE_REVIEW_PENDING" -eq 1 ]]; then
  uv run python "$ROOT_DIR/scripts/check-project-template.py" --allow-review-pending
else
  uv run python "$ROOT_DIR/scripts/check-project-template.py"
fi
uv run python "$ROOT_DIR/scripts/test_project_template_checks.py"
"$ROOT_DIR/scripts/hooks/test-doc-classify-precommit.sh"
"$ROOT_DIR/scripts/hooks/test-worktree-edit-guard.sh"
"$ROOT_DIR/skills/generating-project-docs/scripts/test-check-scratch-path.sh"
uv run python "$ROOT_DIR/scripts/check-size.py"
uv run python "$ROOT_DIR/scripts/check_global_footprint.py"
uv run python "$ROOT_DIR/scripts/test_footprint_monitoring.py"
echo "== ルールドキュメント検証が完了しました =="
