# AGENTS.md (project rules for ~/.ai-instructions)

このファイルは、このリポジトリ（`~/.ai-instructions`）を編集するときの
プロジェクト専用ルールです。

## 読み取り順序（起点）
- まず `AGENTS.md` を起点として確認する。
- 次に `README.md` で現在の構成・導線を把握する。
- 詳細運用は `local/repo-maintenance.md` / `local/global-rule-monitoring.md` / `local/ai-human-boundary.md` を参照する。
- ルール本文を編集する場合は正本（`core.md`, `topics/*.md`, `entrypoints/*`）を直接確認する。
- `skills/` 配下にプロジェクト横断スキルがある。セットアップは `local/skills-setup.md` を参照。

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
- グローバル設定側から、プロジェクト専用ドキュメントを参照・import しない。

## 変更時の必須ルール
- 変更手順・同期ルールの詳細は `local/repo-maintenance.md` を参照する。
- グローバルルール増減の監視は `local/global-rule-monitoring.md` を参照する。
- このリポジトリでは `git push` を行わず、変更はローカルコミットで管理する。
- `scripts/check-all.sh` を「変更の区切りごと」と「コミット直前」に実行する。
