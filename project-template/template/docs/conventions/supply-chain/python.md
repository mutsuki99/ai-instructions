# Python（uv / pip / pipenv / PyPI）サプライチェーン手順

[`../security.md`](../security.md) の原則を Python の各ツールで実施する具体手順。
チェックリストの番号は [`README.md`](README.md) の 5 観点に対応する。
プロジェクトで使うツール（uv / pip / pipenv のいずれか）の節だけを残してよい。

## 共通: ④ 検疫期間の実務

- PyPI の公開時刻は JSON API で確認する:
  `https://pypi.org/pypi/<pkg>/json` の `releases["<version>"][].upload_time`（UTC）。
- 採用するバージョンが公開から `<quarantine-hours>` を経過しているか確認する。

## 共通: ③ インストール時の自動実行スクリプト対策

- sdist（ソース配布）は `setup.py` などがインストール時に任意コードを実行しうる。
  **wheel（ビルド済み）を優先**し、`--only-binary :all:` で sdist のビルドを避ける。
- どうしても sdist が必要な場合は、対象パッケージを精査した上で例外扱いにする。

## uv

- ① `uv.lock` をコミットする（依存とハッシュを含む）。
- ② `uv sync --frozen` で lock との厳密一致を要求し、ハッシュを検証する
  （lock を更新させない）。
- ③ wheel を優先し sdist のビルドを避ける。`uv pip` 系は pip と同じ `--only-binary :all:` を使える。
  `uv sync` でのビルド抑止設定はバージョンで異なるため、現行の指定方法を公式ドキュメントで確認する。

## pip

- ①② ハッシュ付き `requirements.txt` を使い、`pip install --require-hashes -r requirements.txt`
  でハッシュ一致を強制する。ハッシュ付きファイルは `pip-compile --generate-hashes`
  （pip-tools、利用可能なら）などで生成する。
- `--require-hashes` を有効にすると、全依存にハッシュが必須になり、未固定の混入を防げる。

## pipenv

- ① `Pipfile.lock` をコミットする（`_meta.hash` と各パッケージの `hashes` を含む）。
- ② `pipenv install --deploy` で `Pipfile.lock` との整合とハッシュを強制する
  （`Pipfile` と lock が食い違うと失敗させる）。

## ⑤ 脆弱性・改ざん監査

- `pip-audit` で既知脆弱性を確認する（利用可能なら）。
- 重要なセキュリティ修正が検疫期間中のバージョンに含まれる場合は、`security.md` §5 の例外手順に従う。
