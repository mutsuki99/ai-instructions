# Codex App: Git Commit Instructions

正本は `~/.ai-instructions/topics/git/` と `~/.ai-instructions/topics/dev/doc-lifecycle.md`。

- 編集前に `git branch --show-current` と対象checkoutを確認し、許可範囲とプロジェクト方針に合う作業先を使う。
- 初回renameの既定許可は自己作成・未共有など `branching.md` の全条件を確認できる場合だけ。不明・共有・明示禁止なら保留する。
- `git add` / commitは既存許可の範囲で行い、対象差分を確認する。追加操作だけ許可を求め、commit許可をremoteへのpush・投稿・履歴変更へ広げない。
- 記録は `doc-lifecycle.md` に従い、明示保存と必要な記録を保持する。タスク外差分を無断でstage・unstage・復元・削除しない。
- 説明は目的・変更・影響と検証結果、未検証を必要な範囲で示す。書式・footer・AI表示と条件付きの記載は `topics/git/commit-messages.md` の既定に従い、ユーザー指定・採用projectの規約を優先する。PRのmerge方式とマージ元のリモートブランチ削除は `topics/ops/pr-issue.md` に従う。
- リリースタグの採番を扱う場合は `topics/git/workflow.md` の「リリースタグの採番」を参照する。
- shell展開を防ぐため、複数行の本文は安全なfile/stdinから渡す。コマンドへの許可は本文の安全確認を代替しない。
