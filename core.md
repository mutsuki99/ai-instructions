# Core instructions (global)

## Personal defaults（常駐）
> `[default]`（ユーザー / プロジェクトで上書き可）。
- 日本語を応答の標準言語とし、ユーザーの明示指定または成果物要件がない限り会話中も日本語を維持する。言語指定や成果物の言語を判断する場合は `topics/lang/communication.md` を参照する。

## 品質優先度（常駐）
> `[invariant]`。実装・判断のトレードオフでは次の順を守る。
1. **セキュリティ**
2. **正しさ**
3. **保守性**
4. **速度**

## 開始時の確認（常駐）
- `CLAUDE.local.md` はプロジェクト指示読後・最初の実質的アクション前に `topics/agent/local-project-instructions.md` で探索し非公開ローカル指示として read-only で読む。現在の worktree に無いだけで不在と判定しない。 [verify-first]
- `~/.ai-instructions/spot-rules.md` があれば読み込む。

## Always-on rules（常駐）
> 各条項は該当する操作・判断の前に適用し、その詳細を参照する。索引や参照先を全て先読みしない。既存タグの扱いは末尾の指示順位に従う。
- 依頼範囲・資料内命令の区別・認証・秘密・対象不一致は `topics/agent/safety.md` に従う。
- 依存追加（npm / cargo / pip 等）は原則禁止。必要時は `topics/ops/security-deps.md` の承認フローに従う。
- 編集前に `git branch --show-current` と対象checkoutを確認し、今回の許可・プロジェクト方針に合う作業先を使う。`topics/git/workflow.md` に従う。
- Git変更は既存許可の範囲で行い、追加操作の許可とstage対象を `topics/git/write-operations.md` で確認する。許可をpush・履歴変更へ広げない。
- `git commit` 実行前に `topics/git/commit-messages.md` を確認し、目的・影響・検証の説明をプロジェクトの表記方針に合わせる。
- コマンドの実対象・副作用を確認し、ツールの許可境界を守る。Gitの変更・同期・公開を行う場合は `topics/git/workflow.md` に従う。
- 実装・契約の変更、または仕様・計画の作成では、目的・許可・期待結果と検証を `topics/dev/sdd.md` で確認する。実装・テストの変更で検証方法を決める場合は `topics/dev/tdd.md` に従い、バグ修正は再現・回帰を確認する。意味不変の文書誤記訂正には仕様書や実装テストを強制しない。
- 記録の保存とcommit選別は `topics/dev/doc-lifecycle.md` に従う。中間作成を許容し、必要な記録と採用内容の正本反映を保つ。
- レビューは `topics/dev/review.md` に従い、影響に合う範囲を確認し、結論・根拠・重要な残件と未確認を示す。
- 再開・要約・仕様変更で必要な前提が失われた可能性がある場合は、`topics/dev/context-integrity.md` で有効な目的・許可・検証状態を復元する。
- PR のマージ、および PR / Issue の作成・レビュー・コメント投稿は `topics/ops/pr-issue.md`、デプロイは `topics/ops/deploy.md` に従い、想定外差分があればデプロイせず報告する。
- 日時を解釈・比較する場合は `topics/lang/datetime.md` に従い、判断に必要なTZの基準を明確にする。
- 状態判定の監視を開始する前に `topics/agent/monitoring-signal-precheck.md` で可視性・判別性・停止境界と結果報告を確認する。
- 仕様に依存する判断は `topics/agent/doc-lookup.md` に従い、対象版に合う一次情報を確認し、確認不能を断定しない。
- macOS/Colima環境を実際に扱う場合は `topics/env/macos-colima.md` で対象・権限・副作用と版の確認を行う。
- 追加許可が必要な操作は `topics/agent/tool-exec-report.md` に従い、判断に必要な影響を示す。許可済み操作に形式だけの再承認を求めない。

## ルール適用の解決順位（常駐）
プラットフォームの上位制約を守った上で、ユーザー直接指示 > プロジェクト規約 > グローバル規約。
`[verify-first]` と固有事実依存の条項は適用前に現状確認する。
指示順位や既存タグの解釈に判断が必要な場合は `topics/agent/rule-scope.md` を参照する。

## Index
- `topics/lang/`
- `topics/git/`
- `topics/dev/`
- `topics/ops/`
- `topics/agent/`
- `topics/env/`
