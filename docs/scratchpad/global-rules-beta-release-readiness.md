# ベータ適用とリリース判断資料

`0e3fe7c` をprimaryの `codex/global-rules-beta` へ適用した。mainは未変更。
macOS・Colimaガイダンス整理は担当branchで実装・最終承認済み。準備branchへの取り込みとベータへの適用は未実施。
承認済み配布本文に合わせて監視baselineを更新した。mainへのリリースは別途ユーザーが判断する。

## 今回の結果

| 項目 | 結果 |
|---|---|
| ベータ適用 | primaryを `bc4b866` / `codex/global-rules-detox-phase-6-live` から `0e3fe7ca2d35a080ad53aa40edff0c5440913484` / `codex/global-rules-beta` へ切替。切替前後clean。元branchを保持 |
| 適用内容 | global配布物は前適用版と同一。template・契約・検査・記録を含む承認済み最終版へ進めた。既存コピー先へのコピーは行わない |
| template比較 | 全12関係解消、通常検査を親側でも再実行してexit 0。最終版は担当チャットでユーザー承認済み |
| macOS・Colima固有ガイダンス | 担当branch `codex/colima-guidance-reorganization` / `4d2454d` で実装・最終承認済み。既存global Topicが受皿、本repo保守者が管理。親側への取り込み・ベータ適用は未実施 |
| baseline | `policy/global-footprint-baseline.json` を既存スクリプトで再生成。tokenizer、測定対象、閾値は変更しない |
| main | `577f63db577e2a19528090a65d01898dd3e6f8e1` のまま。merge・push・公開は未実施 |

今回のbaselineと追加記録は `codex/beta-release-preparation` に保存する。primaryは指定どおり `0e3fe7c` を維持し、この準備差分を自動適用しない。ベータから戻す必要がある場合はcleanを再確認し、保持した元branchへ切り替える。外部コピーや手動設定の変更は今回行っていない。

## 検討前の判断訂正

`806d396` で記録した「条件付き保護を維持・旧レシピ廃止・具体移管不要」という結論は、ユーザーの検討依頼を先取りしたものとして撤回する。同commitで追加した運用規約も削除する。これらを後続調査の採用済み前提にはしない。

その後のユーザー承認を経て、担当branchで既存global Topicを維持する具体案を実装した。これは先取り判断の追認ではなく、再検討・具体案承認を経た別の決定である。ベータ適用とbaseline更新は維持し、mainへのリリースは未判断。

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
- リリース対象候補は、この準備branchの最終commit。Colimaガイダンスの検討・実装は別branchで完了しており、この準備branchには未取り込み。ベータ適用とbaseline更新はmainへのmerge許可ではなく、mainへのmergeとpushは今回実行しない。

## Colimaガイダンスの親側確認

- 担当最終版：`4d2454dbac09dfe0f816deec84df64b53eb0e17c`、実装版：`6b412062a7eb5f00cbb63c2aa0e54c48efce4267`。担当checkoutはclean。子チャットで具体案・最終結果のユーザー承認と親への送信成功を確認した。
- 起点 `bb4589e` との差分はTopicと `docs/scratchpad/colima-guidance-findings.md` の2件。終了commitは記録のみで、実装版から配布本文は不変。policy・閾値・baseline・core・entrypoints・template・検査実装も起点から不変。
- 内容：症状別に必要な版・profile・socket・mount確認と公式資料への経路を明確化。変更前の許可・必要性・副作用、最小権限・限定共有を維持し、固定UID・socket・監視除外・touch等の旧レシピは復元しない。
- 配置：既存 `topics/env/macos-colima.md` を共通オンデマンド入口として維持。core→Topic→一般安全規約・公式資料の経路を利用し、本repo保守者が管理。既存導線とpolicy登録を使い、関連cross-scope登録がないため他文書の同期は不要と判断した。
- 担当記録にはLuna通常レビューと別Sol最終確認で必須残件なし。親は今回、新たな独立レビューや実環境動作確認を実施したとは扱わない。
- 親側でも担当最終版のフラグなし `scripts/check-all.sh` を再実行しexit 0。topics/allの+112 tokensを示す既知のfootprint WARN 2件だけを確認した。
- 担当成果物は `4d2454d:docs/scratchpad/colima-guidance-findings.md`。成果物内の「親報告未送信」はcommit時点の記録で、その後の子チャット送信成功と親の受領を確認済み。

残るリリース前の判断は、担当成果の準備branchへの取り込み、+112 tokensのbaseline差分の扱い、ベータ更新、mainへのmerge。いずれも今回の確認・記録だけでは実行しない。担当版の総量は11,495 tokens（現baseline 11,383）、topicsは9,760（同9,648）。baselineは維持する。

個別projectの構成・移管先・保守担当、実環境動作は未確認。今回の採用結果は共通Topicの整理であり、projectへの移管完了や実環境動作を主張しない。これらを担当タスクの必須残件へ自動転記しない。
