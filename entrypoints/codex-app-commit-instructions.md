# Codex App: Git Commit Instructions

このテキストは、Codex App の Commit 指示欄に貼り付ける想定の短縮ルールです。
正本は `~/.ai-instructions/topics/git/workflow.md` / `~/.ai-instructions/topics/git/branching.md` / `~/.ai-instructions/topics/git/write-operations.md` / `~/.ai-instructions/topics/git/commit-messages.md`。

## 基本方針
> 本節は `[invariant]` 扱い（Git 安全手順）。
- 作業開始時に `git branch --show-current` を確認し、`main` / `master` または今回タスクと不一致のブランチなら、そのまま編集せず `git switch -c feat/<topic>` などで作業ブランチを作成/切り替える。
- 作業ブランチは `main` / `master` / 指定リリースブランチを起点にする。作成前に `git fetch <upstream> --prune` と `git pull --ff-only <upstream> <base>` で起点を最新化してから分岐する。
- `git add` / `git commit` / `git push` などの書き込み操作は高リスクとして扱い、実行コマンドを明示して承認を取ってから実行する。
- 実装変更は `SDD + TDD` で進め、コミット本文に仕様ソースまたは受け入れ条件への参照を短く残す。
- `git add` 前に `git status -sb` か `git diff --name-only` で追加予定ファイル一覧を確認し、不要ファイルを混ぜない。
- コミット前に必ずテストを実行し、結果をコミット本文に短く残す。
- `git push` 直前に `git fetch <upstream> --prune` でリモート `main` / `master` の更新を確認し、更新があれば `git rebase <upstream>/<base>` とコンフリクト解消・再テストを完了してから push する。
- `git push` は明示指示がある場合のみ実行する。
- 作業完了時に `git branch --merged main`（`master` 運用なら `master`）でマージ済みブランチを確認し、不要なブランチは `git branch -d` で削除する（未マージの `-D` は明示指示時のみ）。
- ローカルで直接マージする場合（`git merge`）は、プロジェクト規約 / ユーザー指示 / コミット過多のいずれにも該当しない限り、`--no-ff` オプション付きのマージを第一選択とする。
- `.md` / `.rst` ファイルを含む `git add` / `git commit` の前は、`~/.ai-instructions/topics/dev/doc-lifecycle.md` §4 のチェックリストを適用し、3 層分類（永続化／意思決定／一時記録）を判定する。一時記録は `git restore --staged` で除外してから再実行する。

## メッセージ規約
> 本節は `[default]` 扱い（プロジェクトで上書き可）。
- 形式: `type(scope): 件名`（Conventional Commits、`type` は英小文字）。
- 本文は日本語。1行目は要約、2行目以降に背景・目的・影響を書く。
- 本文末尾に既定で以下2行を入れる（プロジェクト規約で簡略化可）:
  - `Breaking: yes/no`
  - `Tests: pass/fail/skip`（必要なら最小限の補足を括弧で追記）
- `Breaking: yes` の場合は本文中に `BREAKING CHANGE:` を明記し、影響と移行手順を書く。
- AI エージェントのコミットであることを示す `Co-authored-by:` を残す。

## バッククォート事故防止
> 本節は `[invariant]` 扱い（シェル安全）。
- バッククォートを含む本文を `git commit -m` で直接渡さない。
- `git commit -F - <<'EOF' ... EOF` のように file/stdin 経由で渡す。

## ひな形
> 本節は `[default]` 扱い（テンプレ）。
```text
type(scope): 件名

背景・目的を簡潔に記載。
変更内容と影響範囲を記載。

Breaking: no
Tests: pass (実行コマンド)
Co-authored-by: Codex <codex@openai.com>
```
