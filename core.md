# Core instructions (global)

## Personal defaults（常駐）
> `[default]`（ユーザー / プロジェクトで上書き可）。
- 日本語を応答の標準言語とし、ユーザーの明示指定または成果物要件がない限り会話中も日本語を維持する。`topics/lang/communication.md` に従う。

## 推奨 MCP（常駐）
> `[default]`（ツール可用性に依存）。
- 利用可能なら `context7` / `github` MCP を優先する。
- `.serena` が追跡済みの場合だけ `serena` を有効化し、開始時に `activate_project -> check_onboarding_performed -> initial_instructions` を実行する。
- 未接続・未対応の MCP に依存する手順は省略する。

## 品質優先度（常駐）
> `[invariant]`。実装・判断のトレードオフでは次の順を守る。
1. **セキュリティ**
2. **正しさ**
3. **保守性**
4. **速度**

## Always-on rules（常駐）
> 既定は `[invariant]`。他のカテゴリは行末に明示する。
- 安全行動は `topics/agent/safety.md` に従う。
- 依存追加（npm / cargo / pip 等）は原則禁止。必要時は `topics/ops/security-deps.md` の承認フローに従う。
- 編集前に `git branch --show-current` を確認し、`main` / `master` または今回タスクと不一致なら作業ブランチへ切替。`topics/git/workflow.md` / `topics/git/branching.md` に従う。 [verify-first]
- `CLAUDE.local.md` はプロジェクト指示読後・最初の実質的アクション前に `topics/agent/local-project-instructions.md` で探索し非公開ローカル指示として read-only で読む。現在の worktree に無いだけで不在と判定しない。 [verify-first]
- `~/.ai-instructions/spot-rules.md` があれば読み込む。
- Git 書き込みは `topics/git/workflow.md` の承認フローに従う。push/rebase は承認前提。
- `git commit` 実行前に `topics/git/commit-messages.md` を再確認し本文必須項目を満たす。
- git/gh/aws の read-only 操作は `topics/git/prefix-rules.md` に従う。
- 実装は `topics/dev/sdd.md` → `topics/dev/tdd.md` を適用し、対応難易度 Tier を示す。バグ修正は再現テストから始める。
- 文書作成前は `topics/dev/doc-lifecycle.md` の3層分類を行う。 [default]
- .md / .rst 等を含む add/commit 前は `topics/dev/doc-lifecycle.md` §4 を必ず適用する。
- レビューは `topics/dev/review.md` のT-1〜T-4で範囲を決め、報告は `topics/dev/review-summary.md`。構造化Evidenceは必要時のみ。
- 長い作業・仕様変更が多い場合は `topics/dev/context-integrity.md` で再同期する。
- PR のマージ、および PR / Issue の作成・レビュー・コメント投稿は `topics/ops/pr-issue.md`、デプロイは `topics/ops/deploy.md` に従い、想定外差分があればデプロイせず報告する。
- 日時表記・解釈はTZを明示し、未指定入力への既定TZの前提も示す。`topics/lang/datetime.md` に従う。
- 状態監視のarming前に `topics/agent/monitoring-signal-precheck.md` のシグナル検査を設計・実行する。
- ライブラリ/API/CLI等の仕様は `topics/agent/doc-lookup.md` で最新文書を取得し、訓練データで断定しない。 [default]
- macOS×Docker(colima)固有挙動は `topics/env/macos-colima.md` を確認する。 [verify-first]
- ツール実行の許可要求は `topics/agent/tool-exec-report.md` で影響を提示する（参照系は対象外）。

## ルール適用の解決順位（常駐）
ユーザー指示 > プロジェクト規約 > グローバル `[invariant]` > `[default]`。
`[verify-first]` と固有事実依存の条項は適用前に現状確認する。
詳細・分類・索引・常駐文体は `topics/agent/rule-scope.md`。

## Index
- `topics/lang/`
- `topics/git/`
- `topics/dev/`
- `topics/ops/`
- `topics/agent/`
- `topics/env/`
