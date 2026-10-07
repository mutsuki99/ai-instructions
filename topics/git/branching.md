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

## 自動生成ブランチ名のリネーム
> `[invariant]`。
- 編集着手/初push/PR作成前に `git branch --show-current` で現名を取得し、名前だけでタスクを説明できるか確認。regexでなく意味で判定し、prefix/hex接尾辞は許容する。
- 説明できなければタスク性質・既存命名（branch一覧/直近PR）・プロジェクト規約から名前を決め、`git branch -m <new-name>`。旧→新を事後告知して続行する。テンプレを機械適用しない。
- 既pushでPR未作成/他者参照なしなら `topics/agent/tool-exec-report.md` の明示承認後にrename、新名push、旧remote削除。
- PR作成済み/他者参照ありなら維持し理由を報告。ユーザーの現名継続指示、既に意味ある名前は変更しない。
- worktreeディレクトリ名は変更しない。名前との不一致は許容する。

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

`backup/*` も確認する（未マージrefなのでmerged一覧では検出不能）。不要なら `topics/agent/tool-exec-report.md` の構造化質問で明示承認を得て `git branch -D <ref>`。
