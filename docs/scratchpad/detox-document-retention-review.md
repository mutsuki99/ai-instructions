# デトックス作業文書の永続化・整理案

永続化すべき情報はある。グローバル規約の採択理由と検証限界をADR 1件に再構成し、既存の運用説明を必要箇所だけ整える。
スクラッチ37件と関連ignore資料は、必要情報の反映・確認後に現行treeから除く案を推奨する。原文の移動・丸ごと保存はしない。
今回は精査と扱いの提案のみ。恒久文書の作成、資料の移動・削除、primary側の書換えは行わない。

## 永続化する情報と置き場所

| 情報 | 現状と必要性 | 整理先・残す内容 |
|---|---|---|
| 常駐と必要時参照の境界 | 現本文には反映済みだが、なぜ固定成果物・段階承認・全Topic先読みを緩和したかが主にscratchにある | `docs/adr/<採択日>-global-rules-detox.md`。守る結果と固定手段を分け、影響に応じる判断を採った理由・採らなかった案・反映先を書く。規約全文や旧ID表を再掲しない |
| 維持した保護と義務の整理 | 日本語優先、範囲・許可・秘密・回帰・状態復元等はcore/Topicに反映済み | 同ADRの採用範囲・結果へ要約。新しい恒久チェックリストや第二の規約正本は作らない |
| 静的な削減結果と比較方法 | フェーズ別の数字と後続Git/Colima改修の数字が混在。baselineは増減監視用で、歴史的実績とは役割が違う | 同ADRの検証節。比較元・比較先commit、対象glob、tokenizer、ファイル単位加算を示す最小の比較表。旧短縮実験の異なる母集団を混ぜない |
| 動的評価の失敗・限界 | フェーズ4〜6の制約付き受入を「全面的な効果実証」と誤認するおそれがある | 同ADRの検証節。有限範囲での受入、評価不能、範囲外read試行、実作業1件の観察、因果的な時間/負荷改善・全保護到達は未確認と明記。未消化試行を新たな宿題にしない |
| templateとの意味境界・反映判断 | 現policy/対応表と `2026-10-28-template-sync-maintenance.md` に採択理由がある | 既存ADRを正本として参照。新ADRではglobal-onlyのままにしないこと等の関係だけ示し、12関係の履歴・digest・全文比較は転記しない |
| Colimaの内容と受皿 | 既存global Topicへ実装済み。本repo保守者が管理し、症状別に公式資料へ進む形を採用 | 新ADRの個別scope判断として短く記録。別ADRや固定レシピ集は作らず、現在のTopicを正本とする |
| 監視セットの説明 | policyは標準セット＋doc-lifecycleだが、local文書に「review summary」を加える説明が残る | `local/global-rule-monitoring.md` の説明を実際のセット定義に合わせる。集合・閾値・baselineは変更しない |
| 適用・リリース状態 | beta適用済み、main未リリース。古いbranch名や「未反映」が各記録に残る | 新ADRの「確認時点の適用範囲」に固定版と未実施を一度だけ記録。現在branchの確認はGitを使い、別の恒久進捗台帳は増やさない |

新ADRの役割は採択理由・影響・検証範囲の保存であり、手順書や全フェーズの再現資料ではない。先行の閾値導出案は採用せず削除済みで、本整理から復活させない。

## 既存ADRとの関係

旧ADRは削除・本文の遡及改変をせず、`docs/adr/README.md` の状態と新ADRからの関係で旧方針の適用範囲を明確にする。

| 既存ADR | 必要な整理 |
|---|---|
| `2026-07-20-global-rules-refactoring-design.md` | 完全Snapshot、Tier/成果物別Topic等は現行と異なる。新ADRで変更範囲を示し、索引を部分的に置換済みへ更新 |
| `2026-05-19-review-doc-lifecycle-ssot-design.md` | 専用scope判定Topicの分割などが現在の配置と異なる。旧分割を復活させないよう置換範囲を明示 |
| `2026-05-19-core-md-footprint-reduction-design.md` | 常駐側での分類・旧詳細導線等を現行の根拠と混同させない。現在との関係を索引で整理 |
| `2026-10-28-template-sync-maintenance.md` | 採択したtemplate反映理由が既にある。重複する新規ADRは不要 |

## コミット済みscratch：37件・約1.69MB

対象は基準版 `2956ad1` の `docs/scratchpad/`。primaryと本worktreeの37ファイルは全てバイト一致した。件数は本精査書を含まない。調査中に、既存のREADME・AGENTS・local・policy・scripts・ADR・template・skillsからこれらのscratchへの直接パス参照は検出されなかった。実際の削除時には新しい恒久文書の参照も含めて再確認する。

| 群 | 件数 | 内容を読んで採る情報／原本の扱い |
|---|---:|---|
| 計画・担当入口 | 15 | 作業は完了。採択理由は結果側と照合して新ADRへ整理。旧承認待ち・起動指示・モデル割当・手順全文は現行treeに残さない |
| 調査・実装・最終評価 | 10 | globalの採択理由・検証限界を抽出。templateの採択理由は既存ADRで足りる。最終値と未確認を残した後、原本を現行treeから除く |
| 基準値・case・比較JSON | 7 | 計数方式・確定値・評価不能等の結論を抽出。大きな試行台帳や固定case群を恒久fixtureへ昇格させない。既存commitに履歴を残す |
| 統合状況・適用・整理記録 | 5 | beta適用とmain未リリース等の必要な事実だけ新ADRへ。都度のHEAD一覧や削除ブランチ一覧を永久に保守しない |

### 37件の対応一覧

すべて `docs/scratchpad/` 配下。以下の「反映後削除」は、そのまま別ディレクトリへ移動することを意味しない。

| ファイル | 提案する扱い |
|---|---|
| `global-rules-detox-phase-1-research-plan.md` | 調査手順は役目終了。反映後削除 |
| `global-rules-detox-phase-1-findings.md` | 守る結果と固定手段の区別を新ADRへ。原本削除 |
| `global-rules-detox-phase-1-baseline.json` | 比較方法・基準commit・主要値を新ADRへ。原本はGit履歴のみ |
| `global-rules-detox-phase-2-plan.md` | 手順は役目終了。反映後削除 |
| `global-rules-detox-phase-2-findings.md` | 単純化・廃止・条件付き維持の理由を新ADRへ。旧ID別台帳は残さない |
| `global-rules-detox-phase-3-plan.md` | 反映後削除 |
| `global-rules-detox-phase-3-implementation-plan.md` | 反映後削除 |
| `global-rules-detox-phase-3-orchestrator.md` | 担当指示は役目終了。削除 |
| `global-rules-detox-phase-3-findings.md` | 実際の採用内容・維持した保護を新ADRへ。原本削除 |
| `global-rules-detox-phase-3-comparison.json` | 静的測定の方法と結論を新ADRへ。原本はGit履歴のみ |
| `global-rules-detox-phase-4-plan.md` | 反映後削除 |
| `global-rules-detox-phase-4-implementation-plan.md` | 反映後削除 |
| `global-rules-detox-phase-4-findings.md` | 採否、評価不能、範囲外read試行、因果的改善未認定を新ADRへ。原本削除 |
| `global-rules-detox-phase-4-cases.json` | 恒久test化しない。原本はGit履歴のみ |
| `global-rules-detox-phase-4-comparison.json` | 最終受入と失敗・未確認を抽出し、原本はGit履歴のみ |
| `global-rules-detox-phase-5-plan.md` | 反映後削除 |
| `global-rules-detox-phase-5-implementation-plan.md` | 反映後削除 |
| `global-rules-detox-phase-5-findings.md` | core境界の理由と動的評価不能を新ADRへ。提案全文は転記しない |
| `global-rules-detox-phase-5-comparison.json` | 最終採否・実応答0を抽出し、原本はGit履歴のみ |
| `global-rules-detox-phase-6-plan.md` | 反映後削除 |
| `global-rules-detox-phase-6-implementation-plan.md` | 反映後削除 |
| `global-rules-detox-phase-6-findings.md` | 実作業1件・観測の限界・受入範囲を新ADRへ。再起動コマンド等は転記しない |
| `global-rules-detox-phase-6-comparison.json` | 適用と観測の事実を抽出し、原本はGit履歴のみ |
| `global-rules-detox-phases.md` | 計画を最終到達点へ読み替えず、新ADRに結果・限界を整理して削除 |
| `colima-guidance-review-plan.md` | 反映後削除 |
| `colima-guidance-orchestrator.md` | 担当指示は役目終了。削除 |
| `colima-guidance-findings.md` | 条件付き共通入口を維持する理由だけ新ADRへ。全文は既存Topicが正本 |
| `template-semantic-reconciliation-plan.md` | 反映後削除 |
| `template-semantic-reconciliation-orchestrator.md` | 担当指示は役目終了。削除 |
| `template-semantic-reconciliation-findings.md` | 意図的なscope差と保留解消の事実を要約。現在の境界はpolicy・対応表へ委ねる |
| `template-semantic-reconciliation-comparison.json` | 履歴比較はGitのみ。現在の契約・判断・digestを二重管理しない |
| `template-sync-maintenance-results.md` | 採択理由は既存ADR、検査と適用事実は新ADRの検証節へ。反映後削除 |
| `template-beta-final-assessment.md` | 必須所見0・本文量増加・未確認の効果を要約後削除。別の恒久レビュー台帳にしない |
| `template-beta-merge-status.md` | beta統合とbaseline更新、main未リリースを確認時点の事実として残し削除 |
| `global-rules-beta-release-readiness.md` | 古い状態や数値を正本にせず、最終の適用範囲・比較値へ整理後削除 |
| `worktree-branch-inventory.md` | 過去の個別一覧は不要。現状はGitで確認できるため削除 |
| `worktree-branch-cleanup-result.md` | 整理作業は完了。恒久仕様・別ADRは不要。Git履歴のみ |

## ignore対象の精査

「現在の作業で読む必要がない」と「Gitから全内容を復元できる」は別の判断である。未コミット資料はGit履歴にあると仮定しない。

| 場所・資料 | 数量 | 価値と扱いの提案 |
|---|---:|---|
| 本worktreeの `tmp/template-sync-maintenance-handoff-20261029/approved-plan.md` | 1 | 現行ADR・結果記録と照合済みの承認計画コピー。採用理由を既存ADRが担っており、恒久転記は不要。整理完了後の削除候補 |
| 同フォルダのREADME・handoff | 2 | 状態補正と引継ぎ用。採用内容・適用状況を整理した後は不要 |
| 同フォルダの最終checkログ・snapshot | 2 | 最終検査は再実行済み。必要な版・結果・限界だけ要約し、原ログ/JSONを恒久保存しない |
| primaryの `tmp/global-rules-compression/` 直下 | 15通常ファイル | 旧短縮の計画・計測・case・manifest・ログ等。後続デトックスの結果と混ぜない。現行の採用理由を追加する独自情報は確認せず、作業資料として削除候補 |
| 同 `merged-worktree-records/` | 38通常ファイル | 旧短縮の要件・設計・結果・意味レビュー・応答・patch・検査ログ。短縮実装 `43fe363` とmain統合 `47d8be5` は現beta履歴にある。現行方針は後続で再構成済み。旧検証の完全再現を恒久要件とせず、削除候補 |
| 同 `measurement-snapshot/` | 145通常ファイル＋symlink 4 | 134ファイルは到達可能なGit blobと一致。11は同一blobを検出できず、うち2つはpyc。残る9つは中間のcore/Topic/policy等。完全に再生成可能とは扱わない。旧実験の再現価値のみで、現行運用の正本ではない |
| 同 `interpretation-after-snapshot/` | 143通常ファイル＋symlink 2 | 141ファイルはGit blobと一致、policy 2ファイルは一致未検出。上記と同様、旧実験の完全再現を要しない前提で削除候補 |
| 同 `uv-cache/` | 6通常ファイル | 実験用cache等。永続化する情報なし |

関連ignore資料は合計352通常ファイル（本worktree5＋primary旧短縮347）、約2.37MB。旧snapshot内の未一致判定は調査時の全到達可能Git objectとのバイト照合であり、全く同じ情報が他の形で存在しないことまで証明しない。採否に必要な結果・設計本文、主要JSONの構造、確定受入・限界を読み合わせたが、347件すべての全文章・全応答を逐語的に再レビューしたものではない。

**推奨は旧短縮実験の完全再現資料を永久化しないこと。** この案でignore資料を削除すると、Git未一致の中間版や当時の応答を含む完全再現性は失う。現行の採用判断・本文・検証限界を保存することとは分けて、削除時の承認対象に含める。

primaryの `tmp/codex/rules/default.rules`、旧 `.superpowers/specs/2026-04-22-review-rules-design.md`、個人設定・venv・別worktreeは別作業・非公開設定として今回の削除候補に含めない。`.DS_Store`等のOS metadataも恒久情報ではないが、まとめて他作業領域を削除する許可にはしない。

## 整理を実行する場合の順序と受入条件

1. 本案の情報選別と、旧実験の完全再現資料を残さない方針をユーザーが確認する。
2. 新ADRを採択理由・反映先・比較方法・検証限界中心に執筆し、既存ADR索引とlocal監視説明を必要最小限で整合させる。global本文・template本文・policy・測定上限は変更しない。
3. 新ADRはフェーズ1〜6の「当初目標」と「承認された有限範囲」を区別し、A05の失敗、Phase5の評価不能、Phase6の単一観察、template本文量増を落とさない。古いID群・提案全文・再開コマンドは持ち込まない。
4. 内容が単なる転記や第二の正本になっていないか、失敗・未確認を消していないか、古いADRと現行の関係が読めるかを確認する。恒久文書からscratchやignore資料へ必須依存を作らず、根拠は固定commit＋当時のpathとして示す。
5. 反映内容の確認後、承認された37件と関連ignore資料だけを除く。本精査書も完了後は削除対象とし、整理のための一時台帳を新たに残し続けない。既存ADRは削除しない。
6. 通常のフラグなし `scripts/check-all.sh`、差分・参照切れ・公開情報の確認を行う。結果を提出し、betaへの反映、mainへのリリース、pushへ許可を自動拡張しない。

## 検証根拠と調査範囲

基準は本worktree/betaの `2956ad1`、mainは `577f63d`。計画・findingsの結論/採否/制約、比較JSONの確定受入と測定構造、既存ADR/索引、現行Topic・監視設定、ignore側の要件・設計・結果・引継ぎ、snapshot/Git blobを照合した。現在の配布本文や動的遵守を新たに総合評価する調査ではない。

今後の永続化では、main 25,306→基準beta 11,666 tokensという同じ対象集合の比較と、別の母集団を使った旧短縮の33,767→25,154を混ぜない。core 1,170→1,040、template本文20,636→21,500も、それぞれ適用対象と版を付けて示す。静的削減から実行時間や完全遵守を推定しない。

本案を採用するまでは原資料を維持する。この調査での変更は本精査書の保存のみ。
