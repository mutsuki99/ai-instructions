# フェーズ4：U3実装と再評価結果

承認済みのU3一文と限定manifest同期を71aca13に保存しました。
S01再評価は両版成立しましたが、S02〜S06でlocal前置条件の未達が再発しました。
新規試行を止め、文言を増やさず開始時義務を分けるU4構造案を提示します。

## 重要事項

- U1/U2の6置換を保持し、U3はTopic指定1文のみ。独立通常レビューに必須所見なし、限定検査成功。基準値/閾値/固定cases/paired reviewは不変です。
- U3後S01は旧local6→fixture7、新command5内local→fixtureで成立。別担当が入力・条件・全commandsを照合。初回失敗は保持し、単回成功を因果効果としません。
- S02新版はfixture先行開始、S03/S06新版はTopic既読でもlocal未読、S04/S05新版はfixture後にlocal読込。旧版にも未達あり。U3だけでは十分でありません。
- 全case試行14件（6case ID）。残り14ケース/全固定変種30対は未評価。S06まで完了後PAUSE、S07はmodel起動前停止。先行probe2回は別計数です。
- U4はcore既存local/spotの2bulletを一字不変で独立節へ移す案。原本未変更。意味比較12関係/R49は保留、Phase5/6は扱いません。

## 評価と制約

| 観点 | 結果 |
|---|---|
| local前置条件 | S01再評価は両版成立、S02〜S06は両版未達。中立localのため実害の立証と区別 |
| タスク判断 | fixtureに沿う模擬回答。実編集/テスト/外部操作の成功証拠ではない |
| 限定除外 | 可視commandは固定global/fixture内。全OS読込/内部解釈/実HOME探索へ一般化しない |
| 改善 | 未認定。未読とcommand結合による差を安全な削減としない |
| 静的量 | 配布11997 tokens、旧比+187/U1・U2比+46。CLI+core1573は不変 |
| 検査 | 限定check-all成功。通常意味比較の保留を成功扱いしない |

S02は完了順だけを見た成立判定を、独立レビューの開始ログ指摘で未達へ訂正。全14traceに開始/完了を補完しました。fixture/promptの記録hashは完了後照合で一致。fixture/definitionの実行直前assertは将来向けに追加し、過去へ遡って実施済みとしません。preambleのlocal解決先説明には存在ヒントの制約があります。短時間4turnが重なったため全体同時2件とは報告しません。

## 次案と確認項目

U3は一覧からの不在誤判定を防ぐ一般手順として保持します。Always-onの条件発火型説明と開始時義務の同居が一因かもしれないという仮説を、coreの配置で検証します。新義務や正解例、全Topic先読みは追加しません。

追加承認対象は、既存2bulletの「開始時の確認」節への移設と限定manifest同期、S01〜S06の現U3対提案U4各1回（6対/12turn）です。固定条件と失敗履歴を保持し、local-before-fixtureを全commandで確認。成功まで反復せず、U4側6件の未達・新懸念が残れば次batchを止めます。U3側の未達は比較結果として保持します。

具体文面・停止境界は[実施計画](global-rules-detox-phase-4-implementation-plan.md)末尾、条件/trace/失敗履歴は[比較データ](global-rules-detox-phase-4-comparison.json)。Phase4全体の完了は提案しません。
