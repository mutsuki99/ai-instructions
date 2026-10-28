# global / project-template 同期保守の変更点追跡

- **Status**: Accepted
- **Date**: 2026-10-28

## Context

登録済みrelationshipのcontractは平常時の意味境界を、reviewは変更単位の判断を記録し、digestは対象ファイルの変更を検知する。digestは意味確認の証明ではない。変更単位から対応先を選び、必要に応じて登録対象の追加・移動・削除を判断する運用を明確にする。

## Decision

1. 対応関係と判断記録の正本は既存のpolicy/checks.jsonとし、新しい台帳・必須欄・schemaは設けない。
2. 変更差分を起点に、関係する登録済み契約と反対側の対象を確認する。追加・移動・削除等で未登録対象が見つかった場合は、relationshipとcoverageの変更要否を判断する。全関係・全templateの毎回再点検は要求しない。
3. 反対側の編集は一律必須にせず、既存のsynchronized / no_change_needed / intentional_differenceで理由を記録する。
4. rationaleには変更差分の意味と判断根拠を残し、比較基準・対象差分は既存のGit履歴または作業記録から辿れるようにする。digest更新は意味レビューの代替にしない。
5. relationshipの対象変更は必要なglob、coverage、回帰確認に反映し、同じIDの対応表を更新する。

## Consequences

- 変更影響の追跡は既存のGit差分・commitとrelationshipの判断記録を使い、別の記録体系へ重複させない。
- 機械検査は登録済み対象の変更・coverageを検出するが、未登録の意味関係や自然言語上の同期は人が確認する。
- 本ADRは同期保守の管理運用と、記録選別・仕様/検証・レビューの3領域で共有する原則とtemplate初期値の境界を扱う。main/betaへの適用済みを示すものではない。

## Why These Principles Are Shared

記録の保存判断、仕様・検証の比例性、レビューの深度と報告は、ツールやコピー先の構成にかかわらず誤った一律義務を避け、必要な判断を行うため共通原則として共有する。一方、3層分類と配置、profile別の仕様・検証例、重大度尺度や確認観点・報告形式の例は、templateが調整可能な初期値として保持する。

- **記録選別**: 明示保存・再開に必要な記録を分類だけで除外せず、作成だけで保存・commit・削除を一律に要求しない。反映先: project-template/template/AGENTS.md、project-template/template/docs/conventions/documentation.md、project-template/template/docs/README.md、project-template/template/docs/scratch/README.md。
- **仕様・検証**: 深さを意味・影響・リスクに合わせ、必要な期待結果・追跡・回帰確認・未検証開示を共有する。反映先: project-template/template/AGENTS.md、project-template/template/docs/conventions/development.md、project-template/template/docs/spec/README.md。
- **レビュー**: 深度・観点・報告内容を目的・実影響・完了条件に合わせる。独立レビュー・実測・配線追跡、重大度尺度・summaryは初期例として残す。反映先: project-template/template/AGENTS.md、project-template/template/docs/conventions/review.md、project-template/template/docs/conventions/git.md §6。

## Reflected In

- local/repo-maintenance.md — cross-scope確認手順
- project-template/docs/rule-overlap-map.md — 人向けの変更確認導線と3領域の共有/初期値の境界
- project-template/template/AGENTS.md — 記録選別、比例的な仕様/検証、レビューの常駐要約
- project-template/template/docs/conventions/documentation.md — 記録選別の詳細
- project-template/template/docs/README.md — 文書分類と配置案内
- project-template/template/docs/scratch/README.md — scratchの記録選別
- project-template/template/docs/conventions/development.md — 仕様・検証の比例性
- project-template/template/docs/spec/README.md — 仕様・検証案内
- project-template/template/docs/conventions/review.md — レビュー観点例、重大度尺度、報告例
- project-template/template/docs/conventions/git.md §6 — PRの確認・報告案内
- policy/checks.json — 3領域の共有契約とtemplate固有初期値
- docs/adr/README.md — 本ADRの索引
