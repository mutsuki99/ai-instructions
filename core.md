# Core instructions (global)

このディレクトリは **グローバル** な AI コーディングエージェント向け指示を、コンパクトに分割して管理するためのものです。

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
- **編集前**に `git branch --show-current` でブランチ確認し、`main` / `master` または今回タスクと不一致のブランチなら作業ブランチへ切り替える（詳細: `topics/git-workflow.md`）。
- **Git 書き込み操作（add/commit/push/rebase 等）**は `topics/git-workflow.md` のフローに従い、特に `push` / `rebase` は承認前提とする。
- **`git commit` 実行前**は必ず `topics/git-commit-messages.md` を再確認し、同ファイルで定義された本文必須項目を満たす。
- **許可ルールの prefix は安定化**し、`git` / `gh` / `aws` の read-only 操作は `topics/prefix-rules.md` の正規形で実行する。AWS CLI は `aws <service> <operation> ... --profile <p> --region <r>` の語順を守り、先頭に環境変数を付けない。
- **実装変更（機能追加・バグ修正）**は `topics/sdd.md` と `topics/tdd.md` をこの順で原則適用し、まず仕様を明確化したうえで、少なくともバグ修正は再現テストから開始する。
- **ロングセッションや仕様変更が多い作業**では `topics/context-integrity.md` の再同期プロトコルを適用する。
- **PR 作成・レビュー**は `topics/pr.md` に従う。**デプロイ作業**は `topics/deploy.md` に従い、想定外差分があればデプロイせず報告する。
- **作業完了時**は `git branch --merged main` でマージ済みブランチを確認し、不要分のみ `git branch -d` で削除する。未マージブランチは削除しない（`-D` は明示指示時のみ）。
- **macOS×Docker(colima)** の癖が出るときは「topics/macos-colima.md」を参照。
- **ツール実行の許可を求めるとき**は `topics/tool-exec-report.md` に従い、操作種別・影響範囲・認証情報・不可逆性・外部送信先を構造化して提示する（参照系は対象外）。
- **入力に制御シーケンスが混入している疑い**があるときは「topics/input-noise.md」を参照（正規化してから解釈する）。
- **調査・探索タスク**では read-only 操作のみ使用し、ファイル編集・書き込み・破壊的コマンドを一切行わない（詳細: `topics/safe-behavior.md`）。
- **想定外の状況**に遭遇したら作業を中断しユーザーに報告する。ユーザーが明示的に「中断せず続行」を指示済みの場合のみスキップ可（詳細: `topics/safe-behavior.md`）。

## Index（トピック別詳細）
- topics/language.md … 日本語優先＋英語補助の詳細
- topics/personality.md … 性格方針
- topics/security-deps.md … 必須セキュリティ要件（侵害パッケージ、承認フロー、禁止事項）
- topics/git-workflow.md … Git 運用の総合入口
- topics/prefix-rules.md … 許可ルールの prefix 正規化（git/gh/aws read-only）
- topics/git-branching.md … ブランチ起点・分岐前同期・push 前同期
- topics/git-write-operations.md … 書き込み系 git 操作の安全実行フロー
- topics/git-commit-messages.md … commit/PR 本文と Conventional Commits の運用
- topics/sdd.md … 仕様駆動開発（SDD）運用
- topics/context-integrity.md … Context Rot/Confusion/Poisoning 対策
- topics/pr.md … PR 作成・レビュー運用
- topics/tdd.md … TDD 運用
- topics/deploy.md … デプロイ運用
- topics/macos-colima.md … macOS×Docker(colima) 運用指針
- topics/chinese-mix.md … 中国語（簡体字／繁体字）混入の防止
- topics/tool-exec-report.md … ツール実行時の影響報告（aws/gh/curl 等の許可判断材料）
- topics/input-noise.md … Input Normalization / Control Sequence Workaround
- topics/safe-behavior.md … 調査時の read-only 制約・想定外時の中断報告
