#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: $0 <project-root> <report-path>" >&2
}

fail() {
  echo "NG: $1" >&2
  exit 1
}

[ "$#" -eq 2 ] || {
  usage
  exit 2
}

command -v git >/dev/null 2>&1 || fail "git is required"

project_root="$1"
report_path="$2"

[ -d "$project_root" ] || fail "project root does not exist: $project_root"

git_root="$(git -C "$project_root" rev-parse --show-toplevel 2>/dev/null || true)"
[ -n "$git_root" ] || fail "project root is not inside a git worktree"
git_root="$(cd "$git_root" && pwd -P)"

case "$report_path" in
  /*) candidate="$report_path" ;;
  *) candidate="$git_root/$report_path" ;;
esac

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

absolute_report="$(canonicalize_target "$candidate" 2>/dev/null || true)"
[ -n "$absolute_report" ] || fail "could not resolve report path safely: $report_path"

case "$absolute_report" in
  "$git_root"/*) ;;
  *) fail "report path must stay inside the project root" ;;
esac

relative_report="${absolute_report#"$git_root"/}"
case "$relative_report" in
  .git|.git/*) fail "report path must not be inside .git" ;;
esac

if git -C "$git_root" ls-files --error-unmatch -- "$relative_report" >/dev/null 2>&1; then
  fail "report path is already tracked: $relative_report"
fi

if ! git -C "$git_root" check-ignore -q --no-index -- "$relative_report"; then
  fail "report path is not ignored: $relative_report"
fi

printf 'OK: %s\n' "$relative_report"
