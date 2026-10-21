# ベータ適用とリリース判断資料

`0e3fe7c` をprimaryの `codex/global-rules-beta` へ適用した。mainは未変更。
macOS＋Colimaの継続利用により、ガイダンスの必要性はユーザーが確認済み。内容の整理と配置は未決。
承認済み配布本文に合わせて監視baselineを更新した。mainへのリリースは別途ユーザーが判断する。

## 今回の結果

| 項目 | 結果 |
|---|---|
| ベータ適用 | primaryを `bc4b866` / `codex/global-rules-detox-phase-6-live` から `0e3fe7ca2d35a080ad53aa40edff0c5440913484` / `codex/global-rules-beta` へ切替。切替前後clean。元branchを保持 |
| 適用内容 | global配布物は前適用版と同一。template・契約・検査・記録を含む承認済み最終版へ進めた。既存コピー先へのコピーは行わない |
| template比較 | 全12関係解消、通常検査を親側でも再実行してexit 0。最終版は担当チャットでユーザー承認済み |
| macOS・Colima固有ガイダンス | 必要性はユーザー確認済み。項目ごとの保護の重複・具体手順の受皿は未決。[検討準備](colima-guidance-review-plan.md)を保存。規約本文は現状維持 |
| baseline | `policy/global-footprint-baseline.json` を既存スクリプトで再生成。tokenizer、測定対象、閾値は変更しない |
| main | `577f63db577e2a19528090a65d01898dd3e6f8e1` のまま。merge・push・公開は未実施 |

今回のbaselineと追加記録は `codex/beta-release-preparation` に保存する。primaryは指定どおり `0e3fe7c` を維持し、この準備差分を自動適用しない。ベータから戻す必要がある場合はcleanを再確認し、保持した元branchへ切り替える。外部コピーや手動設定の変更は今回行っていない。

## 検討前の判断訂正

`806d396` で記録した「条件付き保護を維持・旧レシピ廃止・具体移管不要」という結論は、ユーザーの検討依頼を先取りしたものとして撤回する。同commitで追加した運用規約も削除する。これらを後続調査の採用済み前提にはしない。

ベータ適用とbaseline更新は維持する。Colimaガイダンスの扱いは検討結果を受けて決め、その判断後にmainへのリリースを検討する。

## 監視baselineの更新

ユーザーの今回の更新指示に基づく。フェーズ1の固定基準値と過去の比較結果を保持し、今後の増減を検出する監視基準だけを採用版へ進める。

| 対象 | 旧tokens | 新tokens | 差分 |
|---|---:|---:|---:|
| core | 1,170 | 1,040 | -130 |
| topics | 22,429 | 9,648 | -12,781 |
| entrypoints | 1,707 | 695 | -1,012 |
| 全体 | 25,306 | 11,383 | -13,923 |

全体は33→26ファイル、1,182→315行。tokenizerは `gpt-5` のまま。削除7ファイルと本文短縮は承認済みデトックスの結果であり、実行時の負荷削減率は示さない。

## 検証とリリース判断

- 適用前の `0e3fe7c` でフラグなし `scripts/check-all.sh` はexit 0。global本文が前適用版と同一であることをGit差分で確認。
- baseline・判断記録の保存後もフラグなし `scripts/check-all.sh` はexit 0。baseline全項目と再計測値の完全一致、配布本文・閾値・フェーズ1固定基準値の不変、primaryの `0e3fe7c` / clean、main refの不変を確認した。
- 未確認の効果は従来どおり保持する。旧版対照、因果的な負担削減、全保護の動的到達、全ツールの安定性、Appの実動作は今回のbaseline更新で証明されない。
- リリース対象候補は、この準備branchの最終commit。Colimaガイダンスの検討は未了。ベータ適用とbaseline更新はmainへのmerge許可ではなく、mainへのmergeとpushは今回実行しない。
