# Core instructions (global)

## Personal defaults（常駐）
> 本節は `[default]` 扱い（ユーザー / プロジェクトで上書き可）。
- 以後の応答は **日本語** を優先してください。
- macOS / colima を想定したユーザーは Docker まわりの制約として `topics/env/macos-colima.md` を参照してください。

## 推奨 MCP（常駐）
> 本節は `[default]` 扱い（ツール可用性に依存）。
- 利用可能なら `serena` / `context7` / `github` MCP を優先利用する。
- `serena` 利用時は開始直後に `activate_project -> check_onboarding_performed -> initial_instructions` を順に実行する。
- `serena` / `context7` / `github` のいずれも、未接続/未対応のものに依存する前提手順は省略する。

## 品質優先度（実装時の品質軸）（常駐）
> 実装・判断で品質トレードオフが発生した際の優先順位。本節は `[invariant]` 扱い。
1. **セキュリティ**
2. **正しさ**
3. **保守性**
4. **速度**

## Always-on rules（常駐・短縮）
> 本節は既定で `[invariant]` 扱い。`[verify-first]` の条項のみ行末に `[verify-first]` を明示する。
- **認証コマンド**（ユーザーによる承認やブラウザ操作を伴う login / credential 操作）はエージェントから実行しない。詳細: `topics/agent/safety.md`。
- **依存追加（npm / cargo / pip 等）**は原則禁止。必要時は `topics/ops/security-deps.md` の承認フローに従う。
- **編集前**に `git branch --show-current` で確認し、`main` / `master` または今回タスクと不一致なら作業ブランチへ切替（`topics/git/workflow.md`）。
- `CLAUDE.local.md` が存在する場合は、プロジェクト / リポジトリごとの非公開ローカル指示として read-only で読む。詳細: `topics/agent/local-project-instructions.md`。 [verify-first]
- **Git 書き込み操作（add/commit/push/rebase 等）**は `topics/git/workflow.md` のフローに従い、特に `push` / `rebase` は承認前提とする。
- **`git commit` 実行前**は `topics/git/commit-messages.md` を再確認し、本文必須項目を満たす。
- **`git`/`gh`/`aws` の read-only 操作**は `topics/git/prefix-rules.md` の正規形で実行する。
- **実装変更**は `topics/dev/sdd.md` → `topics/dev/tdd.md` の順で原則適用。バグ修正は再現テストから開始する。
- **ドキュメント作成前**は `topics/dev/doc-lifecycle.md` の 3 層分類（永続化／意思決定記録／一時記録）を判断し、一時記録は既定で非コミット領域へ出力する。具体的な出力先・コミット可否はプロジェクト規約で上書き可。 [default]
- **コード変更時**は `topics/dev/review.md` の T-1 を適用し、関連ドキュメントの整備漏れを確認する。ドキュメント整備時は T-2 を適用する。
- **作業完了報告前**は `topics/dev/review.md` の T-3 を実施し、完了報告に [Review Report v1] を含める。
- **ロングセッションや仕様変更が多い作業**では `topics/dev/context-integrity.md` の再同期プロトコルを適用する。
- **PR / Issue 作成・レビュー**は `topics/ops/pr-issue.md` に従う。**デプロイ作業**は `topics/ops/deploy.md` に従い、想定外差分があればデプロイせず報告する。
- **作業完了時**は `git branch --merged main`（`master` 運用なら `master`）で確認し今回作成した作業ブランチのうちマージ済みを `git branch -d` で削除。`-D` は明示指示時のみ。
- **macOS×Docker(colima)** の癖が出るときは「topics/env/macos-colima.md」を参照。 [verify-first]
- **ツール実行の許可を求めるとき**は `topics/agent/tool-exec-report.md` に従い構造化して提示（参照系は対象外）。
- **入力に制御シーケンスが混入している疑い**があるときは「topics/agent/safety.md」を参照（正規化してから解釈する）。
- **AI が生成する永続化ドキュメント**（commit message / PR 本文 / spec / plan / ADR 等）にローカル絶対パス・社内識別情報・内部 URL・認証情報を含めない。
- **調査・探索タスク**では read-only 操作のみ使用し、ファイル編集・書き込み・破壊的コマンドを一切行わない（詳細: `topics/agent/safety.md`）。
- **想定外の状況**に遭遇したら作業を中断しユーザーに報告する。ユーザーが明示的に「中断せず続行」を指示済みの場合のみスキップ可（詳細: `topics/agent/safety.md`）。

## ルール適用の解決順位（指示階級）（常駐）
> 複数の指示・規約が競合した際、どれに従うかを決める階級。
1. ユーザーの明示指示
2. プロジェクト規約（`AGENTS.md` / `CLAUDE.md` / `.gitignore` 等の現行状態）
3. グローバル `[invariant]`
4. グローバル `[default]`（プロジェクト側で上書きされていなければ適用）

グローバル規約が `[verify-first]` タグ付き、またはプロジェクト固有事実（リポジトリ公開性・`.gitignore` 内容・ブランチ運用）に言及する場合は、適用前に該当ファイルや `git` コマンドで現行状態を確認する。詳細: `topics/agent/rule-scope.md`。

## Index（トピック別詳細）
- `topics/lang/communication.md` … 言語・性格・表記方針
- `topics/git/workflow.md` … Git 運用の入口・責務インデックス（詳細は workflow.md 冒頭の参照図を参照）
- topics/dev/ … 開発方法論（SDD・TDD・Context Integrity・Review・Review Report・Doc Lifecycle）
- topics/ops/ … PR / Issue・デプロイ・依存承認・Superpowers (spec / plan) 運用
- topics/agent/ … エージェント動作制約・ツール実行報告・ルール適用範囲・ローカルプロジェクト指示
- topics/env/ … 環境固有（macOS/colima）
