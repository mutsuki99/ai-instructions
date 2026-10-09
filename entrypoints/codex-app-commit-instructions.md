# Codex App: Git Commit Instructions

Codex App の Commit 指示欄向け短縮ルール。正本は `~/.ai-instructions/topics/git/` と
`~/.ai-instructions/topics/dev/doc-lifecycle.md`。

## 安全規約
> 本節は `[invariant]` 扱い。
- 編集前に `git branch --show-current` と対象checkoutを確認し、許可範囲とプロジェクト方針に合う作業先を使う。
- 作成時にタスクを説明する名前を付ける。`git branch -m` の既定許可は自己作成・未共有・初回など `branching.md` の全条件を確認できる場合のみ。不明・共有・明示禁止・衝突・ツール管理上不可なら保留する。
- `git add` / `git commit` 等は既存の承認範囲で行い、対象と差分を確認する。追加許可が必要な操作だけ対象・影響を示して求め、形式だけの再承認を求めない。`git push` は明示指示時のみ。
- `git add` 前に `git status -sb` または `git diff --name-only` で対象を確認する。
- コミット前にテストを実行し、結果を本文へ残す。
- 記録は `doc-lifecycle.md` に従って選別する。中間作成を許容し、明示保存・再開に必要な記録を分類だけで一律除外しない。タスク外差分を無断でstage・unstage・復元しない。
- バッククォートを含む本文は `git commit -F - <<'EOF'` のように展開を止めて渡す。

## 環境確認後に適用
> 本節は `[verify-first]` 扱い。
- 作業branchの起点とremoteは実在・目的・プロジェクト方針を確認し、必要な同期は許可された方式で行う。
- push前に宛先・差分・上流状態を確認し、統合が必要なら許可された方式で行い必要な検証をする。

## 既定のメッセージ規約
> 本節は `[default]` 扱い。
- `type(scope): 件名` の Conventional Commits 形式とし、本文に目的・変更・影響を書く。
- 本文末尾に `Breaking: yes/no`、`Tests: pass/fail/skip`、適切な `Co-authored-by:` を置く。
- `Breaking: yes` なら `BREAKING CHANGE:`、影響、移行手順を本文へ記載する。
- ローカル直接マージでは、プロジェクト規約等がなければ `--no-ff` を第一選択とする。
