# GitHub Actions サプライチェーン手順

[`../security.md`](../security.md) の原則を GitHub Actions で実施する具体手順。
Actions は「インストール時スクリプト」の概念が異なるため、
チェックリスト ③ を **`uses:` の commit SHA 固定**に読み替える（[`README.md`](README.md) 参照）。

## ① バージョン固定

- `uses:` は tag ではなく**フルレングス commit SHA（40 桁）**で固定する。
  行末コメントに対応する tag を併記し、可読性と更新根拠を残す。

  ```yaml
  # 例
  - uses: actions/checkout@<40-hex-sha> # v4.1.1
  ```

## ② ハッシュ一致検証（＝ SHA 固定）

- Actions では commit SHA 固定がハッシュ一致に相当する。tag は差し替え可能なので使わない。
- Dependabot 等で SHA を更新する際も、更新後の SHA が意図した tag / リリースを指すことを確認する。

## ③ 実行環境の固定

- runner は `*-latest`（例: `ubuntu-latest`）を避け、OS 世代を明示する（例: `ubuntu-24.04`）。
  なお OS 世代ラベルでもイメージ内容は随時更新されるため、厳密な再現性が要る場合はコンテナ化や管理された self-hosted runner を検討する。
- 再利用ワークフローも SHA で固定する:
  `uses: <org>/<repo>/.github/workflows/<file>.yml@<40-hex-sha>`。

## ④ 検疫期間の実務

- 新しい tag を採用して SHA へ解決する際、その tag / コミットの公開から
  `<quarantine-hours>` を経過しているか確認する。

## ⑤ 権限・監査

- **最小権限**: ワークフロー先頭で `permissions: {}` とし（設定可能な権限を原則すべて無効化）、ジョブ単位で必要な権限だけを付与する。
- **スクリプトインジェクション対策**: `${{ github.event.pull_request.title }}` など**信頼できない入力を `run:` に直接展開しない**。
  いったん `env:` 経由で受け、`"$VAR"`（POSIX シェルの場合）として参照する。
- **フォーク PR**: `pull_request_target` では信頼できない PR head の checkout・実行を避け、secrets の付与を最小化する
  （書き込み権限や secrets を持つ状態で PR 由来コードを実行しない）。
- 重要なセキュリティ修正が検疫期間中の Action バージョンに含まれる場合は、`security.md` §5 の例外手順に従う。
