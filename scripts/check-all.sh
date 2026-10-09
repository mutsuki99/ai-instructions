#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ALLOW_CROSS_SCOPE_REVIEW_PENDING=0
DEFER_GLOBAL_REVIEW_MANIFEST=""

while [[ "$#" -gt 0 ]]; do
  case "$1" in
    --allow-cross-scope-review-pending)
      ALLOW_CROSS_SCOPE_REVIEW_PENDING=1
      shift
      ;;
    --defer-global-review)
      if [[ "$#" -lt 2 || -z "$2" ]]; then
        echo "--defer-global-review requires a manifest path" >&2
        exit 2
      fi
      if [[ -n "$DEFER_GLOBAL_REVIEW_MANIFEST" ]]; then
        echo "--defer-global-review may be specified only once" >&2
        exit 2
      fi
      DEFER_GLOBAL_REVIEW_MANIFEST="$2"
      shift 2
      ;;
    *)
      echo "usage: $0 [--allow-cross-scope-review-pending | --defer-global-review MANIFEST.json]" >&2
      exit 2
      ;;
  esac
done
if [[ "$ALLOW_CROSS_SCOPE_REVIEW_PENDING" -eq 1 && -n "$DEFER_GLOBAL_REVIEW_MANIFEST" ]]; then
  echo "--allow-cross-scope-review-pending and --defer-global-review cannot be combined" >&2
  exit 2
fi

echo "== ルールドキュメント検証を開始します =="
uv run python "$ROOT_DIR/scripts/check-consistency.py"
uv run python "$ROOT_DIR/scripts/test_consistency.py"
if [[ "$ALLOW_CROSS_SCOPE_REVIEW_PENDING" -eq 1 ]]; then
  uv run python "$ROOT_DIR/scripts/check-project-template.py" --allow-review-pending
elif [[ -n "$DEFER_GLOBAL_REVIEW_MANIFEST" ]]; then
  uv run python "$ROOT_DIR/scripts/check-project-template.py" --defer-global-review "$DEFER_GLOBAL_REVIEW_MANIFEST"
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
