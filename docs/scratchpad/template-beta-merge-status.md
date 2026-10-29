# テンプレート実装のbetaマージと残タスク

ユーザー指示により、評価済み実装 `a3f6afb` をbetaへマージした（`75a77ad`）。
マージ後の通常検査は成功し、今回の実装・統合に必須残件はない。
mainへのリリースと公開、既存のglobal baseline差分の扱いは別判断として残す。

## 反映と確認

| 項目 | 結果 |
|---|---|
| 対象 | `codex/template-sync-maintenance` / `a3f6afbc9639c469cff7fb8cdbfc3bca1d4eb7c2` |
| 反映先 | primaryの `codex/global-rules-beta`。直前版 `0f40942` から `75a77ad0fddf0713183b5b7c6387a820d76106db` へ `--no-ff` マージ |
| 内容の同一性 | マージ後のtemplate・policy・scripts・localは評価済み実装と一致。global本文・baselineはマージ前から不変 |
| 通常検査 | 実装版の直前検査、primaryでのマージ後検査ともフラグなし `scripts/check-all.sh` exit 0。template回帰35/35、footprint回帰10/10 |
| 意味関係 | snapshotは `status=ok`、12関係、errors=0・review_pending=0。許容flagは使用せず |
| 作業状態 | マージ直後のprimaryはclean。mainは `577f63d` のまま。push・公開・既存コピー先更新は行わない |

新規Solの[最終評価](template-beta-final-assessment.md)はマージ可・必須修正0件。ユーザーの今回の指示を結果受入とbetaマージ許可として実施した。マージ後の検査ログは `<redacted-local-path>`、snapshotは `<redacted-local-path>`。

この反映記録と最終評価文書もbetaへ含める。記録commitは実装本文・baselineを変更しない。担当・評価ブランチの削除は行わない。

## 残タスクと未確認の区別

| 区分 | 状況・必要な判断 |
|---|---|
| 今回の必須残件 | なし。実装、独立評価、beta反映、マージ後確認を完了 |
| baseline差分 | 既存のGit規約改修に由来する全体+171 tokens/+6行のWARN。現状11,666 tokens、baseline11,495。今回のtemplate変更によるglobal増加ではない。更新するかは別の明示指示を待つ |
| mainへのリリース・公開 | 未実施。betaでの採用をmainへのmerge・push許可に広げない |
| 既存コピー先への更新 | 未実施・対象外。必要な場合に対象と更新範囲を決める |
| 実運用での効果 | 作業時間、全profile・全ツールの動的遵守、既存コピー先での成功は未確認。今回の完了条件ではなく、追加試験を自動で義務化しない |

template本文量は20,636→21,500 tokens（+4.2%）。今回得たのは一律義務の比例化であり、本文量の削減ではない。グローバル規約のデトックス成果と混同しない。
