# global / project-template 同期保守の実装結果

承認計画 `43baf59` に基づき、同期管理と記録選別・仕様検証・レビューの共有原則を実装した。
既存の契約・全文digestを維持し、コピー先向けの配置・profile・手法例・重大度尺度を分離した。
ユーザーの指示でbetaへマージ済み（`75a77ad`）。マージ後の通常検査も成功。main・公開・既存コピー先の更新は未実施。
[マージ後確認と残タスク](template-beta-merge-status.md)を現在状態の記録とし、以下の実装時検査・停止点は当時の履歴として保持する。

## 対象と変更

ユーザーの「OK. 承認します。」を計画の実装承認として受領し、固定beta `0f40942138ba47bb18f42df902d0bc091ee64e59` から専用worktree・branch `codex/template-sync-maintenance` を作成した。承認計画は `43baf597c6bf50e02420cf8bac730ba89e5a016d` の `docs/scratchpad/template-sync-maintenance-plan.md` を参照した。計画branchの履歴をbetaへ取り込まず、実装起点を分離している。

| 単位 | 変更したこと | 保存・確認 |
|---|---|---|
| 同期管理 | 比較基準と実差分から契約・反対側・登録要否を確認し、既存Git履歴/判断記録で追跡する導線。新台帳やschemaは追加しない | `a0f3e16`、通常レビュー・通常検査成功 |
| 記録選別 | 目的・許可・必要性に沿う保存/commit選別を共有へ。分類だけで必要な記録を排除せず、一律commit・終了時削除を求めない | `0fa45fc`、通常意味レビュー・35回帰・通常検査成功 |
| 仕様・検証 | 深さを意味・影響・リスクに合わせる原則を共有へ。安定IDとRed→Green→Refactorは選べる手法例。再現回帰・期待結果・未検証開示を維持 | `90b6d0c`、通常意味レビュー・通常検査成功 |
| レビュー | 深度・観点・報告を目的・実影響・完了条件で選ぶ原則を共有へ。独立視点/実測/配線追跡・尺度・summaryは初期例とする | 今回の提出差分。最終検査・独立レビュー結果は下記 |

正本は `policy/checks.json` の既存relationship契約。対応表は人向けの関係説明を維持する。doc-lifecycleに `project-template/template/docs/README.md` と `project-template/template/docs/scratch/README.md` を追加し、既存coverageに含めた。checker本体、CLI、JSON schema、全文hash方式は変更していない。

3層分類、配置・参照禁則、採用内容の正本反映、秘匿、品質順位、local指示の探索、依存保護、Gitの既定とtemplateのTests方針欄の差、as-builtの証拠段階・途中状態の評価、人向け重大度表は維持した。理由と反映先は [ADR](../adr/2026-10-28-template-sync-maintenance.md) にまとめた。

## 検証

- 計画時の基準と実装用起点は同じ固定beta。global本文・App entrypoint・footprint baseline/閾値は起点版から変更していない。
- 単位2では既知の7文書をテスト側に固定し、登録・coverageの脱落と、登録脱落後にdigestを更新して隠す誤設定を確認する回帰を追加。現行設定での先行失敗と更新後35/35成功を実装担当が確認した。全文ログは保存していないため、先行失敗は担当tool実行の確認記録であり、最終回帰の再実行結果と区別する。
- 各単位でsnapshotの未確認集合を確認し、通常意味レビュー後に判断・理由・両scope digestを更新。意味の変更がない波及では反対側を不要に編集せず、変更不要と記録した。digest更新だけで意味一致を主張していない。
- 単位1〜3のflagなし通常検査はexit 0。template回帰は単位1で34/34、単位2以後35/35、footprint回帰10/10。
- global footprintにはbeta由来の既知WARN（全体+6行/+171 tokens）がある。今回のtemplateをglobal計数へ加えず、baseline・閾値は更新していない。

単位4の区切り通常検査もexit 0（35/35・10/10）。その後、独立レビューの軽微な所見に従いconventions索引の2行を現在の説明へ揃えた。更新後snapshotは12関係・errors/pending 0、全digest一致。影響した関係の判断を変更ごとに記録し、未変更の意味を再同期したとは扱わない。

最新templateを一時コピーし、既存checkerのsymlink/Markdownリンク検査でerror 0を確認した。25 Markdownパス（symlinkを含む）、dotfile2件、`CLAUDE.md → AGENTS.md` が保持され、コピー先からglobal/local/policyへの実行時依存は追加していない。

| 代表経路の静的確認 | 確認結果と所在 |
|---|---|
| global固有変更 | 関係契約のglobal_only/template_onlyで、agent固有詳細をtemplate本文へ反映不要と判断できる。管理手順と既存判断記録に接続 |
| doc共有変更 | 契約・coverageに7文書を登録し、追加2案内と登録脱落回帰が対応 |
| 明示保存する引継ぎ／単発メモ | docs索引・documentationの案内から共有scratchと個人scratchを目的で選べ、一律保存/削除要求にしない |
| 誤記／bugfix・契約変更 | development・spec案内から誤記の軽量確認と、再現回帰・新しい期待結果の検証を区別 |
| 軽微／重要レビュー | reviewで必要観点を選び、重大度表と実装・merge・deploy・実観測の証拠段階を区別 |

別Solの統合独立レビューは必須修正なし。通常レビューの所見だった重大度付与の必須文は任意の初期尺度へ修正し、確認済みの意味に合わせて判断理由・digestを記録した。索引更新と結果事実の限定再確認も必須修正なし。保存直前のflagなし通常検査はexit 0（template回帰35/35、footprint回帰10/10）、最終snapshotは12関係・errors/pending 0で全digest一致。契約の共有境界を変更したのは3件、変更の波及に伴いreview記録を更新したのは10関係。global本文・App指示・baseline/閾値・checker本体・beta/main refの不変も確認した。検査・レビューは実装者と分離し、ログは一時領域へ残した。

## 限界と停止点

今回確認するのは配布元の本文・意味契約・登録・検査と少数の静的経路。全profile/全ツールの動的遵守、作業時間・再確認回数の改善、既存コピー先への適用・そこでの成功は未確認。登録外の新しい共有意味は機械的に全発見するものではなく、変更点に基づく確認を引き続き必要とする。

結果受入後もbeta/mainへの適用・merge・公開は別許可。
