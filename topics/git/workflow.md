# Git 運用

## Git 運用（総合入口）
このファイルは Git ルールの入口です。詳細は下記の分割トピックを参照してください。

### 最低限の必須ルール
- **`main` / `master` ブランチ上で直接作業しない**。
- **今回タスクと無関係なトピックブランチのまま作業を開始しない**。
- ファイル編集や `git add` の前に `git branch --show-current` で現在ブランチ名を確認する。
- 現在ブランチが `main` / `master`、または今回タスクと不一致の場合は、**作業ブランチを作成または切り替えてから着手**する。
- 作業ブランチは `main` / `master` / ユーザー指定リリースブランチの最新コミットから作成する（作成前に `fetch` + `pull --ff-only` で同期）。
- main/master へのマージは **PR 経由を推奨** とする。直接マージが必要な場合はプロジェクトのルールファイル（AGENTS.md 等）で明示すること。

### 詳細トピック
- `topics/git/branching.md`
  - upstream/origin 判定
  - 分岐前の同期手順
  - push 前の上流更新チェックと rebase フロー
- `topics/git/write-operations.md`
  - 読み取り系 / 書き込み系コマンドの分類
  - 書き込み操作の標準フロー
  - `git add` での誤追加防止
- `topics/git/commit-messages.md`
  - バッククォート事故防止
  - Conventional Commits 日本語運用
  - `Breaking` / `Tests` メタ情報

### 運用メモ
- `main` / `master` 直作業を含め、「このブランチで続ける」指示がユーザーから明示されている場合のみ、例外として継続する。
