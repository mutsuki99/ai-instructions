# Ruby（Bundler / RubyGems）サプライチェーン手順

[`../security.md`](../security.md) の原則を Bundler / RubyGems で実施する具体手順。
チェックリストの番号は [`README.md`](README.md) の 5 観点に対応する。

## ① バージョン固定・ロックファイル

- `Gemfile.lock` を必ずコミットする（バージョンと依存解決結果を固定する）。

## ② ハッシュ一致検証

- **ハッシュ検証を有効化する**。Bundler 2.5+ では `Gemfile.lock` に `CHECKSUMS` セクションを追加でき、
  これにより gem の内容ハッシュが検証される（バージョン番号の固定だけでは中身の差し替えを検知できない）:

  ```sh
  bundle lock --add-checksums   # Gemfile.lock に CHECKSUMS を追加
  ```

- lock からの逸脱を失敗させる。`bundle config set --local frozen true`（CI・本番では
  `bundle config set --local deployment true`）を設定した上で `bundle install` する。
  `CHECKSUMS` があれば、この厳密一致の中で内容ハッシュも検証される。
- **注記**: Bundler が `CHECKSUMS` 非対応（2.5 未満）の場合、②は「バージョン固定」までに留まり
  ハッシュ一致は保証できない。可能なら Bundler を更新する。満たせない場合はその旨を承認記録に残す。

## ③ インストール時の自動実行スクリプト対策

- native extension を持つ gem は、インストール時に拡張がビルドされる（＝任意コード実行に相当）。
  信頼できない gem の導入を避け、追加・更新時は内容とメンテナ状況を精査する。

## ④ 検疫期間の実務

- RubyGems の公開時刻は API で確認する:
  `https://rubygems.org/api/v1/versions/<gem>.json` の各要素の `created_at`。
- 採用するバージョンが公開から `<quarantine-hours>` を経過しているか確認する。

## ⑤ 脆弱性・改ざん監査

- `bundler-audit` で既知脆弱性を確認する（利用可能なら）。
- 重要なセキュリティ修正が検疫期間中のバージョンに含まれる場合は、`security.md` §5 の例外手順に従う。
