# Codex App: PR Creation Instructions

正本は `~/.ai-instructions/topics/ops/pr-issue.md` と `~/.ai-instructions/topics/git/workflow.md`。

- `git branch --show-current` と対象checkout・remote・差分を確認し、許可範囲とプロジェクト方針に合う対象を使う。
- 初回renameは `branching.md` の全条件を確認できる場合だけ。PRや他者が参照するbranchを先取りして変更しない。
- PR/Issueの作成・投稿、push、merge、ref削除はそれぞれ該当操作の許可で行う。commit許可から外部操作を推定せず、必要な追加操作だけ許可を求める。
- 目的・変更の影響・検証結果と未検証を判断できる説明にする。破壊的変更なら必要な移行・復旧、依存作業なら順序を示す。
- PR本文の固定行数・本文欄・AI表示・merge方式は一律要求しない。
- リリースタグの採番を扱う場合は `topics/git/workflow.md` の「リリースタグの採番」を参照する。
- GitHub PRでは、許可があり保持理由がなければ、マージ成功後に同じ作業内でマージ元のリモートブランチを削除し、結果を確認する。マージ前に stacked PR などの後続作業を確認し、依存が残る場合、共有・長期運用・保護対象の場合、または状態が不明な場合は保持する。削除手順は正本に従う。
- shellへ渡す本文は安全なfile/stdinを使う。`gh`の本文は `--body-file` で渡す。成功を確認して、追跡可能な結果リンクを示す。
