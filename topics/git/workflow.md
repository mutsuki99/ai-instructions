# Git 運用

## Git 運用（総合入口）
> 本節は `[invariant]` 扱い（参照構造）。

このファイルは Git ルールの入口です。詳細は下記の分割トピックを参照してください。

### 最低限の必須ルール
> 本節は `[invariant]` 扱い（安全規約）。ただし PR 経由マージ推奨の条項のみ `[default]`。

- **`main` / `master` ブランチ上で直接作業しない**。
- **今回タスクと無関係なトピックブランチのまま作業を開始しない**。
- ファイル編集や `git add` の前に `git branch --show-current` で現在ブランチ名を確認する。
- 現在ブランチが `main` / `master`、または今回タスクと不一致の場合は、**作業ブランチを作成または切り替えてから着手**する。
- 作業ブランチは `main` / `master` / ユーザー指定リリースブランチの最新コミットから作成する（作成前に `fetch` + `pull --ff-only` で同期）。 [verify-first]
- 作業ブランチ名がタスク内容を説明しているか確認する。renameの既定許可は `topics/git/branching.md` の自己作成・未共有・初回などの条件を満たす場合に限る。不明・共有・明示禁止なら先取りしない。 [verify-first]
- main/master へのマージは **PR 経由を推奨** とする。直接マージが必要な場合はプロジェクトのルールファイル（AGENTS.md 等）で明示すること。 [default]

### 参照構造
> 本節は `[invariant]` 扱い（参照構造）。workflow.md（本ファイル）は Git 運用の入口。詳細は以下に分岐する。

- `topics/git/branching.md` … リモート判定・分岐前同期・push 前確認・ブランチ整理
- `topics/git/write-operations.md` … 読み取り/書き込みの分類・安全フロー・`git add` ルール
- `topics/git/commit-messages.md` … Conventional Commits 形式・必須メタ情報
- `topics/git/prefix-rules.md` … `git` / `gh` / `aws` の read-only コマンド正規形

### 運用メモ
> 本節は `[invariant]` 扱い（例外運用規約）。

- `main` / `master` 直作業を含め、「このブランチで続ける」指示がユーザーから明示されている場合のみ、例外として継続する。
