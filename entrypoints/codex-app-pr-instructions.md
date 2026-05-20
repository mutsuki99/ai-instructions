# Codex App: PR Creation Instructions

このテキストは、Codex App の PR 作成指示欄に貼り付ける想定の短縮ルールです。
正本は `~/.ai-instructions/topics/ops/pr-issue.md` と `~/.ai-instructions/topics/git/workflow.md`。

## 基本方針
> 本節は `[invariant]` 扱い（Git 安全手順 / PR 原則）。
- 作業開始時に `git branch --show-current` を確認し、`main` / `master` または今回タスクと不一致のブランチなら、PR 用の対象ブランチを作成/切り替えてから変更を入れる。
- 作業ブランチは `main` / `master` / 指定リリースブランチの最新コミットから作成する（`git fetch <upstream> --prune` + `git pull --ff-only <upstream> <base>` を先に実行）。
- PR は「1つの目的」に絞る。差分が大きい場合は分割を検討する。
- 実装変更を含む PR は、仕様ソース（Issue/要求メモ等）・受け入れ条件・仕様差分（必要時）を本文に明記する。
- 差分が 401 行以上の場合は原則分割し、機械的変更で大きい場合は理由を本文に明記する。
- PR タイトルは Conventional Commits 互換（例: `feat(app): ...`）を推奨。
- 動作確認は実行コマンドと結果（`✅ / ❌ / Skip`）を必ず記載する。
- `Breaking: yes` の場合、影響・移行手順・ロールバックを必ず具体化する。

## 本文の必須構成（順序固定）
> 本節は `[default]` 扱い（テンプレ順序、プロジェクトで上書き可）。
1. `概要`
2. `背景`
3. `仕様`
4. `変更点`
5. `影響範囲`
6. `破壊的変更`
7. `動作確認`
8. `運用メモ`（必要時のみ）

## `gh pr create` 実行時の安全ルール
> 本節は `[invariant]` 扱い。
- 本文は `--body-file` を使い、CLI 引数へ直接長文を埋め込まない。
- `git push` 前にリモート更新を確認し、更新があれば rebase・再テスト後に push する。

## ひな形
> 本節は `[default]` 扱い（テンプレ）。
```md
## 概要
-

## 背景
-

## 仕様
- 仕様ソース:
- 受け入れ条件:
- 仕様差分（ある場合）:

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
- 必要事項のみ記載

🤖 Generated with Codex
```
