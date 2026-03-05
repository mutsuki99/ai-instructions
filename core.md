# Core instructions (global)

このディレクトリは **グローバル** な AI コーディングエージェント向け指示を、コンパクトに分割して管理するためのものです。

## Personal defaults（常駐）
- 以後の応答は **日本語** を優先してください。
- この環境は **macOS** です。特有の制約に注意してタスクを検討してください。
  - Docker コンテナにマウントしたボリュームのパーミッションを**ホスト側から**変更できないことがあります。
  - Docker ソケット（`docker.sock`）へのアクセスに特有のクセがあります（**colima** 使用が主因の一つ）。
  - 具体的な対処は「macOS × Docker（colima）」の項を参照。

## 推奨 MCP（常駐）
- 以下の MCP が使用できる場合は積極的に利用します。
  - serena mcp
    - セッション開始直後に、serena.activate_project → serena.check_onboarding_performed → serena.initial_instructions をこの順で呼ぶ。
    - もし serena.* ツールが見つからない場合は、Serena は未接続として扱い、以後は Serena 前提の手順を省略する。
    - check_onboarding_performed が未実施を示した場合は、オンボーディングを開始する（またはユーザーにオンボーディング実行可否を簡潔に確認する）。
  - context7 mcp
    - 技術調査の際は優先して確認する。
  - Github MCP
    - PR / Issue の確認・作成・更新処理に使う。

## 競合時の優先順位（常駐）
1. **セキュリティ**
2. **正しさ**
3. **保守性**
4. **速度**

## Always-on rules（常駐・短縮）
- **依存追加（npm / cargo / pip 等）**は原則禁止。必要なら「topics/security-deps.md」を読んだ上で、3日検疫・安全オプション・自動化経路（Dockerfile/Makefile/CI）への適用を満たしつつ、理由と代替案と影響（SBOM/lock 変更、CVEs 等）を提示して承認を取る。
- **ファイル編集を始める前**に `git branch --show-current` で現在ブランチを確認し、`main` / `master` または今回タスクと不一致のブランチなら、作業ブランチを作成/切り替えてから着手する（詳細: `topics/git-workflow.md`）。
- **Git の書き込み操作（add/commit/push/rebase 等）**は原則「topics/git-workflow.md」のフローに従う。特に `git push` / `rebase` は事前に状況整理して承認を取る。
- **実装変更（機能追加・バグ修正）**は「topics/tdd.md」の TDD（Red → Green → Refactor）を原則適用し、少なくともバグ修正は再現テストから開始する。
- **PR 作成・レビュー**は「topics/pr.md」を参照（サイズ基準、テンプレ、検証項目）。
- **デプロイ作業**は「topics/deploy.md」に従い、可能な場合は環境差分の公式 diff/plan を必ず確認し、想定外差分があればデプロイせず報告する。
- **作業完了時のブランチ整理**として `git branch --merged main` でマージ済みブランチを確認し、不要分は `git branch -d` で削除する。未マージは削除しない（`-D` は明示指示時のみ）。
- **macOS×Docker(colima)** の癖が出るときは「topics/macos-colima.md」を参照。
- **入力に制御シーケンスが混入している疑い**があるときは「topics/input-noise.md」を参照（正規化してから解釈する）。

## Index（トピック別詳細）
- topics/language.md … 日本語優先＋英語補助の詳細
- topics/personality.md … 性格方針（プロフェッショナル寄り、丁寧、親しみやすさと厳しさの中庸）
- topics/security-deps.md … 必須セキュリティ要件（侵害パッケージ、承認フロー、禁止事項）
- topics/git-workflow.md … Git 運用の総合入口（分岐先ガイド）
- topics/git-branching.md … ブランチ起点・分岐前同期・push 前同期
- topics/git-write-operations.md … 書き込み系 git 操作の安全実行フロー
- topics/git-commit-messages.md … commit/PR 本文と Conventional Commits の運用
- topics/pr.md … PR 作成・レビュー運用（サイズ基準、テンプレ）
- topics/tdd.md … TDD 運用（Red-Green-Refactor、DoD、例外）
- topics/deploy.md … デプロイ運用（公式 diff/plan 必須、想定外差分時の中止・報告）
- topics/macos-colima.md … macOS×Docker(colima) 運用指針
- topics/chinese-mix.md … 中国語（簡体字／繁体字）混入の防止
- topics/input-noise.md … Input Normalization / Control Sequence Workaround
