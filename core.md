# Core instructions (global)

## Personal defaults（常駐）
> 本節は `[default]` 扱い（ユーザー / プロジェクトで上書き可）。
- 以後の応答は **日本語** を優先してください。
- macOS / colima を想定したユーザーは Docker まわりの制約として `topics/env/macos-colima.md` を参照してください。

## 推奨 MCP（常駐）
> 本節は `[default]` 扱い（ツール可用性に依存）。
- 利用可能なら `context7` / `github` MCP を優先利用する。
- `serena` MCP はプロジェクトに `.serena` がコミットされている場合のみ有効化する（未コミットなら自動有効化しない）。利用する場合は開始直後に `activate_project -> check_onboarding_performed -> initial_instructions` を順に実行する。
- いずれの MCP も、未接続/未対応のものに依存する前提手順は省略する。

## 品質優先度（実装時の品質軸）（常駐）
> 実装・判断で品質トレードオフが発生した際の優先順位。本節は `[invariant]` 扱い。
1. **セキュリティ**
2. **正しさ**
3. **保守性**
4. **速度**

## Always-on rules（常駐・短縮）
> 本節は既定で `[invariant]` 扱い。`[verify-first]` の条項のみ行末に `[verify-first]` を明示する。
- **安全行動**は `topics/agent/safety.md` を適用（認証コマンド禁止 / 調査タスク read-only / 想定外中断 / 入力ノイズ正規化 / 永続化文書への秘匿情報混入禁止）。
- **依存追加（npm / cargo / pip 等）**は原則禁止。必要時は `topics/ops/security-deps.md` の承認フローに従う。
- **Git ブランチ運用**は `topics/git/workflow.md` / `topics/git/branching.md` を適用。編集前に `git branch --show-current` で確認し、`main` / `master` または今回タスクと不一致なら作業ブランチへ切替。AI 由来の自動生成名（例: `claude/<adj>-<noun>-<hex>`）の場合は意味のある名前へ `git branch -m` でリネームし告知する。作業完了時は `git branch --merged main`（`master` 運用なら `master`）で確認し今回作成した作業ブランチのうちマージ済みを `git branch -d` で削除。`-D` は明示指示時のみ。
- `CLAUDE.local.md` が存在する場合は、プロジェクト / リポジトリごとの非公開ローカル指示として read-only で読む。詳細: `topics/agent/local-project-instructions.md`。 [verify-first]
- **Git 書き込み操作（add/commit/push/rebase 等）**は `topics/git/workflow.md` のフローに従い、特に `push` / `rebase` は承認前提とする。
- **`git commit` 実行前**は `topics/git/commit-messages.md` を再確認し、本文必須項目を満たす。
- **`git`/`gh`/`aws` の read-only 操作**は `topics/git/prefix-rules.md` の正規形で実行する。
- **実装変更**は `topics/dev/sdd.md` → `topics/dev/tdd.md` の順で原則適用。バグ修正は再現テストから開始する。
- **ドキュメント作成前**は `topics/dev/doc-lifecycle.md` の 3 層分類を判断する。 [default]
- **ドキュメント系拡張子（.md / .rst 等）を含む `git add` / `git commit` の前**は `topics/dev/doc-lifecycle.md` §4 コミット前チェックリスト を必ず適用する。
- **コード変更時**は `topics/dev/review.md` の T-1 を適用し、関連ドキュメントの整備漏れを確認する。ドキュメント整備時は T-2 を適用する。
- **作業完了報告前**は `topics/dev/review.md` の T-3 を実施し、完了報告には人向けサマリを含める（構造化記録 [Review Report v1] は Evidence 側に残す）。
- **ロングセッションや仕様変更が多い作業**では `topics/dev/context-integrity.md` の再同期プロトコルを適用する。
- **PR / Issue 作成・レビュー**は `topics/ops/pr-issue.md` に従う。**デプロイ作業**は `topics/ops/deploy.md` に従い、想定外差分があればデプロイせず報告する。
- **macOS×Docker(colima)** の癖が出るときは `topics/env/macos-colima.md` を参照。 [verify-first]
- **ツール実行の許可を求めるとき**は `topics/agent/tool-exec-report.md` に従い構造化して提示（参照系は対象外）。

## ルール適用の解決順位（指示階級）（常駐）
> 指示階級: ユーザー指示 > プロジェクト規約 > グローバル `[invariant]` > グローバル `[default]`。
> `[verify-first]` 条項およびプロジェクト固有事実依存の条項は適用前に現行状態を確認する。
> 詳細・判定ヒューリスティクス・Always-on rules スタイルガイドは `topics/agent/rule-scope.md` を参照。

## Index（トピック別詳細）
> 各トピックの概要・参照導線は `topics/agent/rule-scope.md` §Index が canonical。
- `topics/lang/`
- `topics/git/`
- `topics/dev/`
- `topics/ops/`
- `topics/agent/`
- `topics/env/`
