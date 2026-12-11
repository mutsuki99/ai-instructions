# Codex App: PR Creation Instructions

共通規約の正本は `~/.ai-instructions/topics/ops/pr-issue.md` と `~/.ai-instructions/topics/git/workflow.md`。

## 用意済みの worktree で着手するとき

- 編集前に `git branch --show-current`、Git ルート、`HEAD`、既存差分を読み取りで確認し、許可範囲とプロジェクト方針に合う worktree を使う。detached HEAD のまま調査・編集・検証を進められる。ブランチ名が空という理由だけでブランチや checkout を追加しない。 [verify-first]
- PR 作成も当初から含む場合は、編集前に送信先を確認し、PR の基点と `HEAD` を照合する。必要なら作業の起点を整える。 [verify-first]

## 編集途中で PR 作成を依頼されたとき

- `HEAD`、PR の送信先と基点、ステージ済み・未ステージ・未追跡の変更を確認する。起点変更の要否は PR 差分と競合で判断する。`HEAD` が適していれば、差分を保持して同じ worktree で PR 用ブランチを用意する。 [verify-first]
- 起点を変える場合は差分を復元できる状態を確保し、移行手順を決める。準備中の `git restore` や強制切り替えで差分を消さない。移行後の差分を照合してから公開する。 [invariant]

## Git 管理領域への書き込みを拒否されたとき

- 許可済みの必要な操作に限り、同じ worktree で所定の承認経路を使う。上書き検査で止まったら差分を保持して移行手順を見直す。権限制約の回避目的で `./tmp/` などに clone を作成したり別 checkout に切り替えたりしない。続行できなければ差分を保持し、停止箇所と未完了の工程を報告する。 [invariant]

## PR の作成・公開・マージ

- 公開前に対象 checkout・ブランチ・remote・差分を照合する。
- 初回renameは `branching.md` の全条件を満たす場合だけ。PRや他者が参照中のbranchは保持する。
- PR/Issueの作成・投稿、push、merge、ref削除は操作ごとの許可で行う。commit許可を外部操作に広げず、必要な追加許可だけ求める。
- 目的・影響・検証結果・未検証を示す。破壊的変更では必要な移行・復旧、依存作業では順序も示す。
- PR本文・Issueの構成とAI起草の表示はPR規約に従う。
- リリースタグの採番を扱う場合は `topics/git/workflow.md` の「リリースタグの採番」を参照する。
- 本文は安全なfile/stdinで渡す。`gh` では `--body-file` を使う。成功確認後に結果リンクを示す。
- 有効な方式のうち、ユーザーやプロジェクトから別指定がなければ通常マージ（merge commit）を優先する。 [default]
- GitHub PRではマージ前に stacked PR などの依存を確認し、依存のあるrefや共有・長期運用・保護対象・状態不明のrefは保持する。許可があり保持理由のないマージ元のリモートブランチは、マージ成功後に同じ作業内で削除し、結果を確認する。手順は正本に従う。
