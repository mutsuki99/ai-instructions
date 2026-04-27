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
- `entrypoints/claude-CLAUDE.md` の「Superpowers ドキュメント運用」節は **手順の骨格のみ** を持ち、プロジェクト固有のパス定数・公開性前提を含まない。
- 本ファイル `local/superpowers-policy.md` が ai-instructions 固有の具体（公開リポジトリである / `.gitignore` 登録済みパス / ADR 保存先 `docs/adr/`）を一手に担う唯一の正本である。
- グローバル側の `[verify-first]` 判断を、本ファイルが事前判定済みの結果として代替する。
- グローバル側に ai-instructions 固有のパス・公開性前提が混入していたら `local/scope-contamination-review.md` のチェックリストで検出し、本ファイルへ移送する。

## 参照
- `AGENTS.md` — 正本の考え方・スコープ分離ルール
- `local/repo-maintenance.md` — 公開リポジトリに関する注意・同期ルール
- `entrypoints/claude-CLAUDE.md` — グローバル側の Superpowers 運用
