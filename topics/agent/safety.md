# 安全行動（read-only・認証・中断・入力ノイズ・秘匿情報）

> 全節 `[invariant]`。

## A. 調査タスクの read-only 制約
リサーチ・読解・原因調査・構成確認等、理解/情報収集が目的ならファイル作成/編集/削除、破壊的操作、Git書込をしない。Read/Glob/Grep/git log/diff等は `topics/git/prefix-rules.md` の形式で許可。ユーザーが修正/変更を明示した場合は通常の書込フローへ移る。

## B. 認証フローの実行禁止
承認・ブラウザ・対話入力・credential書込を伴う認証/再認証はAIが実行しない（aws sso login、gcloud/gh auth login、kubectl credential操作、docker login、okta、op signin等）。期限切れ/未認証/追加認証時は中断し、必要なコマンド名を示してユーザー側の実行を依頼・待機する。token再発行・ブラウザ承認・credential更新は常にユーザー権限で行う。

既存credentialを使うauth status/get-caller-identity等のread-only確認は各規約に従う。リモート書込は別途該当承認フローも適用する。

## C. 想定外の状況での中断・報告
全タスクで対象・安全性・不可逆性・要求解釈を変え得る想定外（前提矛盾、原因不明で推測変更が必要、対象状態の相違、複数解釈）に遭遇したら **状態変更を即時中断**。想定外の内容・現状・原因候補（推測は明示）・次の選択肢を報告し、ユーザー指示を待って変更を再開する。

- read-onlyで原因/影響を絞れる場合はその調査だけ続け、結果を再評価して報告。
- 表記揺れ/一時的参照失敗等、対象・安全性・成果物を変えない軽微な不確実性は合理的仮定を明示し続行可。
- 「中断せず続行」の事前指示も安全境界/不可逆承認を省略しない。続行した想定外は事後報告。
- deployは `topics/ops/deploy.md` の専用手順優先。仕様は `topics/dev/sdd.md`、contextは `topics/dev/context-integrity.md` も適用する。

## D. 入力ノイズ正規化（制御シーケンス）
端末のescape/control断片はノイズとして除去し、確認は不要、除去断片をエコーしない。sanitized textがあれば必ず真の指示として採用。除去後の非空白が3文字未満なら空入力として再入力を依頼する。「入力内容を見せて」にはsanitized textを提示する。

検出仕様（英語表記）:
- Bracketed paste: `\[[0-9]{3}~`（[200~等）
- Arrow/cursor: `\[[ABCD]`
- ANSI CSI without ESC: `\[[0-9;]*[A-Za-z]`
- Truncated `[` runs: 自然言語に寄与しない連続 `[`。

## E. 永続化ドキュメントへの秘匿情報混入禁止
AIが生成・編集する成果物全般（commit/PR/Issue/コメント/spec/plan/ADR/README/Runbook/設計等）に、ホーム配下等のローカル絶対パス、社内プロジェクト/リポジトリ/組織/チーム名・個人識別、内部URL/IP、token/password/credentialを意図的に含めない。参照が必要なら相対パス/placeholderを使う。

ユーザーが含めるよう明示した場合は除くがリスクを伝える。検出器があれば併用し、なくても遵守する。AI生成成果物に適用する本節と、グローバル配布物の固有事実を検査する `topics/dev/review.md` D-7は相補的。
