# Node（npm）サプライチェーン手順

[`../security.md`](../security.md) の原則を npm で実施する具体手順。
チェックリストの番号は [`README.md`](README.md) の 5 観点に対応する。

## ① バージョン固定・ロックファイル

- `package-lock.json` を必ずコミットする。
- 直接依存の範囲指定は方針を明示する（再現性を優先するなら範囲を絞る。
  例: キャレット `^` を避け完全一致で固定する運用も検討する）。

## ② ハッシュ一致検証

- インストールは `npm ci` を使う。`package-lock.json` との**厳密一致**を要求し、
  lock に記録された `integrity`（ハッシュ）を検証する。
- `npm install` は lock を書き換えて依存を解決し直すため、CI や本番ビルドでは使わない。

## ③ インストール時の自動実行スクリプト対策

- `npm ci --ignore-scripts` で `preinstall` / `postinstall` などのライフサイクルスクリプトを抑止する。
- ビルドに自動実行が本当に必要なパッケージは、対象を精査した上で個別に許可する
  （例: 該当パッケージのみ別途ビルドする、`.npmrc` で `ignore-scripts=true` を既定にし例外を管理する）。

## ④ 検疫期間の実務

- リリースの公開時刻を確認する: `npm view <pkg> time`（各バージョンの公開時刻一覧）。
- 採用しようとするバージョンが公開から `<quarantine-hours>` を経過しているか確認する。

## ⑤ 脆弱性・改ざん監査

- `npm audit` で既知脆弱性を確認する（利用可能なら）。
- `npm audit signatures` でレジストリ署名・provenance を検証する（`npm ci` の `integrity` 検証は
  ハッシュ一致を見るが、署名・来歴は既定で検証しないため補完する）。
- 重要なセキュリティ修正が検疫期間中のバージョンに含まれる場合は、`security.md` §5 の例外手順に従う。

## yarn / pnpm を使う場合

- yarn: `yarn.lock` をコミットし、`yarn install --frozen-lockfile`（Yarn Berry は `--immutable`）で固定する。
  スクリプト抑止は `--ignore-scripts`。
- pnpm: `pnpm-lock.yaml` をコミットし、`pnpm install --frozen-lockfile` で固定する。
  スクリプト抑止は `--ignore-scripts`。
