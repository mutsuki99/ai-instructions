# ADR 0002: `.worktreeinclude` の最小許可リスト方針

- **Status**: Accepted
- **Date**: 2026-08-20
- **Deciders**: テンプレート整備担当（ロール）
- **Tags**: template, worktree, local-instructions
- **Supersedes**: なし

> 本 ADR は project-template リポジトリ自身のローカル意思決定記録であり、成果物 `template/` にはコピーされない。

## Context

`CLAUDE.local.md` には、ローカル環境からの AWS 接続ルールなど、Git へコミットできない一方で
worktree 内の作業にも必要なプロジェクト指示を置くことがある。対応ツールが worktree を作成するとき、
Git 管理外ファイルは明示的に許可されなければ引き継がれず、指示を見落とす可能性がある。

一方、`.gitignore` の全項目を機械的に引き継ぐと、環境変数、秘密情報、キャッシュ、生成物、
依存ディレクトリ、ツール状態まで複製する危険がある。必要な追加項目もプロジェクト構成によって異なる。

## Decision

- コピー成果物に `.worktreeinclude` を必須ファイルとして追加する。
- テンプレートの有効な既定項目は `CLAUDE.local.md` だけとし、コメントは特定ツールに限定しない。
- `CLAUDE.local.md` は `.gitignore` 対象のまま維持し、ファイル本体をテンプレートへ含めない。
- `.worktreeinclude` の有効な項目は `.gitignore` 対象に限るという一方向の包含関係を持たせる。
  `.gitignore` の全項目を include する逆方向の要件は設けない。
- コピー成果物の `AGENTS.md` は、特定エージェントの自動 discovery に依存せず、通常のプロジェクト指示を
  読んだ後に `CLAUDE.local.md` を明示的に探索・読込する常駐ルールを持つ。
- コピー先プロジェクトは、worktree での必要性と複製時の安全性を確認したうえで、Git 管理外ファイルを追加できる。
  広いパターンより正確なファイルパスを優先する。
- `.env` 系、追跡対象の公開サンプル、キャッシュ、生成物、依存ディレクトリ、ツール状態ディレクトリを
  テンプレート既定値には追加しない。
- 検証器で、必須ファイル、有効な既定項目、`.gitignore` との対応を固定する。
- グローバル規約との共有原則を cross-scope relationship に登録し、必須ファイル対応を
  `relationship_file_coverage` で固定する。探索の詳細手順はグローバル側だけに保持する。

## Consequences

- `CLAUDE.local.md` の機密性を保ちながら、対応ツールが作成する worktree でもローカル指示を利用しやすくなる。
- ファイルの引継ぎとエージェントによる読込を別の契約として明示するため、自動 discovery の差異に左右されにくくなる。
- テンプレート既定値が増えないため、プロジェクト構成に依存する過不足と不要な複製を避けられる。
- コピー先で項目を追加・削除するときは、`.gitignore` と `.worktreeinclude` を同じ変更で確認する必要がある。
