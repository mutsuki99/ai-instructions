# Codex App: Git Commit Instructions

共通規約の正本は `~/.ai-instructions/topics/git/` と `~/.ai-instructions/topics/dev/doc-lifecycle.md`。

## 用意済みの worktree で着手するとき

- 編集前に `git branch --show-current`、Git ルート、`HEAD`、既存差分を読み取りで確認し、許可範囲とプロジェクト方針に合う worktree を使う。detached HEAD のまま調査・編集・検証を進められる。ブランチ名が空という理由だけでブランチや checkout を追加しない。 [verify-first]
- PR 作成も当初から含む場合は、編集前に送信先を確認し、PR の基点と `HEAD` を照合する。必要なら作業の起点を整える。 [verify-first]

## 編集途中で PR 作成を依頼されたとき

- `HEAD`、PR の送信先と基点、ステージ済み・未ステージ・未追跡の変更を確認する。起点変更の要否は PR 差分と競合で判断する。`HEAD` が適していれば、差分を保持して同じ worktree で PR 用ブランチを用意する。 [verify-first]
- 起点を変える場合は差分を復元できる状態を確保し、移行手順を決める。準備中の `git restore` や強制切り替えで差分を消さない。移行後の差分を照合してから公開する。 [invariant]

## Git 管理領域への書き込みを拒否されたとき

- 許可済みの必要な操作に限り、同じ worktree で所定の承認経路を使う。上書き検査で止まったら差分を保持して移行手順を見直す。権限制約の回避目的で `./tmp/` などに clone を作成したり別 checkout に切り替えたりしない。続行できなければ差分を保持し、停止箇所と未完了の工程を報告する。 [invariant]

## コミット

- 初回renameの既定許可は自己作成・未共有など `branching.md` の全条件を確認できる場合だけ。不明・共有・明示禁止なら保留する。
- `git add` / commitは既存許可の範囲で行い、対象差分を確認する。追加操作だけ許可を求め、commit許可をremoteへのpush・投稿・履歴変更へ広げない。
- 記録は `doc-lifecycle.md` に従い、明示保存と必要な記録を保持する。タスク外差分を無断でstage・unstage・復元・削除しない。
- 説明は目的・変更・影響と検証結果、未検証を必要な範囲で示す。書式・footer・AI表示と条件付きの記載は `topics/git/commit-messages.md` の既定に従い、ユーザー指定・採用projectの規約を優先する。PR の統合経路は `topics/git/workflow.md`、本文・マージ方式・マージ元ブランチの扱いは `topics/ops/pr-issue.md` を参照する。
- リリースタグの採番を扱う場合は `topics/git/workflow.md` の「リリースタグの採番」を参照する。
- shell展開を防ぐため、複数行の本文は安全なfile/stdinから渡す。コマンドへの許可は本文の安全確認を代替しない。
