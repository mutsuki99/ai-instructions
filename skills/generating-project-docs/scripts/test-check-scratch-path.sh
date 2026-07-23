#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
CHECKER="$HERE/check-scratch-path.sh"

[ -x "$CHECKER" ] || {
  echo "FAIL: checker is not executable: $CHECKER"
  exit 1
}

TMPROOT="$(mktemp -d "${TMPDIR:-/tmp}/scratch-path-test.XXXXXX")"
trap 'rm -rf "$TMPROOT"' EXIT

REPO="$TMPROOT/repo"
OUTSIDE="$TMPROOT/outside"
mkdir -p "$REPO" "$OUTSIDE"
git -C "$REPO" init -q
git -C "$REPO" config user.email "test@example.com"
git -C "$REPO" config user.name "test"

printf '# test\n' > "$REPO/README.md"
git -C "$REPO" add README.md
git -C "$REPO" commit -q -m init

printf 'tmp/\n.scratch/\ntracked-report.md\n' > "$REPO/.gitignore"

expect_pass() {
  local label="$1" path="$2" output
  output="$("$CHECKER" "$REPO" "$path")"
  case "$output" in
    "OK: "*) echo "PASS: $label" ;;
    *) echo "FAIL: $label returned unexpected output: $output"; exit 1 ;;
  esac
}

expect_fail() {
  local label="$1" path="$2"
  if "$CHECKER" "$REPO" "$path" >/dev/null 2>&1; then
    echo "FAIL: $label should fail"
    exit 1
  fi
  echo "PASS: $label"
}

expect_pass "ignored tmp path" "tmp/generating-project-docs/template-convention-conflicts.md"
expect_pass "ignored dot-scratch path" ".scratch/template-convention-conflicts.md"
expect_pass "ignored absolute path" "$REPO/tmp/template-convention-conflicts.md"

mkdir -p "$REPO/tmp/generating-project-docs"
printf '# conflicts\n' > "$REPO/tmp/generating-project-docs/template-convention-conflicts.md"
expect_pass "written ignored report" "tmp/generating-project-docs/template-convention-conflicts.md"
if [ -n "$(git -C "$REPO" status --short --untracked-files=all -- tmp/generating-project-docs/template-convention-conflicts.md)" ]; then
  echo "FAIL: written ignored report should not appear in git status"
  exit 1
fi
echo "PASS: written ignored report stays out of git status"

expect_fail "unignored path" "notes/template-convention-conflicts.md"
expect_fail "project root itself" "."
expect_fail "git metadata path" ".git/template-convention-conflicts.md"
expect_fail "path traversal outside project" "../outside/template-convention-conflicts.md"
expect_fail "absolute path outside project" "$OUTSIDE/template-convention-conflicts.md"

printf 'tracked\n' > "$REPO/tracked-report.md"
git -C "$REPO" add -f tracked-report.md
git -C "$REPO" commit -q -m tracked
expect_fail "tracked path even when ignored" "tracked-report.md"

mkdir -p "$REPO/tmp"
ln -s "$OUTSIDE" "$REPO/tmp/escape"
expect_fail "symlink escape" "tmp/escape/template-convention-conflicts.md"

if "$CHECKER" "$TMPROOT" "tmp/report.md" >/dev/null 2>&1; then
  echo "FAIL: non-git root should fail"
  exit 1
fi
echo "PASS: non-git root"

echo "ALL OK"
