# グローバル規約と template 規約の対応表

## 目的

`project-template/template/` の規約と、モノリポジトリで管理するグローバル AI 規約の重複・差分を追跡する。
この表は正本を統合するものではなく、後続の重複整理で判断材料にする保守文書である。

## スコープ境界

- グローバル規約は AI ツールへ配布する共通の作業規約。
- template 規約はコピー先プロジェクトが選択・調整して使う初期成果物。
- template 規約からグローバル規約への実行時依存を作らず、コピー後も自己完結させる。
- 両者の意味変更や自動生成は、本表とは別の意思決定と検証を経て行う。

## 対応関係

| 領域 | グローバル側の正本 | template 側 | 現状の関係 | 後続候補 |
|---|---|---|---|---|
| 品質優先度 | `core.md` | `template/docs/conventions/development.md` | 順位は同等。スコープごとに保持 | 文言 drift の検出可否を検討 |
| 技術用語の直訳回避 | `topics/lang/communication.md` | `template/docs/conventions/communication.md` | template は短縮版 | 代表例の同期方針を検討 |
| Git ブランチ・コミット | `topics/git/` | `template/AGENTS.md` / `template/docs/conventions/git.md` | worktree 内編集の安全境界を共有。template は導入用に簡略化し、ツール固有の承認方法は含めない | 安全要件と推奨事項の分類を維持 |
| SDD / TDD | `topics/dev/sdd.md` / `topics/dev/tdd.md` | `template/docs/conventions/development.md` / `template/docs/spec/README.md` | 仕様ソース・最小項目・受け入れ基準から変更までの追跡を共有。template はプロファイル別の軽量運用を許容 | ID 運用の負担を利用実績で見直す |
| 3 層ドキュメント分類 | `topics/dev/doc-lifecycle.md` | `template/docs/conventions/documentation.md` | template は具体的な配置を定義 | 用語と層間移送だけ同期候補 |
| レビュー | `topics/dev/review.md` / `topics/dev/review-summary.md` | `template/docs/conventions/review.md` / `template/docs/conventions/git.md` | 人向け重大度とサマリ項目を共有。template は独自の多層レビューを保持し、構造化記録と委譲手順は含めない | 所見ゼロ時の報告運用を利用実績で確認 |
| 想定外時の安全行動 | `topics/agent/safety.md` | `template/docs/conventions/development.md` | 状態変更を止め、read-only 調査で原因を絞る境界を共有 | プロジェクト固有の中断条件で詳細化 |
| デプロイ対象確認 | `topics/ops/deploy.md` | `template/docs/operation/runbook-template.md` | 期待環境と公式 read-only コマンドで取得した実値の照合を共有 | 基盤別 Runbook で確認コマンドを具体化 |
| 依存検疫・サプライチェーン | `topics/ops/security-deps.md` | `template/docs/conventions/security.md` / `supply-chain/` | template はエコシステム別手順を含む | 検疫時間などの drift 検出を検討 |

## 意図的に同期しない領域

- `core.md` / entrypoint の読み込み経路、token budget、footprint baseline、`policy/` / `scripts/` の保守機構
- Claude Code hook、構造化質問 UI、ローカル指示ファイル探索などのツール・実行環境固有手順
- Canonical Context、構造化 Review Report、サブエージェント委譲などのエージェント内部プロトコル
- template からグローバル規約への実行時リンク、共通 Markdown の自動生成、規約本文の機械コピー
