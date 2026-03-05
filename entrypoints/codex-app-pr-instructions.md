# Codex App: PR Creation Instructions

このテキストは、Codex App の PR 作成指示欄に貼り付ける想定の短縮ルールです。
正本は `~/.ai-instructions/topics/pr.md` と `~/.ai-instructions/topics/git-workflow.md` / `~/.ai-instructions/topics/git-branching.md` / `~/.ai-instructions/topics/git-write-operations.md` / `~/.ai-instructions/topics/git-commit-messages.md`。

## 基本方針
- 作業開始時に `git branch --show-current` を確認し、`main` / `master` または今回タスクと不一致のブランチなら、PR 用の対象ブランチを作成/切り替えてから変更を入れる。
- 作業ブランチは `main` / `master` / 指定リリースブランチの最新コミットから作成する（`git fetch <upstream> --prune` + `git pull --ff-only <upstream> <base>` を先に実行）。
- PR は「1つの目的」に絞る。差分が大きい場合は分割を検討する。
- サイズ目安:
  - 小: 〜200 行
  - 中: 201〜400 行
  - 大: 401 行以上は原則分割検討（機械的変更なら理由を本文に明記）
- PR タイトルは Conventional Commits 互換（例: `feat(app): ...`）を推奨。
- 動作確認は実行コマンドと結果（`✅ / ❌ / Skip`）を必ず記載する。
- `Breaking: yes` の場合、影響・移行手順・ロールバックを必ず具体化する。
- マージ後は `git branch --merged main` でマージ済みブランチを確認し、`git branch -d` で削除する（未マージの `-D` は明示指示時のみ）。

## 本文の必須構成（順序固定）
1. `概要`
2. `背景`
3. `変更点`
4. `影響範囲`
5. `破壊的変更`
6. `動作確認`
7. `運用メモ`（必要時のみ）

## 記述ルール
- 箇条書きは 1 行 1 トピックで短く具体的に書く。
- `変更点` はファイル単位で列挙し、要点を 1 行で書く。
- 長いログは貼らず、要約 + 参照先にする。
- レビューワに見てほしい観点（例: 認可境界、互換性）を先頭付近で示す。

## `gh pr create` 実行時の安全ルール
- 本文は `--body-file` を使い、CLI 引数へ直接長文を埋め込まない。
- バッククォートを含む場合もファイル経由で渡す（シェル展開事故を防止）。
- `git push` 直前にリモート `main` / `master`（必要なら指定リリースブランチ）の更新有無を確認し、更新があれば rebase とコンフリクト解消を完了してから push する。
- push/rebase を伴う場合は、実行コマンドを明示して承認を取ってから実行する。

## ひな形
```md
## 概要
-

## 背景
-

## 変更点
-

## 影響範囲
- 影響:
- リスクと対策:

## 破壊的変更
- Breaking: no
-

## 動作確認
- `実行コマンド`: ✅

## 運用メモ（必要な場合）
- 監視/メトリクス:
- ログ:
- Feature flag:
```
