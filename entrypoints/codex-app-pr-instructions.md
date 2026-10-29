# Codex App: PR Creation Instructions

正本は `~/.ai-instructions/topics/ops/pr-issue.md` と `~/.ai-instructions/topics/git/workflow.md`。

- `git branch --show-current` と対象checkout・remote・差分を確認し、許可範囲とプロジェクト方針に合う対象を使う。
- 初回renameは `branching.md` の全条件を確認できる場合だけ。PRや他者が参照するbranchを先取りして変更しない。
- PR/Issueの作成・投稿、push、merge、ref削除はそれぞれ該当操作の許可で行う。commit許可から外部操作を推定せず、必要な追加操作だけ許可を求める。
- 目的・変更の影響・検証結果と未検証を判断できる説明にする。破壊的変更なら必要な移行・復旧、依存作業なら順序を示す。
- PR本文の固定行数・本文欄・AI表示・merge方式・終了時のbranch掃除は一律要求しない。共有・長期・未完依存のrefを保護し、不明なら削除しない。
- shellへ渡す本文は安全なfile/stdinを使う。`gh`の本文は `--body-file` で渡す。成功を確認して、追跡可能な結果リンクを示す。
