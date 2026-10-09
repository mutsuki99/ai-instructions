# Superpowers 運用（ai-instructions 固有 / 公開リポジトリ拡張）

このリポジトリでSuperpowersを使う場合の出力先と公開前確認を定める。
目的・許可・検証は `topics/dev/sdd.md`、記録選別・正本反映は `topics/dev/doc-lifecycle.md` の共通原則を使う。未採用の作業へ採用確認や追加の記録義務を波及させない。

## 公開前確認

コミット前に次の混入が無いか確認する。

- ローカルファイルシステムのフルパス（具体パターンは `.githooks/pre-commit` を参照）
- 社内プロジェクト名・リポジトリ名（`policy/checks.json` の `forbidden_patterns` を参照）
- 組織名・チーム名・個人の識別情報
- 内部 URL / IP アドレス / 認証情報

## ai-instructions 固有の出力先・昇格先

- 作業用仕様 / plan / tasks は現在の checkout の `tmp/<task_name>/` を既定とし、通常はコミットしない。明示保存・commit指示や必要な再開・共有・判断記録は選別して保持し、形式だけを理由に除外しない。固定文書数や段階承認を追加しない。
- 既存の `.superpowers/` 内記録は参照できるが、無断で移動しない。
- 採用した仕様・運用は正本へ反映する。判断をADRとして残す必要がある場合は `docs/adr/` に記録し、公開前確認を経てコミット対象を選ぶ。一律の移動・削除はしない。

## 参照
- `AGENTS.md` — プロジェクト前提（公開リポジトリ状態を含む）
- `topics/dev/doc-lifecycle.md` — 記録選別・正本反映
- `topics/dev/review.md` — 主張と証拠の確認
- `local/repo-maintenance.md` — 公開リポジトリ運用の詳細・同期ルール
- `local/scope-contamination-review.md` — 配布スコープ整合
