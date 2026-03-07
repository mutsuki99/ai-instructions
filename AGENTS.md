# AGENTS.md (project rules for ~/.ai-instructions)

このファイルは、このリポジトリ（`~/.ai-instructions`）を編集するときの
プロジェクト専用ルールです。

## 読み取り順序（起点）
- まず `AGENTS.md` を起点として確認する。
- 次に `README.md` で現在の構成・導線を把握する。
- 詳細運用は `local/repo-maintenance.md` / `local/global-rule-monitoring.md` / `local/ai-human-boundary.md` を参照する。
- ルール本文を編集する場合は正本（`core.md`, `topics/*.md`, `entrypoints/*`）を直接確認する。

## 目的
- グローバル指示セットを短い常駐ルールと詳細トピックに分離して保守する。
- ルール重複と参照漏れを防ぎ、各エージェント向け入口ファイルを同期する。
- ローカル運用ルールは `local/*.md` へ分離し、入口ファイルを短く保つ。

## 正本の考え方
- ルールの正本は `core.md` と `topics/*.md`。同じ規定を複数ファイルに重複記載しない。
- `entrypoints/*` は各ツール形式への薄いアダプタとして保つ。
- `README.md` は導入・構成・最短導線の説明に限定する。

## スコープ分離（重要）
- `core.md` / `topics/*.md` / `entrypoints/*` は **配布用グローバル設定** として扱い、
  このリポジトリ専用の運用規約を直接書かない。
- このリポジトリ専用の運用規約は `AGENTS.md` / `README.md` / `local/*.md` に記載する。
- グローバル設定側（`core.md` / `topics/*.md` / `entrypoints/*`）から、
  `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/*.md` のようなプロジェクト専用ドキュメントを
  参照・import しない。

## 変更ルール
- `topics` の追加・削除・改名時は、同一変更内で `README.md` の一覧と `core.md` の Index を更新する。
- 常駐ルールを変えた場合は、`entrypoints/codex-AGENTS.md` と `entrypoints/claude-CLAUDE.md` の影響有無を確認する。
- Codex CLI は `@import` 非対応のため、`entrypoints/codex-AGENTS.md` は例外的に `core.md` の Always-on rules を転記している。
- 転記内容の同期は `policy/checks.json` の `must_include` チェックで担保する。
- Git/PR 運用トピックを変えた場合は、`entrypoints/codex-app-commit-instructions.md` と
  `entrypoints/codex-app-pr-instructions.md` を同一変更で同期する。
- このリポジトリでは `git push` を行わず、変更はローカルコミットで管理する。

## グローバルルール増減の継続監視
- 監視対象は `core.md` / `topics/*.md` / `entrypoints/*.md`。
- `scripts/check-all.sh` で増減モニタを毎回実行する。
- 増減が意図通りなら、同一変更で `uv run python scripts/update_global_footprint_baseline.py` を実行し
  `policy/global-footprint-baseline.json` を更新する。

## 変更前チェック（最低限）
- 参照パスが実在すること（`topics/*`, `entrypoints/*`, `local/*`）。
- 追加したトピックが `README.md` と `core.md` の両方から辿れること。
- エントリポイントに不要な詳細を埋め込んでいないこと。
- `core.md` / `topics/*.md` / `entrypoints/*` にプロジェクト専用ドキュメント参照が紛れ込んでいないこと。
- `scripts/check-all.sh` を「変更の区切りごと」と「コミット直前」の両方で実行する。
