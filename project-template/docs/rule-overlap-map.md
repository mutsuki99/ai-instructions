# グローバル規約と template 規約の対応表

## 目的

`project-template/template/` の規約と、モノリポジトリで管理するグローバル AI 規約の重複・差分を追跡する。
この表は正本を統合するものではなく、後続の重複整理で判断材料にする保守文書である。
対応ファイルの機械可読な正本と最新の判断記録は
`../../policy/checks.json` の `cross_scope_checks` に置く。

## スコープ境界

- グローバル規約は AI ツールへ配布する共通の作業規約。
- template 規約はコピー先プロジェクトが選択・調整して使う初期成果物。
- template 規約からグローバル規約への実行時依存を作らず、コピー後も自己完結させる。
- 両者の意味変更や自動生成は、本表とは別の意思決定と検証を経て行う。

## 変更時の確認

下表に登録された片側の規約を変更するときは、同じ ID の反対側と本表を確認し、
`local/repo-maintenance.md` §「グローバル規約と template 規約の cross-scope 確認」に従って
`synchronized` / `no_change_needed` / `intentional_difference` の判断、理由、最新 digest を
`policy/checks.json` に記録する。

## 対応関係

正確な対象パスは `policy/checks.json` の同じ ID を正本とし、ここでは重複させない。

| ID | 領域 | 現状の関係 | 後続候補 |
|---|---|---|---|
| `quality-priority` | 品質優先度 | 順位は同等。スコープごとに保持 | 順位を安定不変条件として検査 |
| `communication` | 技術用語の直訳回避 | template は短縮版 | 代表例の同期方針を検討 |
| `git-workflow` | Git ブランチ・コミット | worktree 内編集の安全境界を共有。template は導入用に簡略化し、ツール固有の承認方法は含めない | 安全要件と推奨事項の分類を維持 |
| `sdd-tdd` | SDD / TDD | 仕様ソース・最小項目・受け入れ基準から変更までの追跡を共有。template はプロファイル別の軽量運用を許容 | ID 運用の負担を利用実績で見直す |
| `doc-lifecycle` | 3 層ドキュメント分類 | template は具体的な配置を定義 | 用語と層間移送だけ同期候補 |
| `review` | レビュー | 人向け重大度とサマリ項目を共有。template は独自の多層レビューを保持し、構造化記録と委譲手順は含めない | 人向け重大度を安定不変条件として検査 |
| `safety` | 想定外時の安全行動 | 状態変更を止め、read-only 調査で原因を絞る境界を共有 | プロジェクト固有の中断条件で詳細化 |
| `deploy` | デプロイ対象確認 | 期待環境と公式 read-only コマンドで取得した実値の照合を共有 | 基盤別 Runbook で確認コマンドを具体化 |
| `security-deps` | 依存検疫・サプライチェーン | template はエコシステム別手順を含む | 72 時間の基準を安定不変条件として検査 |

## 意図的に同期しない領域

- `core.md` / entrypoint の読み込み経路、token budget、footprint baseline、`policy/` / `scripts/` の保守機構
- Claude Code hook、構造化質問 UI、ローカル指示ファイル探索などのツール・実行環境固有手順
- Canonical Context、構造化 Review Report、サブエージェント委譲などのエージェント内部プロトコル
- template からグローバル規約への実行時リンク、共通 Markdown の自動生成、規約本文の機械コピー
