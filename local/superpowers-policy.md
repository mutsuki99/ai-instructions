# Superpowers 運用（ai-instructions 固有ポリシー）

このファイルは ai-instructions リポジトリでの Superpowers（spec / plan / skill）運用を定める。
配布用グローバル設定（`core.md` / `topics/*.md` / `entrypoints/*`）には書かない、このリポジトリ固有の前提と手順をここに集約する。

## 前提
- ai-instructions は **GitHub 上で公開** されたリポジトリである。
- `.gitignore` で `.superpowers/` / `.claude/` / `CLAUDE.local.md` 等を除外しており、spec / plan は git 管理外である。
- 公開リポジトリのため、spec / plan には次を含めない:
  - ローカルファイルシステムのフルパス（ユーザーホーム配下の絶対パス等。具体パターンは `.githooks/pre-commit` を参照）
  - 社内プロジェクト名・リポジトリ名（`policy/checks.json` の `forbidden_patterns` を参照）
  - 組織名・チーム名・個人の識別情報
  - 内部 URL / IP アドレス / 認証情報

## 運用ルール
- spec / plan は `.superpowers/specs/` と `.superpowers/plans/` に保存し、通常はコミットしない。
- spec / plan を ADR へ昇格させる場合のみ、`docs/adr/` へ移動し、公開リポジトリ前提で sanitize してからコミットする。
- sanitize の基本観点は `local/repo-maintenance.md` の「公開リポジトリに関する注意」を参照する。

## グローバル規約との関係
- `entrypoints/claude-CLAUDE.md` の「Superpowers ドキュメント運用」節は **全プロジェクト向けの汎用手順** として書かれている（`[verify-first]` 判断を含む）。
- 本ファイルは **ai-instructions での具体的な判断結果**（公開リポジトリである / `.gitignore` 登録済みである / ADR 先は `docs/adr/` である）を記載する。
- 両者は補完関係であり、重複ではない。グローバル側の `[verify-first]` を満たすために確認する内容を、ai-instructions では本ファイルに事前記載していると位置づける。

## 参照
- `AGENTS.md` — 正本の考え方・スコープ分離ルール
- `local/repo-maintenance.md` — 公開リポジトリに関する注意・同期ルール
- `entrypoints/claude-CLAUDE.md` — グローバル側の Superpowers 運用
