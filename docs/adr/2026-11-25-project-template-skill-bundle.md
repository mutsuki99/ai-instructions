# ADR: project-template を文書整備スキルに同梱する

- **Status**: Accepted
- **Date**: 2026-11-25
- **Partially supersedes**: [モノリポジトリ取り込み](2026-07-20-project-template-monorepo-import.md) の配置と
  [template 規約評価](2026-07-23-generating-project-docs-template-adoption.md) の導入経路

## Context

スキルは規約の選択導入に使えていたが、スキル単体ではテンプレートを持たず、推奨パスへの移行、
初期セットの配備、導入後の再評価にも手順がなかった。

## Decision

- コンポーネントを `skills/generating-project-docs/project-template/` に移す。実体を一つに保ち、
  スキルのディレクトリを単体でコピーしても同じ配布物を利用できるようにする。
  従来の手動コピーパスはリポジトリ直下の相対 symlink で維持する。
- コピー成果物のパスを推奨配置とし、既存プロジェクトでは正本・参照元・既存制約を確認して、
  維持・移行・統合・保留を判断する。条項の適合性と配置は個別に評価する。
- 既存パスと衝突しない対象への一式配備は専用手順で行う。再評価では現行差分と入手できる前回の判断を比較する。

## Consequences

- コピー先に配る範囲は引き続き `template/` の内容。保守文書とグローバル規約の配布範囲は従来どおり。
- cross-scope の登録パスと digest は新しい正本を追跡する。コピー成果物の内容と相対パスは維持する。

## Reflected in

- `skills/generating-project-docs/SKILL.md` と `template-workflow.md`
- `skills/generating-project-docs/project-template/` とルートの `project-template` symlink
- `local/repo-maintenance.md`、`policy/checks.json`、`scripts/check-project-template.py`
