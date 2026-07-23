# ADR: generating-project-docs の template 規約評価

- **Status**: Accepted
- **Date**: 2026-07-23
- **Deciders**: リポジトリメンテナー

## Context

`project-template/template/` には、新規プロジェクトへ選択・調整して導入できる汎用規約がある。
一方、`generating-project-docs` はコードベースを根拠に必要な文書だけを作る Anti-Template 原則を持ち、
既存規約や実装との矛盾を安全に扱う契約はなかった。

template の単純コピーや既存規約の上書きを避けながら、ドキュメント方針を決める時点で
導入可能な規約をユーザーが選べる仕組みが必要である。既存規約・コード・設定と矛盾する候補は、
その場で修正せず、後続セッションへ引き継げるコミット不可の一時記録に残す必要がある。

## Decision

1. template 規約評価を既定無効のオプションとし、Phase 1 と Phase 2 の間に Phase 1.5 を追加する。
2. 評価対象は `project-template/template/` のコピー成果物だけとし、コンポーネント保守文書を除外する。
3. 候補はファイルパスと見出し単位で `already-covered` / `adopt` / `adapt` /
   `deferred-conflict` / `not-applicable` に分類する。
4. ユーザーが承認した候補だけを、既存の正本・用語・文書構造へ適応して導入する。
   template の文章やファイル配置は単純コピーしない。
5. 具体的なエビデンスを持つ矛盾は `deferred-conflict` とし、恒久文書、コード、設定を変更しない。
6. conflict report は Git 管理対象外かつ ignore 済みのプロジェクトローカル Scratch にだけ出力する。
   条件は専用スクリプトで検証し、安全な出力先がなければユーザー確認で停止する。
7. investigator / convention evaluator / reviewer は対象プロジェクトを read-only で参照できる。
   designer / writer は貼り付け入力だけを使い、全ての書き込みはメインエージェントが担う。

Anti-Template 原則は文書構成の判断に維持する。ユーザー承認済みの規約候補は、
コードから推定する説明情報とは異なる規範入力として扱う。

## Consequences

- オプション無効時の既存フローは変わらない。
- 既存規約と同等の候補を重複導入せず、技術スタックに無関係な規約を除外できる。
- 矛盾を解消しないまま新しい規範だけを文書化する不整合を防げる。
- Scratch report は永続化ドキュメントや ADR から参照できず、後続セッションでは
  ユーザーが示したパスまたは完了報告を入口にする。
- prompt 間で承認状態を引き回すため、Phase 2 以降の入力サイズはオプション有効時に増加する。

## Reflected in

- `skills/generating-project-docs/SKILL.md`
- `skills/generating-project-docs/convention-evaluator-prompt.md`
- `skills/generating-project-docs/investigator-prompt.md`
- `skills/generating-project-docs/designer-prompt.md`
- `skills/generating-project-docs/writer-prompt.md`
- `skills/generating-project-docs/reviewer-prompt.md`
- `skills/generating-project-docs/scripts/check-scratch-path.sh`
- `scripts/check-all.sh`
