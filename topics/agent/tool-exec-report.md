# ツール実行時の影響報告

> 本ファイルの全節は `[invariant]` 扱い（報告形式規約）。

## 目的
AI がツール実行の許可を求める際に、ユーザーが安全性を判断できる情報を
構造化して提示する。数値スコアではなく **事実ベース** の報告とし、
最終判断はユーザーに委ねる。

## 適用範囲
- **すべてのツール実行**（Bash、MCP ツール、ファイル操作等）のうち、
  **書き込み・削除・外部通信**を伴うもの
- 特に `aws` / `gh` / `curl` / `docker` 等のリモート操作
  （MCP 経由の `call_aws`、GitHub MCP の `create_pull_request` 等も含む）
- ファイル削除・上書き操作
- **破壊的 Git 操作**（未マージブランチの強制削除 `git branch -D`、
  `git reset --hard`、`git push --force` 等）
- 依存追加（`security-deps.md` の承認フローと併用）

### 対象外
- `prefix-rules.md` 記載の参照系コマンド（`git status`, `aws describe-*`,
  `gh pr view` 等の read-only 操作）
- ローカル読み取り専用のファイル操作（Read / Glob / Grep）
- MCP ツールのうち参照のみのもの（`find_symbol`, `list_dir`,
  `issue_read`, `search` 等）

## 共通報告項目

許可を求める際、以下を日本語で簡潔に提示する。

| 項目 | 内容 |
|------|------|
| **操作種別** | 参照 / 書き込み / 削除 / 実行 |
| **影響範囲** | ローカルのみ / リモート（対象を明記） |
| **認証情報** | 使用する profile / token / なし |
| **不可逆性** | 取り消し可能 / 不可逆（理由を補足） |
| **外部送信** | データが外部に送られるか（送信先を明記） |

## aws コマンド追加項目

| 項目 | 内容 |
|------|------|
| **サービス/操作** | 例: `s3 cp`, `iam create-role`, `lambda update-function-code` |
| **対象リソース** | ARN またはリソース名 |
| **プロファイル** | `--profile` の値（省略時はデフォルト） |
| **リージョン** | `--region` の値 |
| **課金影響** | なし / 軽微 / 要確認（リソース作成・データ転送等） |
| **IAM 権限** | 必要な主要アクション（例: `s3:PutObject`） |

## gh コマンド追加項目

| 項目 | 内容 |
|------|------|
| **操作** | 例: `pr create`, `issue comment`, `release create` |
| **リポジトリ** | owner/repo |
| **公開範囲** | public / private |
| **対外的影響** | 他ユーザーへの通知有無・公開コンテンツの変更有無 |

## 報告例

### aws 書き込みコマンド
```
aws s3 cp ./backup.sql s3://my-bucket/backup.sql --profile prod --region ap-northeast-1

操作種別:   書き込み（S3 オブジェクト作成）
影響範囲:   リモート（s3://my-bucket/backup.sql）
認証情報:   profile=prod
不可逆性:   上書き（既存オブジェクトがあれば置換、バージョニング有効なら復元可）
外部送信:   ローカルファイル → S3（AWS 内）
課金影響:   軽微（PUT リクエスト + ストレージ）
IAM 権限:   s3:PutObject
```

### gh 書き込みコマンド
```
gh pr create --title "fix: ..." --base main

操作種別:   書き込み（PR 作成）
影響範囲:   リモート（owner/repo）
認証情報:   gh auth 済みトークン
不可逆性:   取り消し可能（PR クローズ）
外部送信:   コミット差分・タイトル・本文 → GitHub
公開範囲:   public（リポジトリの公開設定に準ずる）
対外的影響: ウォッチャーに通知あり
```

### curl / 外部通信
```
curl -X POST https://api.example.com/webhook -d '{"event":"deploy"}'

操作種別:   実行（外部 API 呼び出し）
影響範囲:   リモート（api.example.com）
認証情報:   なし（ヘッダーに token 等が含まれる場合は明記）
不可逆性:   不可逆（送信済みリクエストは取り消し不可）
外部送信:   JSON ペイロード → api.example.com
```

## 運用上の注意
- **リスクを数値（%）で表現しない。** 正確な定量評価は不可能であり、
  誤った安心感を与える。
- 判断材料として事実を提示し、推測を混ぜない。
  不明な項目がある場合は「不明（理由）」と明記する。
- 既存の承認フロー（`topics/git/write-operations.md`, `topics/ops/security-deps.md`）と
  矛盾しない。それらのフローにこの報告を追加で付与する形とする。
