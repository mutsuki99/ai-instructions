# ツール実行時の影響報告

> 全節 `[invariant]`。許可要求では事実を日本語で示し、最終判断をユーザーへ委ねる。

## 適用範囲
Bash/MCP/ファイル操作等の書き込み・削除・外部通信が対象。リモート操作（aws/gh/curl/dockerやMCP）、上書き、破壊的Git（branch -D、reset --hard、push --force等）、依存追加を含む。

`topics/git/prefix-rules.md` の参照系、Read/Glob/Grep、参照だけのMCPは対象外。これは許可要求時の追加報告であり、Git/依存等の承認フローを置換しない。

## 共通報告項目
| 項目 | 示す事実 |
|---|---|
| 操作種別 | 参照 / 書き込み / 削除 / 実行 |
| 影響範囲 | ローカル / リモート、対象 |
| 認証情報 | profile / token / なし |
| 不可逆性 | 取消可能 / 不可逆と理由 |
| 外部送信 | 有無と送信先 |

awsはサービス/操作、対象ARN/リソース、profile（省略時default）、region、課金影響（なし/軽微/要確認）、主要IAM権限も示す。ghは操作、owner/repo、公開範囲、通知/公開内容への対外影響も示す。

例: `aws s3 cp ./backup.sql s3://example-bucket/backup.sql --profile <profile> --region <region>` なら「S3書込、対象bucket/key、使用profile、既存上書き（versioningで復元可否）、S3への送信、PUT/保存課金、s3:PutObject」を確認済み事実で報告する。`gh pr create` なら「PR作成、repo/公開範囲、認証、closeで取消、本文/diffをGitHub送信、通知」を示す。curl等も操作・対象・認証・不可逆性・送信を同様に記録する。

リスクを数値/百分率で表現しない。推測は混ぜず、不明は理由付きで明示する。依存追加は `topics/ops/security-deps.md`、Gitは `topics/git/write-operations.md` と併用する。

## ユーザーへの選択・判断要求
利用可能な構造化質問UIを優先する（Claude Code: AskUserQuestion、Codex CLI/App: 同等機能）。二択/少数選択は自由文で曖昧にせず、「任せる」等の承認待ちも選択肢で扱うと追跡しやすい。想定外の自由入力経路（Other相当）は常に残す。UIがなければ番号付き選択肢を示し番号で回答できるようにする。
