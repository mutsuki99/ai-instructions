# `<project-name>`

<!-- 人間向けのプロジェクト概要。AI 向けの開発ルールへの恒久リンクは置かない（一方向参照のため）。 -->

`<one-line-description>`

## 概要

`<what-this-project-does>`

## セットアップ

コピー直後は、まず README の概要・セットアップ・使い方、AGENTS.md のプロジェクト概要と正規コマンドを埋める。
この初期導線は、対応後にプロジェクト固有のセットアップ手順へ置き換える。
`CLAUDE.local.md` は Git 管理外のローカル指示として作成でき、対応ツールが作成する worktree へは
`.worktreeinclude` を通じて引き継ぐ。追加項目の判断は `docs/conventions/git.md` に従う。

```sh
# 例: 依存のインストール・初期化手順をここに書く
<setup-commands>
```

最後に README と AGENTS の初期プレースホルダが残っていないか確認する。

```sh
# プレースホルダ残存チェック（山括弧で囲んだトークンを検出。日本語も対象。コメント/例文は拾わない）
rg -n '<[\w-]+>' README.md AGENTS.md
```

`docs/` 配下の ADR / Runbook などにある `<...>` は、各テンプレートをコピーして使うときに埋める。

## 使い方

`<usage>`

## ドキュメント

プロジェクトのドキュメントは [`docs/`](docs/) に層別で整理されています。
全体の地図と読み順は [docs/README.md](docs/README.md) を参照してください。

## ライセンス

`<license>`
