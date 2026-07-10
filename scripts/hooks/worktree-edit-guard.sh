#!/usr/bin/env bash
set -euo pipefail

# Worktree Edit Guard (PreToolUse)
# 運用ドキュメント: local/worktree-edit-guard.md
# 目的: git の linked worktree 内セッションで、Edit/Write/NotebookEdit の対象が
#       worktree ルート外（例: 同一リポジトリのメインチェックアウト）を指す誤操作を
#       permissionDecision: deny で機械的に遮断する。
# 設計原則:
#   - hook の失敗が AI の作業を止めない（全例外を握りつぶし exit 0 = 透過）
#   - linked worktree 内でのみ作動（通常チェックアウトには干渉しない）
#   - スクラッチパッド等の一時領域は許可
#   - bypass: 環境変数 AI_WORKTREE_EDIT_ACK が非空なら透過（意図的な repo 外編集）

input="$(cat || true)"
[ -n "$input" ] || exit 0

# bypass（意図的な repo 外編集の逃げ道）
[ -n "${AI_WORKTREE_EDIT_ACK:-}" ] && exit 0

command -v jq >/dev/null 2>&1 || exit 0
command -v git >/dev/null 2>&1 || exit 0

tool_name="$(printf '%s' "$input" | jq -r '.tool_name // empty' 2>/dev/null || true)"

# 対象は編集系ツールのみ
case "$tool_name" in
  Edit|Write|NotebookEdit) ;;
  *) exit 0 ;;
esac

# 対象ファイルパス（NotebookEdit は notebook_path）
target="$(printf '%s' "$input" | jq -r '.tool_input.file_path // .tool_input.notebook_path // empty' 2>/dev/null || true)"
[ -n "$target" ] || exit 0

cwd="$(printf '%s' "$input" | jq -r '.cwd // empty' 2>/dev/null || true)"
[ -n "$cwd" ] || exit 0
[ -d "$cwd" ] || exit 0

# linked worktree でなければ透過
# （linked worktree では absolute-git-dir が .../.git/worktrees/<name> を指す）
git_dir="$(git -C "$cwd" rev-parse --absolute-git-dir 2>/dev/null || true)"
case "$git_dir" in
  */worktrees/*) ;;
  *) exit 0 ;;
esac

# worktree ルート
wt_root="$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null || true)"
[ -n "$wt_root" ] || exit 0

# 相対パスは cwd 起点で絶対化
case "$target" in
  /*) abs="$target" ;;
  *)  abs="$cwd/$target" ;;
esac

# スクラッチパッド/一時領域は許可（Claude Code のスクラッチパッドは /private/tmp/claude-* 配下）
case "$abs" in
  /tmp/*|/private/tmp/*) exit 0 ;;
esac
# HOME 配下の tmp（~/tmp/）も許可（HOME 未設定時はスキップ）
if [ -n "${HOME:-}" ]; then
  case "$abs" in
    "$HOME"/tmp/*) exit 0 ;;
  esac
fi

# worktree ルート配下なら許可
case "$abs" in
  "$wt_root"/*|"$wt_root") exit 0 ;;
esac

# ここに来たら worktree ルート外 → deny
reason="検知: 現在のセッションは git worktree 内です。
  worktree ルート: $wt_root
  編集対象:        $abs

編集対象が worktree ルート外を指しています。これは別チェックアウト（例: 同一リポジトリのメインチェックアウト）を誤って書き換える典型パターンです。injected context / memory が示す絶対パスをそのまま編集対象に流用していないか確認してください。
- 正しい対応: 対象を worktree コピー（$wt_root/ 配下）に修正して再実行する。
- 意図的な repo 外編集が必要な場合のみ: 環境変数 AI_WORKTREE_EDIT_ACK=1 を設定して claude を再起動する（または hook を一時無効化する）。"

jq -n --arg reason "$reason" '{
  hookSpecificOutput: {
    hookEventName: "PreToolUse",
    permissionDecision: "deny",
    permissionDecisionReason: $reason
  }
}' 2>/dev/null || exit 0
