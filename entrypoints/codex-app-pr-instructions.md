# Codex App: PR Creation Instructions

Codex App の PR 指示欄向け短縮ルール。正本は
`~/.ai-instructions/topics/ops/pr-issue.md` / `~/.ai-instructions/topics/git/workflow.md`。

## 安全規約
> 本節は `[invariant]` 扱い。
- `git branch --show-current` を確認し、`main` / `master` または今回タスクと不一致なら対象ブランチへ切り替える。
- PR 作成前にブランチ名が PR の目的を説明しているか確認し、自動採番名のままなら `git branch -m` でリネームしてから作成する。
- PR 作成、push、マージ、リモートブランチ削除は外部書き込みとして対象・影響・コマンドを示し、承認を得てから実行する。
- 実装変更では仕様ソース・受け入れ条件・仕様差分を本文へ記載する。
- 動作確認はコマンドと結果を記載し、`Breaking: yes` なら影響・移行・ロールバックを具体化する。
- `gh pr create` は `--body-file` を使う。push 前に上流更新を確認し、必要なら rebase・再テストする。

## 既定方針
> 本節は `[default]` 扱い。
- PR は「1つの目的」に絞り、大きな差分は分割を検討する。
- タイトルは Conventional Commits 互換を推奨する。
- 401行以上は分割を検討し、機械的変更なら理由を書く。
- 指定がなければ merge commit を第一選択とし、マージ後のリモート作業ブランチを削除する。

## 本文構成
> 本節は `[default]` 扱い。順序の正本は `pr-issue.md` のテンプレ。
1. `概要`
2. `背景`
3. `仕様`
4. `変更点`
5. `影響範囲`
6. `破壊的変更`
7. `動作確認`
8. `ロールアウト / ロールバック`（必要時）
9. `運用メモ`（必要時）

本文末尾に `🤖 Generated with Codex` を記載する。
