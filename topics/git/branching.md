# Git ブランチ運用

> `topics/git/workflow.md` の詳細。節ごとのカテゴリに従う。

## Git リモート（upstream / origin）
> `[verify-first]`。
`git remote -v` で実在を確認。upstream=originと決めない。upstreamがあれば上流、なければoriginを上流とする。pushは原則origin、upstreamへのpushは明示指示時のみ。

## 作業ブランチの起点
> `[verify-first]`。
main/master/ユーザー指定releaseから分岐する。未指定はmain（既存master運用ならmaster）。過去/無関係な作業ブランチを起点にしない。

## 分岐前のリモート最新化
> `[invariant]`。
起点の更新を取り込んでから分岐する。上流確認後の推奨順:
1. `git remote -v`
2. `git fetch <upstream-remote> --prune`
3. `git switch <base-branch>`
4. `git pull --ff-only <upstream-remote> <base-branch>`
5. `git switch -c <work-branch>`

## タスクbranchの名前と初回rename

作成時にタスクを説明する適切な名前を付ける。自動生成名でも、すでにタスクを説明できるなら変更しない。

自分がこのタスクのために作成した、未共有のローカルbranchについて、初回のrenameは次の全条件を確認できる場合に限り既定許可とする。通常の調査・read-only依頼だけを理由に再承認を求めない。

- ユーザーがbranch名を維持するよう明示していない。
- branchの作成者と作成経緯が分かり、自分が作成したものだと確認できる。
- remoteへpushされておらず、他者や別worktreeと共有されていない。
- detached HEADではなく、以前にrenameしていない。
- rename先の名前が衝突せず、作業対象と既存命名に合っている。
- 実行環境やツール管理上、そのrefをrenameできると確認できる。

どれか一つでも不明、または他者作成・共有済み・別worktreeで使用中・名前衝突・detached HEAD・ツール管理上変更不可ならrenameを保留する。推測でrenameせず、判断に必要な情報を確認する。既に意味のある名前を変更しない。

実施前に `git branch --show-current` で対象を確認し、衝突しない名前を `git branch -m <new-name>` で設定する。許可する操作は現在のローカルbranch名の初回変更だけである。remote名の変更、push、remote ref削除、履歴変更、繰返しrenameは含まない。それらは個別の許可範囲に従う。worktreeディレクトリ名は変更しない。

## worktree 内のファイル操作パス
> `[invariant]`。
作成/編集は現在worktreeルート配下に限定。injected context/memory/ツールの絶対パスは別checkoutを指し得るため流用せず、相対パスまたは現在ルート下の絶対パスを使う。直後の `git status` で当該ブランチの差分を確認し、空なら誤操作を疑ってパスを再確認する。

## push 前の上流更新確認
> `[invariant]`。
push直前にremote main/master（起点releaseならそれも）を確認。更新があればpush前に必ずrebase、競合解消と再テスト。承認は `topics/git/write-operations.md` に従う。
1. `git fetch <upstream-remote> --prune`
2. `git rebase <upstream-remote>/<base-branch>`
3. 競合解消後に再テスト。
4. 必要時 `git push --force-with-lease origin <work-branch>`。

## 作業完了後のブランチ整理
> `[invariant]`（強制削除は明示指示時のみ）。
`git branch --merged main`（master運用はmaster）で確認し、不要なマージ済みを `git branch -d <branch>` で削除。未マージは削除せず、`git branch -D` はユーザー明示指示時のみ。

`backup/*` も確認する（未マージrefなのでmerged一覧では検出不能）。削除が必要でも、ユーザーの明示許可なしに `git branch -D <ref>` を実行しない。
