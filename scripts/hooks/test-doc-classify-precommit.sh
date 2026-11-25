#!/usr/bin/env bash
set -euo pipefail

# 前提: jq が必須
if ! command -v jq >/dev/null 2>&1; then
  echo "FAIL: jq is required for testing this hook"
  exit 1
fi

HERE="$(cd "$(dirname "$0")" && pwd)"

# Sandbox helpers (macOS BSD mktemp 互換)
TMPROOT="$(mktemp -d "${TMPDIR:-/tmp}/doc-classify-test.XXXXXX")"
trap 'rm -rf "$TMPROOT"' EXIT

setup_sandbox() {
  local sandbox
  sandbox="$(mktemp -d "$TMPROOT/sandbox.XXXXXX")"
  ( cd "$sandbox" \
    && git init -q \
    && git config user.email "test@example.com" \
    && git config user.name "test" )
  echo "$sandbox"
}

# 入力 JSON にコマンドと cwd を埋め込んで hook を呼ぶ
run_hook_with_cwd() {
  local cwd="$1"
  local command="$2"
  local input
  input="$(jq -n --arg cmd "$command" --arg cwd "$cwd" \
    '{tool_name:"Bash", tool_input:{command:$cmd}, cwd:$cwd}')"
  printf '%s' "$input" | "$HOOK"
}

HOOK="$HERE/doc-classify-precommit.sh"

if [ ! -x "$HOOK" ]; then
  echo "FAIL: hook script not executable: $HOOK"
  exit 1
fi

# Regression: tool_name=Edit (Bash 以外) は透過
input='{"tool_name":"Edit","tool_input":{}}'
output=$(printf '%s' "$input" | "$HOOK")
if [ -n "$output" ]; then
  echo "FAIL: tool_name=Edit should produce no output, got: $output"
  exit 1
fi
echo "PASS: tool_name=Edit transparent (regression)"

# Regression: ls コマンドは透過
input='{"tool_name":"Bash","tool_input":{"command":"ls"}}'
output=$(printf '%s' "$input" | "$HOOK")
if [ -n "$output" ]; then
  echo "FAIL: ls should produce no output, got: $output"
  exit 1
fi
echo "PASS: ls transparent (regression)"

# Regression: git status は透過 (read-only git)
input='{"tool_name":"Bash","tool_input":{"command":"git status"}}'
output=$(printf '%s' "$input" | "$HOOK")
if [ -n "$output" ]; then
  echo "FAIL: git status should produce no output, got: $output"
  exit 1
fi
echo "PASS: git status transparent (regression)"

# Regression: git commit で staged に .json のみ → 透過
sandbox="$(setup_sandbox)"
echo '{}' > "$sandbox/foo.json"
( cd "$sandbox" && git add foo.json )
output=$(run_hook_with_cwd "$sandbox" "git commit -m test")
if [ -n "$output" ]; then
  echo "FAIL: staged .json only should produce no output, got: $output"
  exit 1
fi
echo "PASS: staged .json only transparent (regression)"

# Case: git commit で staged に .md → deny + reason
sandbox="$(setup_sandbox)"
echo '# test' > "$sandbox/foo.md"
mkdir -p "$sandbox/topics/dev"
echo '# unrelated rule' > "$sandbox/topics/dev/doc-lifecycle.md"
( cd "$sandbox" && git add foo.md )
output=$(run_hook_with_cwd "$sandbox" "git commit -m test")
if [ -z "$output" ]; then
  echo "FAIL: staged .md should produce deny, got empty"
  exit 1
fi
decision=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecision // empty')
if [ "$decision" != "deny" ]; then
  echo "FAIL: permissionDecision should be deny, got: $decision"
  exit 1
fi
reason=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecisionReason // empty')
if ! printf '%s' "$reason" | grep -Fq '`~/.ai-instructions/topics/dev/doc-lifecycle.md`'; then
  echo "FAIL: foreign repository should reference the global rule, got: $reason"
  exit 1
fi
if ! printf '%s' "$reason" | grep -q "DOC_CLASS_ACK"; then
  echo "FAIL: reason should mention DOC_CLASS_ACK, got: $reason"
  exit 1
fi
event=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.hookEventName // empty')
if [ "$event" != "PreToolUse" ]; then
  echo "FAIL: hookEventName should be PreToolUse, got: $event"
  exit 1
fi
echo "PASS: staged .md → deny + reason"

# hook の提供元と同じリポジトリの linked worktree では、その worktree の正本を案内
hook_repo="$(setup_sandbox)"
mkdir -p "$hook_repo/scripts/hooks" "$hook_repo/topics/dev"
cp "$HOOK" "$hook_repo/scripts/hooks/doc-classify-precommit.sh"
echo '# checkout rule' > "$hook_repo/topics/dev/doc-lifecycle.md"
git -C "$hook_repo" add scripts/hooks topics/dev
git -C "$hook_repo" commit -qm initial
hook_worktree="$TMPROOT/hook worktree"
git -C "$hook_repo" worktree add --detach -q "$hook_worktree"
mkdir "$hook_worktree/nested"
echo '# test' > "$hook_worktree/nested/review.md"
git -C "$hook_worktree" add nested/review.md
output=$(HOOK="$hook_repo/scripts/hooks/doc-classify-precommit.sh" run_hook_with_cwd "$hook_worktree/nested" "git commit -m test")
reason=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecisionReason // empty')
if ! printf '%s' "$reason" | grep -Fq '現在の worktree の `topics/dev/doc-lifecycle.md`'; then
  echo "FAIL: linked worktree should reference its own rule, got: $reason"
  exit 1
fi
echo "PASS: linked worktree references its own rule"

# Case: 先頭行が DOC_CLASS_ACK=1 git commit ... → 透過
sandbox="$(setup_sandbox)"
echo '# test' > "$sandbox/foo.md"
( cd "$sandbox" && git add foo.md )
output=$(run_hook_with_cwd "$sandbox" "DOC_CLASS_ACK=1 git commit -m test")
if [ -n "$output" ]; then
  echo "FAIL: ack prefix should bypass hook, got: $output"
  exit 1
fi
echo "PASS: ack prefix → transparent"

# Case: 先頭にスペースを含む ack prefix も透過
output=$(run_hook_with_cwd "$sandbox" "  DOC_CLASS_ACK=anyvalue git add .")
if [ -n "$output" ]; then
  echo "FAIL: ack prefix with leading spaces should bypass, got: $output"
  exit 1
fi
echo "PASS: ack prefix with leading spaces → transparent"

# Negative: commit message に DOC_CLASS_ACK が含まれるだけでは透過しない
output=$(run_hook_with_cwd "$sandbox" 'git commit -m "fix: ignore DOC_CLASS_ACK=1 in message"')
decision=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecision // empty')
if [ "$decision" != "deny" ]; then
  echo "FAIL: DOC_CLASS_ACK in commit message must NOT bypass, got decision: $decision"
  exit 1
fi
echo "PASS: DOC_CLASS_ACK in commit message → still deny"

# Negative: heredoc 本文内の DOC_CLASS_ACK では透過しない（先頭行が git commit -F - で始まる場合）
multiline_cmd=$'git commit -F - <<\'END\'\nfix: DOC_CLASS_ACK=1 in body\nEND'
output=$(run_hook_with_cwd "$sandbox" "$multiline_cmd")
decision=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecision // empty')
if [ "$decision" != "deny" ]; then
  echo "FAIL: DOC_CLASS_ACK in heredoc body must NOT bypass, got decision: $decision"
  exit 1
fi
echo "PASS: DOC_CLASS_ACK in heredoc body → still deny"

# Regression: git commit で staged に .rst → deny
sandbox="$(setup_sandbox)"
echo 'test' > "$sandbox/foo.rst"
( cd "$sandbox" && git add foo.rst )
output=$(run_hook_with_cwd "$sandbox" "git commit -m test")
decision=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecision // empty')
if [ "$decision" != "deny" ]; then
  echo "FAIL: staged .rst should be denied, got decision: $decision"
  exit 1
fi
echo "PASS: staged .rst → deny (regression)"

# Regression: git commit -am で tracked modified .md → deny
sandbox="$(setup_sandbox)"
echo '# initial' > "$sandbox/foo.md"
( cd "$sandbox" && git add foo.md && git commit -q -m initial )
echo '# modified' > "$sandbox/foo.md"
output=$(run_hook_with_cwd "$sandbox" "git commit -am update")
decision=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecision // empty')
if [ "$decision" != "deny" ]; then
  echo "FAIL: -am modified .md should be denied, got decision: $decision"
  exit 1
fi
echo "PASS: -am modified .md → deny (regression)"

# Case: git add foo.md で untracked .md → deny
sandbox="$(setup_sandbox)"
echo '# untracked' > "$sandbox/foo.md"
output=$(run_hook_with_cwd "$sandbox" "git add foo.md")
decision=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecision // empty')
if [ "$decision" != "deny" ]; then
  echo "FAIL: git add untracked .md should be denied, got decision: $decision"
  exit 1
fi
echo "PASS: git add untracked .md → deny"

# Case: git add . で untracked .md 混在 → deny
sandbox="$(setup_sandbox)"
echo '{}' > "$sandbox/foo.json"
echo '# untracked' > "$sandbox/bar.md"
output=$(run_hook_with_cwd "$sandbox" "git add .")
decision=$(printf '%s' "$output" | jq -r '.hookSpecificOutput.permissionDecision // empty')
if [ "$decision" != "deny" ]; then
  echo "FAIL: git add . with untracked .md should be denied, got decision: $decision"
  exit 1
fi
echo "PASS: git add . with untracked .md → deny"

# Case: git add foo.json + untracked .json のみ → 透過
sandbox="$(setup_sandbox)"
echo '{}' > "$sandbox/foo.json"
output=$(run_hook_with_cwd "$sandbox" "git add foo.json")
if [ -n "$output" ]; then
  echo "FAIL: git add untracked .json only should be transparent, got: $output"
  exit 1
fi
echo "PASS: git add untracked .json only → transparent"

# Regression: 非 git ディレクトリ (cwd 指定) → 透過
non_git_dir="$(mktemp -d "$TMPROOT/non-git.XXXXXX")"
output=$(run_hook_with_cwd "$non_git_dir" "git add foo.md")
if [ -n "$output" ]; then
  echo "FAIL: non-git dir should produce no output, got: $output"
  exit 1
fi
echo "PASS: non-git dir → transparent (regression)"

# Regression: 存在しない cwd → 透過
output=$(run_hook_with_cwd "$TMPROOT/does-not-exist" "git add foo.md")
if [ -n "$output" ]; then
  echo "FAIL: non-existent cwd should produce no output, got: $output"
  exit 1
fi
echo "PASS: non-existent cwd → transparent (regression)"

echo "ALL OK"
