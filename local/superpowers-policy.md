# Superpowers 運用（ai-instructions 固有 / 公開リポジトリ拡張）

`topics/ops/superpowers.md` の汎用 Superpowers 運用を base として継承し、
ai-instructions の公開リポジトリ前提（`AGENTS.md` 参照）に基づく追加 sanitize と固有出力先を定める。

## 公開リポジトリ向け追加 sanitize（base への上乗せ）

汎用 sanitize（`topics/ops/superpowers.md` §2）に加えて、コミット前に次の混入が無いか確認する。

- ローカルファイルシステムのフルパス（具体パターンは `.githooks/pre-commit` を参照）
- 社内プロジェクト名・リポジトリ名（`policy/checks.json` の `forbidden_patterns` を参照）
- 組織名・チーム名・個人の識別情報
- 内部 URL / IP アドレス / 認証情報

## ai-instructions 固有の出力先・昇格先

- 作業用仕様 / plan / tasks は現在の checkout の `tmp/<task_name>/` に保存し、通常はコミットしない。対象選別は `topics/dev/doc-lifecycle.md`、目的・許可・検証は `topics/dev/sdd.md` に従う。
- 既存の `.superpowers/` 内記録は参照できるが、無断で移動しない。
- spec / plan を ADR へ昇格させる場合は `docs/adr/` へ移動し、上記の公開リポ sanitize を経てからコミットする。

## 参照
- `AGENTS.md` — プロジェクト前提（公開リポジトリ状態を含む）
- `topics/ops/superpowers.md` — 汎用 Superpowers 運用（base）
- `topics/dev/review.md` D-6 — 永続化レイヤー整合（universal sanitize の正本）
- `local/repo-maintenance.md` — 公開リポジトリ運用の詳細・同期ルール
- `local/scope-contamination-review.md` — D-7 配布スコープ整合
