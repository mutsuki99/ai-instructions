# Docker（Dockerfile / compose.yml）サプライチェーン手順

[`../security.md`](../security.md) の原則を Docker で実施する具体手順。
コンテナは「インストール時スクリプト」の概念が異なるため、
チェックリスト ③ を **base image の digest 固定**に読み替える（[`README.md`](README.md) 参照）。

## ① バージョン固定

- Dockerfile の `FROM` は tag ではなく **digest** で固定する。

  ```dockerfile
  # 例
  FROM <image>:<tag>@sha256:<digest>
  ```

- OS パッケージ（apt / apk など）もバージョンを固定する（`apt-get install <pkg>=<version>` 等）。

## ② ハッシュ一致検証（＝ digest 固定）

- digest（`sha256:...`）固定がハッシュ一致に相当する。tag は同一名でも中身が差し替わりうるため、digest を併記する。
- compose.yml の `image:` も digest で固定する: `image: <image>:<tag>@sha256:<digest>`。

## ③ 実行イメージの最小化

- マルチステージビルドを用い、実行イメージにビルドツールなど不要なものを含めない。

## ④ 検疫期間の実務

- 新しい base image の tag を採用する際、その公開から `<quarantine-hours>` を経過しているか確認してから digest を固定する。

## ⑤ 脆弱性・改ざん監査

- イメージ脆弱性スキャナ（trivy / grype など、利用可能なら）でベースイメージと依存を確認する。
- 重要なセキュリティ修正が検疫期間中のイメージに含まれる場合は、`security.md` §5 の例外手順に従う。
