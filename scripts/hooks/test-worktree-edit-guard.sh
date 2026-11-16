#!/usr/bin/env bash
set -euo pipefail

# 前提: jq / git が必須
if ! command -v jq >/dev/null 2>&1; then
  echo "FAIL: jq is required for testing this hook"
  exit 1
fi
if ! command -v git >/dev/null 2>&1; then
  echo "FAIL: git is required for testing this hook"
  exit 1
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
HOOK="$HERE/worktree-edit-guard.sh"

if [ ! -x "$HOOK" ]; then
  echo "FAIL: hook script not executable: $HOOK"
  exit 1
fi

# Sandbox helpers (macOS BSD mktemp 互換)
TMPROOT="$(mktemp -d "${TMPDIR:-/tmp}/wt-guard-test.XXXXXX")"
trap 'rm -rf "$TMPROOT"' EXIT

# メインチェックアウト + linked worktree を用意し、
# main_root / wt_root を大域変数として設定する
MAIN_ROOT=""
WT_ROOT=""
setup_repo_with_worktree() {
  local base main_root wt_root
  base="$(mktemp -d "$TMPROOT/repo.XXXXXX")"
  main_root="$base/worktrees/main"
  wt_root="$base/wt"
  mkdir -p "$main_root"
  ( cd "$main_root" \
    && git init -q \
    && git config user.email "test@example.com" \
    && git config user.name "test" \
    && echo '# core' > core.md \
    && git add core.md \
    && git commit -q -m init \
    && git worktree add -q "$wt_root" -b work >/dev/null 2>&1 )
  # macOS の /var シンボリックリンク差異を吸収するため実パスに正規化
  MAIN_ROOT="$(cd "$main_root" && pwd -P)"
  WT_ROOT="$(cd "$wt_root" && pwd -P)"
}

# Edit ツールの入力 JSON を組み立てて hook を呼ぶ
run_edit() {
  local cwd="$1" file_path="$2" tool="${3:-Edit}"
  local key="file_path"
  [ "$tool" = "NotebookEdit" ] && key="notebook_path"
  jq -n --arg t "$tool" --arg f "$file_path" --arg c "$cwd" --arg k "$key" \
    '{tool_name:$t, tool_input:{($k):$f}, cwd:$c}' | "$HOOK"
}

decision_of() { printf '%s' "$1" | jq -r '.hookSpecificOutput.permissionDecision // empty' 2>/dev/null || true; }

setup_repo_with_worktree

# Case: worktree 内から worktree ルート外（メインチェックアウト）を Edit → deny
out=$(run_edit "$WT_ROOT" "$MAIN_ROOT/core.md")
if [ "$(decision_of "$out")" != "deny" ]; then
  echo "FAIL: editing main checkout from worktree should deny, got: $out"; exit 1
fi
event=$(printf '%s' "$out" | jq -r '.hookSpecificOutput.hookEventName // empty')
if [ "$event" != "PreToolUse" ]; then
  echo "FAIL: hookEventName should be PreToolUse, got: $event"; exit 1
fi
echo "PASS: worktree→main-checkout Edit → deny"

# Case: worktree 内から worktree コピー（絶対パス）を Edit → 透過
out=$(run_edit "$WT_ROOT" "$WT_ROOT/core.md")
if [ -n "$out" ]; then
  echo "FAIL: editing worktree copy (abs) should be transparent, got: $out"; exit 1
fi
echo "PASS: worktree→worktree-copy (abs) → transparent"

# Case: worktree 内から相対パスを Edit → 透過（cwd 起点で worktree 配下に解決）
out=$(run_edit "$WT_ROOT" "core.md")
if [ -n "$out" ]; then
  echo "FAIL: relative path in worktree should be transparent, got: $out"; exit 1
fi
echo "PASS: worktree→relative path → transparent"

# Security regression: 相対 path traversal で worktree 外へ出る Edit → deny
out=$(run_edit "$WT_ROOT" "../escape.md")
if [ "$(decision_of "$out")" != "deny" ]; then
  echo "FAIL: relative path traversal should deny, got: $out"; exit 1
fi
echo "PASS: relative path traversal → deny"

# Security regression: 許可領域を文字列 prefix にして traversal する Edit → deny
out=$(run_edit "$WT_ROOT" "/tmp/../etc/hosts")
if [ "$(decision_of "$out")" != "deny" ]; then
  echo "FAIL: scratchpad traversal should deny, got: $out"; exit 1
fi
echo "PASS: scratchpad traversal → deny"

# Security regression: worktree 内 symlink から外部へ抜ける Edit → deny
ln -s "$MAIN_ROOT" "$WT_ROOT/outside-link"
out=$(run_edit "$WT_ROOT" "$WT_ROOT/outside-link/core.md")
if [ "$(decision_of "$out")" != "deny" ]; then
  echo "FAIL: symlink escape should deny, got: $out"; exit 1
fi
echo "PASS: symlink escape → deny"

# Security regression: symlink を先に解決してから `..` を評価する
out=$(run_edit "$WT_ROOT" "$WT_ROOT/outside-link/../escape.md")
if [ "$(decision_of "$out")" != "deny" ]; then
  echo "FAIL: symlink/.. escape should deny, got: $out"; exit 1
fi
echo "PASS: symlink/.. escape → deny"

# Case: Write ツールでも同様に deny
out=$(run_edit "$WT_ROOT" "$MAIN_ROOT/core.md" "Write")
if [ "$(decision_of "$out")" != "deny" ]; then
  echo "FAIL: Write to main checkout from worktree should deny, got: $out"; exit 1
fi
echo "PASS: worktree→main-checkout Write → deny"

# Case: NotebookEdit (notebook_path) でも deny
out=$(run_edit "$WT_ROOT" "$MAIN_ROOT/nb.ipynb" "NotebookEdit")
if [ "$(decision_of "$out")" != "deny" ]; then
  echo "FAIL: NotebookEdit to main checkout should deny, got: $out"; exit 1
fi
echo "PASS: worktree→main-checkout NotebookEdit → deny"

# Case: スクラッチパッド(/private/tmp, /tmp)は許可
out=$(run_edit "$WT_ROOT" "/private/tmp/claude-x/scratch/foo.txt")
if [ -n "$out" ]; then
  echo "FAIL: /private/tmp scratchpad should be transparent, got: $out"; exit 1
fi
out=$(run_edit "$WT_ROOT" "/tmp/foo.txt")
if [ -n "$out" ]; then
  echo "FAIL: /tmp scratchpad should be transparent, got: $out"; exit 1
fi
echo "PASS: scratchpad (/private/tmp, /tmp) → transparent"

# Case: HOME 配下の tmp（~/tmp/）は許可
out=$(run_edit "$WT_ROOT" "$HOME/tmp/foo.txt")
if [ -n "$out" ]; then
  echo "FAIL: \$HOME/tmp should be transparent, got: $out"; exit 1
fi
echo "PASS: \$HOME/tmp → transparent"

# Regression: 親パスに worktrees を含むメインチェックアウト → 透過
out=$(run_edit "$MAIN_ROOT" "$MAIN_ROOT/../elsewhere.md")
if [ -n "$out" ]; then
  echo "FAIL: main checkout session should be transparent (guard inactive), got: $out"; exit 1
fi
echo "PASS: main-checkout under worktrees → transparent (guard inactive)"

# Regression: メインチェックアウトのサブディレクトリでも相対パスに影響されない
mkdir -p "$MAIN_ROOT/nested"
out=$(run_edit "$MAIN_ROOT/nested" "$MAIN_ROOT/../elsewhere.md")
if [ -n "$out" ]; then
  echo "FAIL: main checkout subdirectory should be transparent, got: $out"; exit 1
fi
echo "PASS: main-checkout subdirectory → transparent (guard inactive)"

# Regression: メインチェックアウトへの symlink 経由でも同じ実体として判定する
ln -s "$MAIN_ROOT" "$TMPROOT/main-link"
out=$(run_edit "$TMPROOT/main-link" "$MAIN_ROOT/../elsewhere.md")
if [ -n "$out" ]; then
  echo "FAIL: symlink to main checkout should be transparent, got: $out"; exit 1
fi
echo "PASS: symlink to main-checkout → transparent (guard inactive)"

# Case: bypass 環境変数 → 透過
out=$(AI_WORKTREE_EDIT_ACK=1 run_edit "$WT_ROOT" "$MAIN_ROOT/core.md")
if [ -n "$out" ]; then
  echo "FAIL: AI_WORKTREE_EDIT_ACK should bypass, got: $out"; exit 1
fi
echo "PASS: AI_WORKTREE_EDIT_ACK bypass → transparent"

# Regression: 対象外ツール(Bash)は透過
out=$(printf '%s' '{"tool_name":"Bash","tool_input":{"command":"ls"},"cwd":"'"$WT_ROOT"'"}' | "$HOOK")
if [ -n "$out" ]; then
  echo "FAIL: Bash tool should be transparent, got: $out"; exit 1
fi
echo "PASS: Bash tool → transparent (regression)"

# Regression: 非 git ディレクトリ → 透過
non_git="$(mktemp -d "$TMPROOT/non-git.XXXXXX")"
out=$(run_edit "$non_git" "/etc/hosts")
if [ -n "$out" ]; then
  echo "FAIL: non-git cwd should be transparent, got: $out"; exit 1
fi
echo "PASS: non-git cwd → transparent (regression)"

# Regression: 存在しない cwd → 透過
out=$(run_edit "$TMPROOT/does-not-exist" "$MAIN_ROOT/core.md")
if [ -n "$out" ]; then
  echo "FAIL: non-existent cwd should be transparent, got: $out"; exit 1
fi
echo "PASS: non-existent cwd → transparent (regression)"

echo "ALL OK"
