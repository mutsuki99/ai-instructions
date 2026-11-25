# ADR index

このディレクトリは、ai-instructions 自身の設計判断を保存する意思決定記録層です。
現行仕様・手順の正本は `core.md` / `topics/` / `entrypoints/` / `local/` / `policy/` /
`scripts/` に置き、ADR だけを読まないと現状が分からない状態にしません。

## Status

| Status | 意味 |
|---|---|
| Proposed | 提案中。実装前 |
| Accepted | 採用済み。`Reflected in` で反映先を追跡 |
| Superseded | 後続 ADR に全部または一部を置換された |
| Rejected | 検討したが不採用 |

古い設計文書に Status が明記されていない場合、実装コミットが確認できるものは本索引で
`Accepted (implemented)` と分類する。履歴文書の本文は遡及編集せず、状態の正本を本表へ集約する。

## Decisions

| Date | Decision | Status | Note |
|---|---|---|---|
| 2026-04-02 | [designer-prompt 改善](2026-04-02-designer-prompt-improvement-design.md) | Accepted (implemented) | `eec956a` ほか |
| 2026-04-02 | [削除テストへのコード規模チェック統合](2026-04-02-code-size-gate-design.md) | Accepted (implemented) | `8f426ce`, `d8cf8a8` |
| 2026-04-07 | [generating-project-docs 改修](2026-04-07-generating-project-docs-improvement-design.md) | Accepted (implemented) | `beba0dc` ほか |
| 2026-04-07 | [generating-project-docs 品質安定化](2026-04-07-stabilize-generating-project-docs-design.md) | Accepted (implemented) | `90c79fd` ほか |
| 2026-05-19 | [core.md 常駐肥大対策](2026-05-19-core-md-footprint-reduction-design.md) | Accepted; partially superseded | 常駐分類・詳細導線の旧提案の一部を [2026-10-29 ADR](2026-10-29-global-rules-detox.md) が置換 |
| 2026-05-19 | [review/doc-lifecycle SSOT 整理](2026-05-19-review-doc-lifecycle-ssot-design.md) | Accepted; partially superseded | 専用scope判定Topicへの分割提案など一部を [2026-10-29 ADR](2026-10-29-global-rules-detox.md) が置換 |
| 2026-05-19 | [safety.md 入力ノイズ整理](2026-05-19-safety-md-english-section-design.md) | Accepted | 実装済み |
| 2026-05-20 | [aggregate_limits 再構成](2026-05-20-aggregate-limits-restructure-design.md) | Accepted; partially superseded | セット定義を今回再評価 |
| 2026-05-20 | [core.md トークン予算](2026-05-20-core-md-token-budget-design.md) | Accepted; partially superseded | 閾値は維持、本文を追加縮約 |
| 2026-05-20 | [Superpowers optional 化](2026-05-20-superpowers-optional-design.md) | Accepted; partially superseded | 固定出力先の global default を撤回 |
| 2026-05-20 | [entrypoint / ツール非依存条項整理](2026-05-20-tool-neutral-conventions-design.md) | Accepted; partially superseded | 能力ベース fallback を強化 |
| 2026-07-20 | [project-template モノリポジトリ取り込み](2026-07-20-project-template-monorepo-import.md) | Accepted; partially superseded | コンポーネントの配置を [同梱 ADR](2026-11-25-project-template-skill-bundle.md) が置換 |
| 2026-07-20 | [グローバルルール再設計](2026-07-20-global-rules-refactoring-design.md) | Accepted; partially superseded | 完全Snapshot・Tier/成果物別読込の一部を [2026-10-29 ADR](2026-10-29-global-rules-detox.md) が置換 |
| 2026-07-23 | [cross-scope 規約レビューの意味契約](2026-07-23-cross-scope-rule-review-design.md) | Accepted | global/template の意味境界を定期レビュー |
| 2026-07-23 | [generating-project-docs の template 規約評価](2026-07-23-generating-project-docs-template-adoption.md) | Accepted; partially superseded | 導入経路を [同梱 ADR](2026-11-25-project-template-skill-bundle.md) が拡張 |
| 2026-07-31 | [ポーリング/監視 arming 前のシグナル有効性チェック](2026-07-31-monitoring-signal-precheck-design.md) | Accepted | 実装済み |
| 2026-08-13 | [日時のタイムゾーン明示の必須化](2026-08-13-timezone-explicitness-design.md) | Accepted | 実装済み |
| 2026-10-28 | [global / project-template 同期保守の変更点追跡](2026-10-28-template-sync-maintenance.md) | Accepted | 単位1の管理運用と単位2〜4の3領域へのtemplate反映を追記 |
| 2026-10-29 | [グローバルルールのデトックスと限定評価](2026-10-29-global-rules-detox.md) | Accepted | 保護を維持した一律義務の整理、静的比較、評価限界を記録 |
| 2026-11-25 | [project-template のスキル同梱](2026-11-25-project-template-skill-bundle.md) | Accepted | 推奨配置・移行・一式配備・再評価 |

## Maintenance

- 新規 ADR には Status、Context、Decision、Consequences、`Reflected in` を含める。
- 方針を置換するときは旧 ADR を削除せず、本表と新 ADR に supersede 関係を記録する。
- ADR 採用後は同じ変更系列で正本へ反映し、`./scripts/check-all.sh` を実行する。
- 一時レビュー結果は `.superpowers/reviews/` に置き、ADR から必須参照しない。
