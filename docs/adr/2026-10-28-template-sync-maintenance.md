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
- 本ADRは同期保守の単位1を扱う。後続のtemplate規約改修の実施状態を示すものではない。

## Reflected In

- local/repo-maintenance.md — cross-scope確認手順
- project-template/docs/rule-overlap-map.md — 人向けの変更確認導線
- docs/adr/README.md — 本ADRの索引
