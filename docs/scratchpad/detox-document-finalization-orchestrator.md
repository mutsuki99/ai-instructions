# デトックス資料の永続化・一時資料整理：担当チャット用入口

ユーザーは[精査・整理案](detox-document-retention-review.md)を承認し、別worktreeで実施・commitまで進めるよう指示した。
ゴールは、必要情報を適切な恒久文書へ再構成し、対象範囲に非永続化の情報を残さないこと。ignore扱いのcache等は対象外。
成果のmergeはユーザー承認待ち。今回、beta・mainへの取り込みは行わない。

## 起点と役割

起動時に本書を含む親branchの最終commitを指定し、専用worktreeと `codex/detox-document-finalization` で開始する。同名既存branchは上書きしない。親checkoutやprimaryの追跡ファイル・refは変更しない。

適用指示の後に本書と精査書を読む。精査書にある「案」「移動・削除未許可」という状態は今回の直接承認で更新済み。再度計画承認待ちで止まらず、承認範囲の執筆・照合・削除・検査・commitまで進める。新たな恒久方針や対象外変更が必要な場合だけ範囲を返す。

オーケストレーターはSol Middle（`gpt-6.1-sol` / `medium`）。素材調査・執筆・参照確認・検査はLuna High（`gpt-6-luna` / `high`）へ一依頼一役割で委譲し、実装者とレビュー担当を分ける。最後は別Sol Middleが独立評価する。同種ミスが修正後に再発した単位だけSolへ切り替える。全文ログや全過去チャットを読まず、必要箇所・版・返却条件だけ渡す。

## 実施内容

1. 起動版・statusを確認し、承認済み37件の一覧と実在資料を照合する。本精査書と本書を含め、起動時のscratchは39件の見込み。未知の追加資料やタスク外変更は黙って巻き込まない。
2. 採択理由・維持した保護・静的比較方法と結果・失敗/評価不能/未確認・beta適用範囲を、`docs/adr/<採択日>-global-rules-detox.md` 1件へ再構成する。規約全文・旧ID台帳・モデル割当・再開コマンドを転記しない。templateの採択理由は既存ADRを参照し、重複ADRを作らない。
3. `docs/adr/README.md` の旧方針との部分的置換関係と、`local/global-rule-monitoring.md` の現policyに合わない説明を必要最小限だけ更新する。旧ADR本文、global/template本文、policy・checker・baseline・閾値は変更しない。
4. 永続情報が十分で第二の正本になっていないかを別担当が確認した後、専用worktreeの承認済みscratch原本と一時資料を除去する。本書と精査書も役目終了後に削除し、新しいscratchの成果物・整理台帳・完了報告ファイルを増やさない。
5. 下記の元ignore資料も、必要情報の確認後に非cache部分を整理する。資料を別のignore領域へ丸ごと移すだけで完了としない。
6. 通常検査・独立レビュー・残存確認を終え、必要な恒久文書の変更と追跡文書の削除を目的単位でcommitする。最終HEAD・clean、残した恒久文書、削除件数とcache例外、検査・未確認をチャットで報告し、merge承認待ちで止まる。

## 元ignore資料の実対象と許可境界

今回のユーザー指示は、承認案の原資料整理を含む。専用worktreeでは元ignore資料を継承しないため、次の2箇所をread-onlyで確認してから、必要情報反映後に対象の一時資料だけを削除する。起動指示で渡す入力manifestでファイル集合とhashを固定する。元資料削除前に再確認し、固定後に増えた未知ファイルは自動削除しない。終了時はこの入力manifestも削除する。

- 親worktree：`<親worktree><redacted-local-path>` の5ファイル。
- primary：`<primary><redacted-local-path>` の旧計画・結果・patch・ログ・manifest・case・snapshot等。調査時は347通常ファイルとsnapshot内symlink 6件。

上記2箇所の非cache一時資料への限定操作は、今回の承認に基づくcleanup対象であり、別checkoutの追跡本文や設定を編集する許可ではない。ツールで追加権限が必要なら、対象・副作用を示して許可された操作だけを実行する。自動承認拒否などで実行不能なら、その範囲を未完と明示し、全面完了と報告しない。

`uv-cache/`、`__pycache__/`、`*.pyc`等のcacheとOS metadataは保持する。snapshot内symlinkはリンク自体だけを対象にし、リンク先へ再帰しない。`tmp/codex/rules/default.rules`、旧 `.superpowers/` の別作業仕様、venv、個人設定、他worktree、OS全体の `/tmp` は一括削除しない。

ignore資料の完全再現性を失う点は承認済み整理案に含まれる。特に旧snapshotのGit未一致中間版を、Gitから全復元できると説明しない。必要なのは現行の採択理由・確定結果・検証限界であり、旧実験の全再実行は今回の要件ではない。

## 完了条件と検証

- 恒久文書からscratchやignore原本への必須リンクがなく、根拠は固定commit＋当時のpathで追える。新ADRと索引・運用説明だけで意思決定を理解できる。
- Phase4の範囲外read試行・評価不能、Phase5の実応答0、Phase6の実作業1件と因果的改善未認定、template本文量増を落とさない。古い目標を達成済みへ読み替えない。
- 成果branchの現行treeには承認済みscratch原本・本書・精査書・新たな非永続化成果物が残らない。自分で作成した対象repo内の一時メモ・ログ・集計も最後に整理する。cacheは除外。
- 元ignore資料2箇所も非cache対象が残っていないことを確認する。cache等が残る場合は理由と対象を示す。新worktreeだけ空にして元資料を残した状態を完了にしない。
- マージ前のbeta・親worktreeの追跡済みscratchは旧treeのまま保持する。そこまで先に消すと未承認mergeと同等の変更になるため、成果branchでの削除と区別する。Git履歴の書換え・gcは行わない。
- 区切りとcommit直前にフラグなし `scripts/check-all.sh`、公開情報・差分・参照切れを確認。既存runtimeは `UV_NO_CACHE=1 UV_NO_SYNC=1 UV_OFFLINE=1 UV_PROJECT_ENVIRONMENT=~/.ai-instructions/.venv PYTHONDONTWRITEBYTECODE=1 ./scripts/check-all.sh`。依存取得は禁止。

最終レポートは冒頭3行以内の結論、恒久化・削除・保持の短い表、検査・残件を先に示す。全文資料を人間の必読にしない。大きな新しい恒久レポートを追加せず、結果報告はチャットとcommitへ残す。

終了時には起動時に許可された固定親 `<redacted-session-id>`（local）へ、最終HEAD・branch・clean、恒久文書、削除/保持範囲、検査・独立レビュー・未完、merge未実施を端的に報告し、送信成否を確認する。送信不能なら転送用要約を最終回答へ残す。beta/main merge、push・公開、追加のbranch/worktree削除は許可に含めない。
