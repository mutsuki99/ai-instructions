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

# 親パスの名前に依存せず、linked worktree 固有の管理ディレクトリを判別する。
git_dir="$(git -C "$cwd" rev-parse --absolute-git-dir 2>/dev/null)" || exit 0
common_dir="$(git -C "$cwd" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || exit 0
[ -n "$git_dir" ] && [ -n "$common_dir" ] || exit 0
[ "$git_dir" != "$common_dir" ] || exit 0

# worktree ルート
wt_root="$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null || true)"
[ -n "$wt_root" ] || exit 0

# 相対パスは cwd 起点で絶対化
case "$target" in
  /*) candidate="$target" ;;
  *)  candidate="$cwd/$target" ;;
esac

# 比較前に `.` / `..` と既存 symlink を解決する。
# 未作成の末尾要素は、最長の既存 ancestor を物理パスへ解決してから再結合する。
canonicalize_target() {
  local input="$1" current suffix part resolved parent base combined
  current="$input"
  suffix=""
  while [ ! -e "$current" ] && [ ! -L "$current" ]; do
    [ "$current" != "/" ] || return 1
    part="${current##*/}"
    suffix="/$part$suffix"
    current="${current%/*}"
    [ -n "$current" ] || current="/"
  done

  if [ -L "$current" ]; then
    command -v realpath >/dev/null 2>&1 || return 1
    resolved="$(realpath "$current" 2>/dev/null)" || return 1
  elif [ -d "$current" ]; then
    resolved="$(cd -P "$current" 2>/dev/null && pwd -P)" || return 1
  elif [ -f "$current" ] && [ -z "$suffix" ]; then
    parent="${current%/*}"
    base="${current##*/}"
    [ -n "$parent" ] || parent="/"
    parent="$(cd -P "$parent" 2>/dev/null && pwd -P)" || return 1
    resolved="$parent/$base"
  else
    return 1
  fi

  # 既存 ancestor の symlink を物理解決した後、未作成 suffix の `.` / `..` を畳む。
  combined="$resolved$suffix"
  printf '%s\n' "$combined" | awk -F/ '
    {
      depth = 0
      for (i = 1; i <= NF; i++) {
        if ($i == "" || $i == ".") continue
        if ($i == "..") {
          if (depth > 0) depth--
          continue
        }
        parts[++depth] = $i
      }
      out = "/"
      for (i = 1; i <= depth; i++) out = out (i > 1 ? "/" : "") parts[i]
      print out
    }
  '
}

abs="$(canonicalize_target "$candidate" 2>/dev/null || true)"
[ -n "$abs" ] || abs="<unresolved:$candidate>"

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
