# サプライチェーン規約（エコシステム別）

本ディレクトリは [`../security.md`](../security.md) の**原則**を、エコシステムごとの
**具体的なコマンド・設定**に落とし込んだもの。原則の意図は `security.md` を正本とし、
本ディレクトリはその実務手順を担う。

> **使わないエコシステムのファイルは削除してよい。** 例えば Ruby を使わないプロジェクトは
> `ruby.md` を削除する。プロジェクトで実際に使う言語・基盤のファイルだけを残す。

## ファイル一覧

| ファイル | 対象 |
| --- | --- |
| [node.md](node.md) | npm（yarn / pnpm の対応も注記） |
| [python.md](python.md) | uv / pip / pipenv / PyPI |
| [ruby.md](ruby.md) | Bundler / RubyGems |
| [github-actions.md](github-actions.md) | GitHub Actions ワークフロー |
| [docker.md](docker.md) | Dockerfile / compose.yml |

## 統一チェックリスト（各ファイル共通の観点）

各エコシステムファイルは、次の 5 観点を自エコシステムの具体手順で埋める。

| # | 観点 | 意図 |
| --- | --- | --- |
| ① | バージョン固定・ロックファイル | 直接依存を厳密に管理し、ロックファイルをコミットする |
| ② | ハッシュ一致検証 | ロックファイルのハッシュ整合を CI・インストール時に強制する |
| ③ | インストール時の自動実行スクリプト対策 | `postinstall` 等の任意コード実行を既定で無効化する |
| ④ | 検疫期間の実務 | リリース公開時刻を確認し、`<quarantine-hours>` の経過を判定する |
| ⑤ | 脆弱性・改ざん監査 | 既知脆弱性・整合性をチェックする（監査ツールは利用可能なら） |

> **GitHub Actions / Docker は「③ インストール時の自動実行スクリプト」の概念が異なる**ため、
> ③ をプラットフォーム固有の固定対象（Actions は `uses:` の commit SHA 固定、
> Docker は base image の digest 固定）に読み替える。
