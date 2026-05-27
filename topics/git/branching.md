# Git ブランチ運用

> 本ファイルは `topics/git/workflow.md` の詳細トピック。ブランチ作成判定・分岐前同期・push 前確認・ブランチ整理を定義する。

## Git ブランチ運用

### Git リモート（upstream / origin）の取り扱い
> 本節は `[verify-first]` 扱い（実在 remote の確認が必要）。

- fork 運用を想定し、**upstream（上流）= origin と決め打ちしない**。
- 上流判定が必要な場合は、まず **`git remote -v`** で確認する（読み取りのみ）。
- 判定ルール（原則）:
  - `upstream` という名前の remote が存在すれば、それを上流として扱う。
  - `upstream` が無く `origin` のみの場合は、origin を上流として扱う。
  - push は **原則 `origin`**。`upstream` への push は明示指示がある場合のみ。

### 作業ブランチ作成時の起点ルール（必須）
> 本節は `[verify-first]` 扱い（起点ブランチ名の確認が必要）。

- 新規作業ブランチは、**`main` / `master` / ユーザーが指定したリリースブランチ**のいずれかから作成する。
- 指定がない限り、`main`（既存運用が `master` の場合は `master`）を起点にする。
- 過去タスクの作業ブランチや、今回タスクと無関係なブランチを起点にしない。

### 分岐前のリモート最新化（必須）
> 本節は `[invariant]` 扱い（手順規約）。

- 作業ブランチ作成前に、起点ブランチのリモート更新を取り込んでから分岐する。
- 推奨手順（`upstream` があれば `upstream`、なければ `origin`）:
  1. `git remote -v`
  2. `git fetch <upstream-remote> --prune`
  3. `git switch <base-branch>`
  4. `git pull --ff-only <upstream-remote> <base-branch>`
  5. `git switch -c <work-branch>`

### `git push` 前の上流更新チェック（必須）
> 本節は `[invariant]` 扱い（安全規約）。

- `git push` 直前に、リモート `main` / `master`（起点がリリースブランチならそのブランチも）の更新有無を確認する。
- リモート更新がある場合は、**push 前に必ず rebase** し、コンフリクト解消とテスト再実行を完了させる。
- 推奨手順（`upstream` があれば `upstream`、なければ `origin`）:
  1. `git fetch <upstream-remote> --prune`
  2. `git rebase <upstream-remote>/<base-branch>`
  3. コンフリクト解消後にテストを再実行
  4. 必要に応じて `git push --force-with-lease origin <work-branch>`

### 作業完了後のブランチ整理（推奨）
> 本節は `[invariant]` 扱い（安全規約、-D は明示指示時のみ）。

- 作業完了時に `git branch --merged main`（`master` 運用なら `master`）を実行し、マージ済み作業ブランチを確認する。
- 不要なマージ済みブランチは `git branch -d <branch>` で削除する。
- 未マージブランチは削除しない。`git branch -D` はユーザーの明示指示がある場合のみ使う。
- `backup/*` プレフィックスのバックアップブランチも作業完了時の確認対象とする（未マージ ref として作成されるため上記の `git branch --merged` では検出されない）。保持の必要が無いものは AskUserQuestion で承認を取得してから `git branch -D <ref>` で削除する（AskUserQuestion による承認は本節「ユーザーの明示指示」に該当する）。
