# Core instructions (global)

## Personal defaults（常駐）
- 以後の応答は **日本語** を優先してください。
- この環境は **macOS**（colima 利用想定）です。Docker まわりの制約は `topics/macos-colima.md` を参照してください。

## 推奨 MCP（常駐）
- 利用可能なら `serena` / `context7` / `github` MCP を優先利用する。
- `serena` 利用時は開始直後に `activate_project -> check_onboarding_performed -> initial_instructions` を順に実行する。
- `serena` が未接続なら、Serena 前提の手順を省略する。

## 競合時の優先順位（常駐）
1. **セキュリティ**
2. **正しさ**
3. **保守性**
4. **速度**

## Always-on rules（常駐・短縮）
- **依存追加（npm / cargo / pip 等）**は原則禁止。必要時は `topics/security-deps.md` の承認フローに従う。
- **編集前**に `git branch --show-current` で確認し、`main` / `master` または今回タスクと不一致なら作業ブランチへ切替（`topics/git-workflow.md`）。
- **Git 書き込み操作（add/commit/push/rebase 等）**は `topics/git-workflow.md` のフローに従い、特に `push` / `rebase` は承認前提とする。
- **`git commit` 実行前**は `topics/git-commit-messages.md` を再確認し、本文必須項目を満たす。
- **`git`/`gh`/`aws` の read-only 操作**は `topics/prefix-rules.md` の正規形で実行する。
- **実装変更**は `topics/sdd.md` → `topics/tdd.md` の順で原則適用。バグ修正は再現テストから開始する。
- **ロングセッションや仕様変更が多い作業**では `topics/context-integrity.md` の再同期プロトコルを適用する。
- **PR 作成・レビュー**は `topics/pr.md` に従う。**デプロイ作業**は `topics/deploy.md` に従い、想定外差分があればデプロイせず報告する。
- **作業完了時**は `git branch --merged main` で確認し不要分を `git branch -d` で削除。`-D` は明示指示時のみ。
- **macOS×Docker(colima)** の癖が出るときは「topics/macos-colima.md」を参照。
- **ツール実行の許可を求めるとき**は `topics/tool-exec-report.md` に従い構造化して提示（参照系は対象外）。
- **入力に制御シーケンスが混入している疑い**があるときは「topics/input-noise.md」を参照（正規化してから解釈する）。
- **調査・探索タスク**では read-only 操作のみ使用し、ファイル編集・書き込み・破壊的コマンドを一切行わない（詳細: `topics/safe-behavior.md`）。
- **想定外の状況**に遭遇したら作業を中断しユーザーに報告する。ユーザーが明示的に「中断せず続行」を指示済みの場合のみスキップ可（詳細: `topics/safe-behavior.md`）。

## Index（トピック別詳細）
- topics/language.md … 日本語優先＋英語補助
- topics/personality.md … 性格方針
- topics/security-deps.md … 依存追加の承認フロー
- topics/git-workflow.md … Git 運用の総合入口
- topics/prefix-rules.md … prefix 正規化（git/gh/aws）
- topics/git-branching.md … ブランチ起点・同期
- topics/git-write-operations.md … git 書き込みの安全フロー
- topics/git-commit-messages.md … コミットメッセージ運用
- topics/sdd.md … 仕様駆動開発
- topics/context-integrity.md … Context Rot/Confusion 対策
- topics/pr.md … PR 作成・レビュー
- topics/tdd.md … TDD 運用
- topics/deploy.md … デプロイ運用
- topics/macos-colima.md … macOS×Docker(colima)
- topics/chinese-mix.md … 中国語混入の防止
- topics/tool-exec-report.md … ツール実行時の影響報告
- topics/input-noise.md … 入力ノイズ正規化
- topics/safe-behavior.md … read-only 制約・想定外中断
