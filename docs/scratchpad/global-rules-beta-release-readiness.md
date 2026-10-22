# ベータ適用とリリース判断資料

Colima担当最終版 `4d2454d` を準備branchへ取り込み、承認済み本文に合わせてbaselineを更新した。
総量は11,495 tokens、coreは1,040 tokens。mainは変更しない。
ベータ反映済み。primaryの本文・baseline一致とcleanを確認した。mainは引き続き未マージ。

## 現在の版と採用内容

| 項目 | 状態 |
|---|---|
| 準備branch | `codex/beta-release-preparation`。Colima担当最終版 `4d2454dbac09dfe0f816deec84df64b53eb0e17c` を取り込み |
| ベータ | `codex/global-rules-beta` へ統合commit `1a2b1dd18d800004eeffff07275bfcf7f900567b` を適用済み。本記録commitは同じ本文・baselineを持つ後続版 |
| main | `577f63db577e2a19528090a65d01898dd3e6f8e1` のまま。merge・push・公開は未実施 |
| template比較 | 全12関係を解消済み。Colima変更は登録関係に影響せず、paired digests等は変更しない |
| Colima配置 | 既存 `topics/env/macos-colima.md` を共通オンデマンド入口として維持。本repo保守者が管理し、core→Topic→一般安全規約・公式資料へ到達 |
| Colima内容 | 症状に応じた版・profile・socket・mount確認と公式資料への経路を明確化。許可・必要性・副作用、最小権限・限定共有を維持。旧固定レシピは復元しない |

ガイダンスの必要性はユーザー確認済み。`806d396` の先取り判断は撤回し、再検討・具体案承認・実装・最終承認を経た担当成果を採用した。[担当成果](colima-guidance-findings.md)に判断と承認本文を保存している。

## 監視baselineとmain比較

前回baselineの11,383 tokensに対し、Colima本文が112 tokens増加。ユーザーが差分を確認し更新を指示したため、既存の更新スクリプトで再生成した。tokenizerは `gpt-5`、対象集合と閾値・フェーズ1固定基準値は維持する。

| 対象 | main tokens | 更新後baseline | main比削減率 |
|---|---:|---:|---:|
| core | 1,170 | 1,040 | 11.1% |
| topics | 22,429 | 9,760 | 56.5% |
| entrypoints | 1,707 | 695 | 59.3% |
| 全体 | 25,306 | 11,495 | 54.6% |

全体は33→26ファイル、1,182→315行。同じ計数方式の配布本文量比較であり、実行時の負荷削減率ではない。

## 検証と適用記録

- 担当版は具体案・最終結果をユーザー承認済み。担当checkoutはcleanで、終了報告も受領済み。終了commitは記録のみで、実装版 `6b41206` から配布本文は不変。
- 親側で担当最終版の通常検査exit 0、当時はbaseline差分+112 tokensのWARN 2件。担当記録にはLuna通常レビュー・別Sol最終確認で必須残件なし。親は独立レビューをやり直していない。
- 統合版のフラグなし通常検査はexit 0。primaryをfast-forwardし、担当承認本文との完全一致、再計測値とbaseline全項目の一致、clean、main ref不変を確認した。

取り消す必要がある場合は、作業差分を再確認した上で、適用前の `0e3fe7c` から別branchを作り切り替えられる。既存履歴や他worktreeをreset・削除しない。

個別projectの構成・移管先・保守担当、Colima実環境での動作は未確認。今回のベータ反映はグローバル規約ファイルの更新であり、Colima/Dockerの起動・設定変更、他projectへのコピーは行わない。

因果的な負担削減、全保護の動的到達、全ツールの安定性、Appの実動作は未確認。これらや個別環境の未確認を、自動的に追加試験の義務へ変えない。mainへのリリースとpushは別途の判断・許可が必要。
