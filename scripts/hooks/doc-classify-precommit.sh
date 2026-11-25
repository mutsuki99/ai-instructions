#!/usr/bin/env bash
set -euo pipefail

# Doc Classification Pre-Commit Guard
# 運用ドキュメント: local/doc-classification-hook.md
# 設計原則:
#   - hook の失敗が AI の作業を止めない（全例外を握りつぶし exit 0）
#   - 条件付きブロック型: .md/.rst を含む git add/commit を permissionDecision: deny で一度止める
#   - ack marker: コマンドの先頭行が `DOC_CLASS_ACK=<value> git add|commit` の exact prefix に一致する場合のみ透過（deny ループ回避、heredoc 本文/commit message 等の誤透過防止）

input="$(cat || true)"
[ -n "$input" ] || exit 0

tool_name="$(printf '%s' "$input" | jq -r '.tool_name // empty' 2>/dev/null || true)"

# Bash 以外なら透過
[ "$tool_name" = "Bash" ] || exit 0

# ack スキップ: コマンドの先頭行が exact prefix `DOC_CLASS_ACK=... git add|commit` なら透過
# 誤透過防止のため、command 全体ではなく先頭行のみを対象とする
# Bash parameter expansion で先頭行を取得（SIGPIPE 回避のため pipe を使わない）
command_for_ack="$(printf '%s' "$input" | jq -r '.tool_input.command // empty' 2>/dev/null || true)"
first_line="${command_for_ack%%$'\n'*}"
if printf '%s' "$first_line" | grep -Eq '^[[:space:]]*DOC_CLASS_ACK=[^[:space:]]+[[:space:]]+git[[:space:]]+(add|commit)([[:space:]]|$)'; then
  exit 0
fi

command="$(printf '%s' "$input" | jq -r '.tool_input.command // empty' 2>/dev/null || true)"

# git add / git commit を含まなければ透過
case "$command" in
  *"git add"*|*"git commit"*) ;;
  *) exit 0 ;;
esac

hook_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)" || hook_dir=""
cwd="$(printf '%s' "$input" | jq -r '.cwd // empty' 2>/dev/null || true)"
if [ -n "$cwd" ]; then
  [ -d "$cwd" ] || exit 0
  cd "$cwd" 2>/dev/null || exit 0
fi

# 検査範囲（コマンド種別で切り替え）
files=""
case "$command" in
  *"git commit"*)
    files+="$(git diff --cached --name-only 2>/dev/null || true)"$'\n'
    files+="$(git diff --name-only 2>/dev/null || true)"$'\n'
    ;;
esac
case "$command" in
  *"git add"*)
    files+="$(git status --porcelain --untracked-files=all 2>/dev/null || true)"$'\n'
    ;;
esac

# .md / .rst を含まなければ透過
if ! printf '%s\n' "$files" | grep -Eq '\.(md|rst)([[:space:]]|$)'; then
  exit 0
fi

# .md / .rst を含む。permissionDecision: deny で reason を返す
lifecycle_reference='`~/.ai-instructions/topics/dev/doc-lifecycle.md`'
if [ -n "$hook_dir" ]; then
  hook_common_dir="$(git -C "$hook_dir" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)"
  current_common_dir="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)"
  if [ -n "$hook_common_dir" ] && [ "$hook_common_dir" = "$current_common_dir" ]; then
    worktree_root="$(git rev-parse --show-toplevel 2>/dev/null || true)"
    if [ -n "$worktree_root" ] && [ -f "$worktree_root/topics/dev/doc-lifecycle.md" ]; then
      lifecycle_reference='現在の worktree の `topics/dev/doc-lifecycle.md`'
    fi
  fi
fi

reason='検知: このコマンドは .md / .rst ファイルを対象に含みます。'"$lifecycle_reference"' に従い、許可範囲・今回の対象・公開先への秘密混入を確認してください。
明示保存・commitが許可された記録や必要な再開記録を、一時記録という分類だけで除外しないでください。タスク外差分を無断でunstage・復元・削除しないでください。
確認済みなら `DOC_CLASS_ACK=1` をコマンド先頭に前置して再実行できます。このmarkerは選別確認の記録であり、追加の人間承認を要求しません。'

jq -n --arg reason "$reason" '{
  hookSpecificOutput: {
    hookEventName: "PreToolUse",
    permissionDecision: "deny",
    permissionDecisionReason: $reason
  }
}' 2>/dev/null || exit 0
