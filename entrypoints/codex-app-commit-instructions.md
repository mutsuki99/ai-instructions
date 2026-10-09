# Codex App: Git Commit Instructions

Codex App の Commit 指示欄向け短縮ルール。正本は `~/.ai-instructions/topics/git/` と
`~/.ai-instructions/topics/dev/doc-lifecycle.md`。

## 安全規約
> 本節は `[invariant]` 扱い。
- 編集前に `git branch --show-current` を確認し、`main` / `master` または今回タスクと不一致なら作業ブランチへ切り替える。
- 作成時にタスクを説明する名前を付ける。`git branch -m` の既定許可は自己作成・未共有・初回など `branching.md` の全条件を確認できる場合のみ。不明・共有・明示禁止・衝突・ツール管理上不可なら保留する。
- `git add` / `git commit` 等は既存の承認範囲で行い、対象と差分を確認する。追加許可が必要な操作だけ対象・影響を示して求め、形式だけの再承認を求めない。`git push` は明示指示時のみ。
- `git add` 前に `git status -sb` または `git diff --name-only` で対象を確認する。
- コミット前にテストを実行し、結果を本文へ残す。
- `.md` / `.rst` を含む操作前は `doc-lifecycle.md` §4 の 3 層分類と対象選別を確認する。明示保存・commitが許可された記録は一時記録でも一律に除外しない。不要な自身のstageだけ必要に応じて `git restore --staged` で除外する。
- バッククォートを含む本文は `git commit -F - <<'EOF'` のように展開を止めて渡す。

## 環境確認後に適用
> 本節は `[verify-first]` 扱い。
- 作業ブランチは確認済みの基準ブランチから作る。必要な場合は `git fetch <remote> --prune` と `git pull --ff-only <remote> <base>` で同期する。
- push 前に上流更新を確認し、更新があれば rebase・再テストする。

## 既定のメッセージ規約
> 本節は `[default]` 扱い。
- `type(scope): 件名` の Conventional Commits 形式とし、本文に目的・変更・影響を書く。
- 本文末尾に `Breaking: yes/no`、`Tests: pass/fail/skip`、適切な `Co-authored-by:` を置く。
- `Breaking: yes` なら `BREAKING CHANGE:`、影響、移行手順を本文へ記載する。
- ローカル直接マージでは、プロジェクト規約等がなければ `--no-ff` を第一選択とする。
