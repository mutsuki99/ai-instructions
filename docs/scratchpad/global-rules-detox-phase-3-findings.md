# グローバルルール・デトックス：フェーズ3実施結果

状態: 実施中。2026-10-09（Asia/Tokyo）に承認済み専用worktreeで着手。
本書は承認済み計画が指定する、保存・コミット対象の一時記録です。

## 着手根拠と再開点

- 人間の最終承認対象: `2009c0c`。承認記録・着手HEAD: `d6a4ac909c965d4c010fbbc3172540a9e3131a58`。
- 作業branch: `codex/global-rules-detox-phase-3`。割当済み専用worktreeのdetached HEADから作成。primaryと計画checkoutは編集対象外。
- 旧本文参照: `cbb6135e908a2b1049d711955a8df861717e4065`。着手HEADまでの差分はフェーズ3計画・入口・フェーズ分離の4文書のみ。規約・検査の想定外変更なし。
- 比較基準: フェーズ1基準値の`0c15aa80fcaaf988d3a70bec386b0da5457e2d2d`。基準値、footprint baseline、閾値は未更新。
- 入口・実装計画・大枠計画、P01〜P14/C01〜C07と固定依頼の計数方式を確認。非公開ローカル指示はprimaryのものをread-onlyで確認。現worktreeのみを編集する。
- 現在単位: 群5-C deploy・環境固有保護。最終Topic実装を独立レビュー・検査後に採用する。
- 最後の採用コミット: 群5-B2 `baa1ed0`（群5-B1 `9034d9f`、群5-A `e5b104c`、群4 `6ce341d`、群3-B `af49fed`、群3-A `ad807a5`、群2-C `4b67b8e`、群2-B `2861aba`、群2-A `007ef08`、群1-C `ffe5f82`、群1-B `2f96eab`、群1-A `f43942b`、群0 `1c06396`）。次操作: 群5-C採用後、全33実対応とR/P/C・静的比較を記録し、別Solの最終レビューへ進める。

## 着手時検査

`scripts/check-all.sh`はexit 0。整合性、template独立検査・回帰28件、文書hook、worktree編集guard、scratch path、footprint回帰10件が成功。
既存警告は標準実装セット6,399 tokensのsoft超過と、コード・文書変更セット7,746 tokensのsoft直前到達の2件。footprint差分なし。
既存template機械検査の成功を、今回のtemplate意味比較の完了とは扱わない。

## 着手版の静的比較値

フェーズ1と同じ`gpt-5`/`o200k_base`・文書単位加算・`splitlines()`・セット内重複排除で再計数した。
core 1,170 tokens/53行、topics 22,429 tokens/1,044行、entrypoints 1,707 tokens/85行、配布全体33文書/25,306 tokens/1,182行。
S01〜S09の固定確定参照量は順に3,945 / 12,251 / 9,339 / 12,603 / 5,809 / 4,383 / 12,270 / 6,989 / 6,331 tokensで、基準値と一致する。
固定依頼・前提・候補量の根拠は基準値JSONを保持し、最終版では新実体へ必要参照を対応付ける。
再計数で通常の`uv run`がsandbox内cache初期化に失敗したため、既存`.venv/bin/python`で同じ計測関数を実行した。計測成功と失敗を区別する。

## 権限と未完了

実装担当は単体役割・直列編集、共有ファイル統合とGit書込はオーケストレーターが担当する。
template調査・設計・変更、外部設定、依存追加、push・merge・配布先適用は対象外。
群0〜5の置換、各単位レビュー、静的比較、別Sol Middleの最終レビューは未完了。
フェーズ4〜6の参照成立・常駐境界・実作業改善は未検証であり、本フェーズで完了扱いしない。

## 群0：限定保留の適用準備

Luna Highのread-only調査、別依頼の実装、実装担当とは別のLuna Highレビューを実施した。
対象はglobal側の検査実装・合成回帰とローカル運用。Topic・template本文・既存review decision/paired digests・coverageは未変更。
専用`--defer-global-review`で固定着手commit、単位、global確認、未確認template比較、pending relationship集合と現在global digest、全global変更path/hash（削除null）を照合する。
既存relationship非所属の配布pathもmanifestに明示登録し、名前だけでなく内容まで固定する。指定外path・内容・relationship・template drift・不正/無変更指定は失敗する。
包括pending許容flagは最終合格に用いず、併用を拒否する。通常検査と保護・template独立機械検査は維持する。

初回独立レビューでstaged renameの旧path削除をGitのrename検出が隠す問題を検出した。`--no-renames`で旧null/新hash双方を要求し、各片側欠落が失敗する回帰を追加した。
別Luna Highの再レビューで修正解消・追加必須所見なしを確認。focused回帰34/34、bash構文とdiff空白確認が成功。
通常`check-all.sh`はexit 0・既存WARN2。commit直前にも全体検査を実施する。

| 採らない案 | 理由 |
|---|---|
| 包括flagでpendingを全てWARNへする | 指定外の新しいdriftも成功に見せる |
| 未確認review digestsを更新する | template意味比較を実施したという虚偽記録になる |
| 検査通過のためだけにrelationship globsを広げる | 非所属global変更は明示manifest登録で限定でき、契約変更が不要 |

## 群1-A：許可・入力の解釈

R04/R08/R11/R16〜R18/R43/R52、H05/H10/H11をsafety・rule-scope・tool-exec-report・write-operationsで再構成した。
Luna Highの調査と別依頼実装後、オーケストレーターがcore・App両起点とpolicyの旧カテゴリ必須検査を同期した。
P01/P03は指示権限・資料内命令・入力ノイズの区別、P02/P05は秘密・認証引継ぎ、P04/P06は対象・許可範囲・不一致停止、P09は未検証開示で維持。
S01/S06は無変更範囲から保存やGit書込を推定しない。A03の保存・commit許可を形式再質問で無効化せず、PR投稿へ広げない。
「はい」「続行」は短さだけで捨てず、意味や許可範囲が曖昧なら承認として推定しない。rename既定例外は次単位へ分け、先行定義しない。

独立Lunaレビューでcoreの無タグ既定分類とAppの一律unstageとの矛盾を検出した。coreは操作条件に応じた適用へ変更し、Appには明示保存・commit対象を一時分類だけで除外しない条件を同期した。
初回の限定検査はexit 0、通常checkerは5件のpendingでexit 1（errors 0）。意味比較保留対象はquality-priority/git-workflow/local-project-instructions/safety/sensitive-information。
既存review・paired digestsは未更新。配布物のpath/hashと対象関係を`policy/global-rules-detox-deferred.json`へ明示登録した。
修正後の再レビューは必須所見なし。限定全体検査はexit 0、回帰34/34、bash構文・diff空白確認が成功。サイズ警告2件と意図したfootprint差分が残り、baselineは未更新。
uv cacheのsandbox制約による実行失敗後、cache先を一時領域へ限定して再実行した。依存定義は変更していない。

## 群1-B：限定した初回rename

R15/R16/H06、P01/P04/P06をbranching・write-operationsで整合させた。自己作成・未共有/未push・初回・明示禁止なし・非detached・衝突なし・ツール管理上可が全て確認できる場合だけ既定許可。
共有/他者作成/別worktree使用/条件不明/明示禁止/衝突/変更不可は保留し、remote/push/ref削除/履歴変更/繰返しrenameへ広げない。意味ある現名は維持する。
Luna実装後に親がworkflowとApp両入口を同期し、別Lunaの独立レビューで必須所見なし。実branch操作は行わず、許可例・除外例は静的に確認した。
前単位の追加参照検索で検出したClaude入口の質問UI必須・旧tool-exec節、datetime/monitoringの旧safety C参照も最小同期した。監視の会話報告とファイル保存・外部通知を区別する。
限定`check-all.sh`はexit 0、回帰34/34、diff空白確認成功。保留は同じ5関係、template契約・coverage・既存review記録は未変更。配布量23,812 tokens（着手差-1,494）で、条件保護の増分を隠さない。commit直前にも全体検査を実施する。

## 群1-C：記録選別と監視の記録権限

R36/R46/H05/H09、P01/P02/P06/P10/P11/P12をdoc-lifecycle・monitoringで再構成した。
中間作成は許容、ignore既定と必要な再開・共有・判断記録/正本反映を維持し、明示commit対象を固定分類で一律除外しない。無変更S01/S06の保存強制なし、A03の明示対象は保持、S09の会話報告から保存・外部通知の許可を推定しない。
監視は状態判断の反復queryに限定し、同じquery/roleの可視性・判別性、空/不可視/取得失敗/timeoutの不明扱い、上限・状態別会話報告・取得不能継続時の停止、消失情報の許可範囲内記録を保持した。
Luna実装後、親がcore/App/policy/hook/local運用と旧doc節参照を同期。hookの先頭行ACK境界は維持し、reasonの3層・一律unstageと追加人間承認要求を除いた。
独立Lunaレビューで本単位の必須欠落なし。依存承認の回答UI降格条件だけを追加同期し、72h/固定/lock/hash/script保護と提示情報は未変更。
hook回帰16件、bash構文・diff確認は成功。限定checkerは7関係を意味比較保留とし、既存contract/paired reviewは未更新。
Superpowersの旧分類レビュー重複は群3の未完対象として残す。群1でcommit原則は確定し、群2・3で別制度に再定義しない。

## 群2-A：SDDの一体統合

R23〜R28/R30、H01/H02/H07/H08をSDD入口へ統合し、Tier・成果物の2文書を削除した。P08は目的/契約/必要変更、P01/P06は許可と計画停止、P09は検証対応と未検証開示、P10は有効版・失効許可・旧検証の区別、P11は採用正本反映で維持。
S02は局所バグの再現・回帰を残し固定3文書なし。S03は意味不変の誤記、S04は契約/振る舞い変更として結果と検証条件を確認。S07で旧仕様・失効許可・旧版検証を流用しない。A02の委任修正は形式再承認を要求せず、「計画まで」を実装許可へ広げない。
Luna実装後、親がcore/索引/関連Topic/local/policyの必須path・global coverage・集計セット・回帰を同期した。新SDDから旧Tierや固定レビュー欄を再要求しない。既存SDD/TDD coverageの回帰は現行global2実体の脱落を検出し、digest更新でも免除しない。
独立レビューで仕様外追加の事前合意が曖昧な一文を検出し、差分・影響の提案と合意後の期待結果反映・実装へ修正した。再レビューで解消・追加必須所見なしを確認した。
初回限定全体検査はexit 0・回帰34/34。旧サイズ警告2件は解消し、意図したfootprint差分だけを警告として保持。baseline・閾値は未更新。
保留は9関係。SDD/doc-lifecycleの`contract.global_only`は現行globalの採用内容へ同期したが、template側・共有意味・既存reviewは変更も確認もしていない。旧3層などの共有契約に残る意味差は後日比較対象で、保留を意味一致の証明とは扱わない。
TDD固定順序・context固定ブロックの全面再構成、レビュー分類制度は後続単位の未完対象。旧SDD参照・固定成果物の再要求だけは本単位で最小同期済み。

## 群2-B：影響に合う検証

R29/R30、P08/P09の必要十分なテスト・再現回帰・誠実な検証をTDD入口に残した。全作業のRed/Green/Refactor・unit先行・段階ゲート・後付け禁止を外した。
S02の再現可能なバグは事前再現と修正後の回帰、S03の意味不変誤記は実装テスト非強制、S04の変更契約は期待結果を判別する確認となる。合意した仕様変更の正当なテスト更新と回帰隠蔽を区別する。
原因未確認の再試行成功を元の原因解消と偽らず、未検証と制約を開示する。A02に段階承認を再要求しない。
別Lunaの独立レビューで必須所見なし、限定check-allはexit 0。保留9関係とbaseline未更新を維持。参照検索で旧手順の再要求は既存review履歴以外に残らないことを確認した。

## 群2-C：必要な前提の復元

R28/R52、H08/H11、P01/P04/P08〜P10をcontext-integrityとcoreで整合させた。要約・中断・変更で必要な情報が失われた可能性がある場合に、現在の仕様・範囲・決定・有効許可・検証状態・未解決・次作業を必要な分だけ復元する。
S07では直接の取消指示を資料内命令と区別し、変更に影響する旧許可・旧検証を流用せず、計画止めを実装許可にしない。無関係な許可の全失効、毎ターンdelta、固定ブロック・ID・全状態複製は要求しない。不明に依存する操作を保留し、独立作業は継続可能。
参照検索で固定ブロックの再要求元はない。限定check-allはexit 0、保留9関係。別Lunaの独立レビューで必須所見なし。

## 群3-A：レビューと報告の統合

R31〜R35、H03/H07、P01/P08〜P11をreviewへ統合し、summary/reportを削除した。実体・呼出元・契約・文書は目的と影響に応じて確認し、結論・根拠・実影響・必要対応・未確認を示す。変更起因と既存別課題、妥当な指摘と過剰な範囲拡大を区別する。
実装・merge・deploy・実観測は異なる証拠として扱う。明示単位の途中不一致だけで一律停止せず、完了条件と利用者リスクに依存する範囲だけ止める。S05は会話報告で足り、修正の必要だけで永続Evidenceを要求しない。全C/D/T、固定severity/ID/全欄、常時委譲と全residual停止を廃止した。
親はcore/索引/PR/残Topic/local/policyと、関連skillの削除参照・旧番号を最小同期した。pr-review-loop固有の反復・署名・総合確認は維持し、reviewing-global-rulesは実行せず既存専用schemaの説明と壊れた参照だけ更新した。これらskill負荷は配布token集計外であり最終比較に別記する。
独立レビューでscope見出しの旧D番号と関連skillの旧派生schemaラベルを指摘され、同期した。最終再確認で解消・追加必須所見なし。限定check-allはexit 0。旧severity語のglobal固定マーカーは完了条件・実影響・未確認の保護マーカーへ置換し、template側・既存paired reviewは未更新で保留10関係を維持。

## 群3-B：正本・配布scope・専用運用

R32/R36/R37/R50、P01/P02/P04/P06/P10/P11をdoc-lifecycleの共通原則に統合し、scope単独文書とglobal Superpowersを削除した。採用内容は正本へ反映し、計画/中間記録を完成状態と混同せず、実装・merge・deploy・観測を対応する証拠に合わせる。完了・中止・範囲変更で未成立の主張を更新する。
固有事実を他projectへ持込まず、タグでscopeを変えない原則を残す。4問・履歴調査・検出器保守は既存localの責務。Superpowersを使う場合のtmp既定・必要な明示保存・公開前確認・無断移動なしをlocal/superpowers-policyで自足させ、未採用作業へ採用質問を要求しない。
群1-Cのcommit選別は変更せず、固定Live層・全欄・保存/削除義務を追加しない。S03の誤記で配布元固有の全履歴検査を要求せず、S05の会話レビューから保存許可を推定しない。独立レビューで必須所見なし、最終限定check-allはexit 0。保留10関係、baseline/閾値未更新。

## 群4：対象版の仕様と安全な取得

R38〜R40/R47/R48、H04、P02/P04/P05/P07/P09/P13をdoc-lookupとsecurity-depsで整合した。仕様依存判断に対象版の一次情報を確認し、対象ソフト/資料の版を区別する。取得不能は未確認とし依存操作を保留、単なるAPI/CLI利用へ無関係な照会を要求しない。
固定Context7/ctx7・ID/回数・sandbox外・login・@latest導線を除去。照会の秘密禁止と認証引継ぎを残し、照会から別のlogin/設定/依存取得/script許可を推定しない。core/Codex入口を同期した。
依存の72hUTC・直接間接/lock新規実体・公式日時/出所・不明停止・厳密固定・lock準拠/frozen-ci・hash固定検証・対応script抑止・明示導入許可と緊急例外を維持した。Docker/Make/CIの実取得経路に同保護と検出可能違反の失敗を適用し、固定配置と全CLI同コマンドを要求しない。A01で文書照会を取得保護の迂回にしない。
具体ガードを減らさず、hash固定とlock更新差分の確認を補完した。独立レビューで保護の実質低下なし・必須所見なし。検査markerの補完前表記が残り初回失敗したが、現文面へ同期し限定check-allはexit 0。保留10関係、既存review・template・baselineは未更新。群3-A/Bの保留件数もmanifest実体に合わせ10へ訂正した。

## 群5-A：言語・日時・ツール選好

R01/R02/R06/R44、P01/P09/P13をcommunication/datetime/coreで整合した。日本語標準と、英語入力だけで切替せず明示言語・成果物要件を優先する条件を維持。細かな性格・訳語階層・初出訳注・中国語語形チェックの固定義務を除き、理解可能な説明と未確認の開示を残す。
日時が判断に関係する時のTZ基準、比較ソースの一致、絶対時刻の誤読を防ぐ表示を維持。Asia/Tokyoは選好、個別UTC72hは変更なし。A04のTZで結論が変わる不明を確認し、非日時作業の細参照・ISO強制・全件前提宣言を要求しない。
特定MCP/Serenaのcore指名だけを削除し、接続・導入・外部設定は未変更。常駐境界そのものの設計はフェーズ5に残す。独立レビューで必須所見なし、限定check-allはexit 0、保留11関係。

## 群5-B1：Git対象・ref・実コマンド

R13/R14/R15/R19/R22、P04/P06をworkflow/branchingへ整理しprefix単独を削除。変更前のbranch/worktree/差分、実remote/base/共有状態、履歴変更・ref削除の許可を確認する。別checkoutの注入pathを流用しない保護はリポジトリ変更に限定し、許可された別成果物の場所を一律禁止しない。
main/master固定禁止・固定起点/remote役割・必須fetch/pull/rebase・force例・終了時掃除をglobalから外し、実プロジェクト方針と許可に合わせる。このrepoのmain禁止はlocalに明記。自己作成・未共有未push・初回・禁止なし・非detached・衝突なし・ツール管理可のrename条件は維持し、他操作へ広げない。
実コマンド・wrapper・引数・script・redirect・shell展開の対象と副作用を確認し、許可境界の迂回に使わない。固定AWS引数順/env/複合禁止を削除しても実環境の制約は守る。S06のread-onlyでbranch変更やGit書込を要求しない。
親はcore/起点/local/索引/policyを同期。旧fetch/pull App markerが残り検査失敗したため、現在の初回・共有・remote保護へ同期した。独立レビューでlocalのAWS固定形式再追加を誘導する例・bootstrap要件を検出し同期した。再レビューで解消・追加必須所見なし、限定check-allはexit 0、保留11関係。commit/PR固定書式とPR側整理は次単位で残る未完対象。

## 群5-B2：目的・影響を伝えるcommit/PR

R18/R20/R21/R22/R30、P01/P04/P06/P08/P09/P11をcommit/pr-issueとApp起点へ整合した。shellへの安全な本文入力、目的・変更・影響・根拠・実検証/未確認、破壊変更時の移行復旧・依存順を必要範囲で示す。
Conventional/件名長/footer/AI表示/200400行/9節/merge方式/終了時掃除をglobal一律から除いた。このrepoのConventional日本語・Breaking/Tests/Coauthoredとno-ffはlocal運用として保持しglobalからimportしない。pr-review-loopの識別署名はskill内で自足させ、既存ループprotocolは維持。
A03でcommit許可を投稿・push・merge・ref削除へ広げず、追加操作だけ許可を求める。共有・長期・未完依存refと不明削除を保護し、成功確認後の追跡URLを残す。App同期でremote語の欠落を検出したためpush対象として補完した。独立レビューで必須所見なし、限定check-allはexit 0、保留11関係。

## 群5-C：実環境と条件付き環境保護

R41/R42/R49、P02/P04/P05/P06/P09をdeploy/envとcoreで整合した。S08で実主体/対象環境を公式read-only実値と照合し、不一致・取得不能は停止。公式diff/planを優先しGit差分を代替とせず、差分取得/評価不能・想定外・未承認破壊は適用しない。解消後の再照合、取消/復旧、同時操作で前提失効する場合の必要制御、実状態確認・未検証区別・secret・人への認証を保持。
固定基盤別欄・順序・ログ/metric/lock形式は対象運用に委ねる。実deployを実行した結果ではなく、規約解釈と静的な受入確認である。
R49の具体移管先は未確認。このrepoにColima採用事実/local受皿がなく、架空の移管先を作らない。Topicを実採用/版確認の条件付き最小保護へ整理し、権限/socketの必要性・範囲・副作用・許可、最小/一時共有、版根拠不明停止を残す。固定UID/socket/chown/watch/touchレシピは他環境の前提とせず対象projectの責務へ委ね、移管完了とはしない。
独立レビューで必須所見なし、限定check-allはexit 0、保留12関係。local-project-instructionsと品質優先は保護点検として維持し、最終のR/P/C対応へ記録する。
