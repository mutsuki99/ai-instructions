# コマンド prefix 正規化（エージェント実行規約）

> 本ファイルの全節は `[invariant]` 扱い（コマンド形式規約）。

## スコープ
- このトピックは、**AI エージェントが実行コマンドを組み立てる方法**のみを定義する。
- 許可可否の判断や `default.rules` の保守運用（ヒューマンサイド）は対象外とする。

## 基本方針
- コマンド先頭は「実行ファイル + サブコマンド」の固定 prefix を維持する。
- branch 名、profile 名、リージョン、ARN、日時、query 文字列などの可変値を prefix 部に含めない。
- `"/bin/zsh -lc ..."` のラップで実行しない。
- `|` / `&&` / `;` / `$(...)` を含む複合コマンドは常用せず、必要時は 1 コマンドずつ分割する。

## AWS CLI の書式
- AWS CLI は次の書式を標準とする:
  - `aws <service> <operation> ... --profile <profile> --region <region>`
- `AWS_PROFILE=... AWS_REGION=... aws ...` のような先頭環境変数形式は使わない。
- `--profile` と `--region` は `service` / `operation` の後ろに置き、コマンド先頭を固定する。

## 参照系操作の例
- `git`: `status` / `diff` / `log` / `show` / `branch --show-current` / `branch --merged` / `remote -v`
- `gh`: `pr view` / `pr checks` / `run view` / `issue view`
- `aws`: `get-*` / `list-*` / `describe-*` 系オペレーション
