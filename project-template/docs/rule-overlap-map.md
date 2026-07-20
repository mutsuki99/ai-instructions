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
| Git ブランチ・コミット | `topics/git/` | `template/docs/conventions/git.md` | template は導入用の簡略規約 | 安全要件と推奨事項を分類 |
| SDD / TDD | `topics/dev/sdd.md` / `topics/dev/tdd.md` | `template/docs/conventions/development.md` | template は軽量運用を許容 | 最小共通要件を抽出 |
| 3 層ドキュメント分類 | `topics/dev/doc-lifecycle.md` | `template/docs/conventions/documentation.md` | template は具体的な配置を定義 | 用語と層間移送だけ同期候補 |
| レビュー | `topics/dev/review.md` | `template/docs/conventions/review.md` | template は多層レビューの簡略版 | 重大度・完了条件の対応を整理 |
| 依存検疫・サプライチェーン | `topics/ops/security-deps.md` | `template/docs/conventions/security.md` / `supply-chain/` | template はエコシステム別手順を含む | 検疫時間などの drift 検出を検討 |

## 今回行わないこと

- 規約本文の統廃合
- template からグローバル規約へのリンク追加
- 共通 Markdown の自動生成
- グローバル規約の意味変更
