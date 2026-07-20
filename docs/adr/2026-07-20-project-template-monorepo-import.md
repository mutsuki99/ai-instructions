# ADR: project-template のモノリポジトリ取り込み

- **Status**: Accepted
- **Date**: 2026-07-20

## Context

グローバル AI 規約と、新規プロジェクトへ配布する規約テンプレートを別リポジトリで管理していたため、重複規約の対応関係と検証境界を一か所で追跡できなかった。
一方、両者は配布先と適用範囲が異なるため、単純に正本を統合すると template の自己完結性やグローバル規約の配布境界を損なう。

取り込み元の確定 snapshot は次のとおり。

- commit: `ad2c3f415b1ad94f8df550e6a822d6d0e35a568d`
- tree: `2d715bd5887ebc8545739eaec12e4fee424fa4fd`
- tracked files: 32

## Decision

1. 取り込み元 HEAD の tracked tree を、単一の import コミットとして `project-template/` 配下へ配置する。
2. 取り込み元の個別コミット履歴は統合せず、上記 commit と tree を provenance として保持する。
3. `project-template/template/` だけを新規プロジェクトへのコピー成果物とする。
4. `project-template/AGENTS.md` / `README.md` / `docs/` はコンポーネント保守文書とし、コピー対象外とする。
5. グローバル配布物から project-template 固有文書を参照しない。重複は対応表で追跡し、統廃合は後続判断とする。
6. global footprint は従来どおり `core.md` / `topics/**/*.md` / `entrypoints/*.md` だけを対象にする。
7. モノリポジトリ全体にはルートの MIT License を適用する。コピー先プロジェクトのライセンスは利用者が設定する。

## Alternatives Considered

### 現在ツリーを他の変更と一緒に追加する

履歴操作は不要だが、import の境界とロールバック単位が曖昧になるため不採用とした。

### 取り込み元の履歴を prefix 付きで統合する

過去の判断を `git log` で追跡できる一方、履歴書き換え、作者 metadata の公開、モノリポジトリ履歴の複雑化を招く。旧リポジトリを継続同期する要件もないため不採用とした。

### submodule / 継続的な subtree 管理

直接取り込みと単一管理の目的に合わないため不採用とした。

## Consequences

- import コミット単位で安全に revert できる。
- template の過去履歴を調べる場合は provenance の commit を基点に旧リポジトリを参照する必要がある。
- 入れ子の `template/AGENTS.md` は探索仕様上 template 以下へ作用するため、コンポーネント保守規約で成果物としての位置付けを明示する。
- project-template 専用検証を `scripts/check-all.sh` に追加し、global footprint とは独立して維持する。

## Reflected In

- `AGENTS.md` / `README.md`: 3 スコープ、配布・コピー境界、参照方向
- `local/repo-maintenance.md`: コンポーネント保守、コピー方法、ライセンス、footprint、import 前履歴の調査
- `project-template/AGENTS.md` / `project-template/README.md`: コンポーネントとコピー成果物の境界、入れ子指示の扱い
- `project-template/docs/rule-overlap-map.md`: グローバル規約と template 規約の対応関係
- `policy/checks.json` / `scripts/check-project-template.py` / `scripts/check-all.sh`: project-template の検証境界
