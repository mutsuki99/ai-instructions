# ベータ適用とリリース判断資料

`0e3fe7c` をprimaryの `codex/global-rules-beta` へ適用した。mainは未変更。
R49は条件付き保護を維持し、旧固定レシピは廃止。実環境の具体手順は採用projectが管理する。
承認済み配布本文に合わせて監視baselineを更新した。mainへのリリースは別途ユーザーが判断する。

## 今回の結果

| 項目 | 結果 |
|---|---|
| ベータ適用 | primaryを `bc4b866` / `codex/global-rules-detox-phase-6-live` から `0e3fe7ca2d35a080ad53aa40edff0c5440913484` / `codex/global-rules-beta` へ切替。切替前後clean。元branchを保持 |
| 適用内容 | global配布物は前適用版と同一。template・契約・検査・記録を含む承認済み最終版へ進めた。既存コピー先へのコピーは行わない |
| template比較 | 全12関係解消、通常検査を親側でも再実行してexit 0。最終版は担当チャットでユーザー承認済み |
| R49 | 現行Topicを維持。固定設定の移管作業は不要と確定。判断は `local/repo-maintenance.md` の「環境固有ガイダンスの責務」を正本に保存 |
| baseline | `policy/global-footprint-baseline.json` を既存スクリプトで再生成。tokenizer、測定対象、閾値は変更しない |
| main | `577f63db577e2a19528090a65d01898dd3e6f8e1` のまま。merge・push・公開は未実施 |

今回のbaselineと追加記録は `codex/beta-release-preparation` に保存する。primaryは指定どおり `0e3fe7c` を維持し、この準備差分を自動適用しない。ベータから戻す必要がある場合はcleanを再確認し、保持した元branchへ切り替える。外部コピーや手動設定の変更は今回行っていない。

## R49の判断根拠

対象は旧 `topics/env/macos-colima.md`（`d6a4ac9`）と現行版、フェーズ2のR49行、フェーズ3の未移管記録、現行core/safety/deploy、repoの環境構成と運用文書。

| 内容 | 必要性と受皿 |
|---|---|
| 実採用・版の確認、最小権限、一時socket共有、許可の確認 | 現行Topicに残す。一般安全規約だけではsocket共有時の注意が明示されないため、該当環境で読む短い補足として扱う |
| UID/GID、socket path、chown、監視除外、touchの固定レシピ | 採用環境・問題・有効性の根拠がなく、汎用の現行手順としては不要。Git履歴を保持し、新たな常用文書へ転記しない |
| 将来必要になる具体設定 | 実際にColimaを採用するprojectの環境文書・Runbookが受皿。本repoに実行構成がなく、今移すべき現行レシピもないため、具体ファイルへの移管は不要。他projectへの移管済みとは主張しない |

| 検討した案 | 却下理由 |
|---|---|
| 旧レシピを本repoのlocalへ丸ごと移す | 実行構成も利用根拠もなく、未検証手順を別の場所に残すだけになる |
| 現行Topicを削除する | socket共有と権限変更の短い注意まで失う。今回、削除を必要とする負荷の根拠はない |

この判断は配置と責務の確定であり、Colimaの技術的有効性検証ではない。Colima/Dockerの起動・設定変更や他projectの探索は行わない。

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
- リリース対象候補は、この準備branchの最終commit。ベータ適用・準備完了はmainへのmerge許可ではなく、mainへのmergeとpushは今回実行しない。
