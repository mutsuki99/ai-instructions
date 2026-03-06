# ローカル運用ルール（このリポジトリ専用）

## 目的
- このリポジトリの保守運用を、グローバル配布ルール（`core.md` / `topics/*.md` / `entrypoints/*`）と分離して管理する。
- 更新時の同期漏れと参照漏れを防ぐ。

## 正本の整理
- グローバル配布ルール: `core.md` / `topics/*.md` / `entrypoints/*`
- ローカル運用ルール: `AGENTS.md` / `README.md` / `local/*.md`
- AI 実行規約とヒューマンサイド運用の境界は `local/ai-human-boundary.md` を正本とする。

## 編集時の基本フロー
1. `README.md` で全体構成を確認する。
2. `AGENTS.md` と本ファイルを確認する。
3. 変更対象がグローバル配布ルールかローカル運用ルールかを先に決める。

## 同期ルール
- `topics` の追加・削除・改名時は、同一変更内で `README.md` と `core.md` の一覧を更新する。
- 常駐ルール変更時は `entrypoints/codex-AGENTS.md` と `entrypoints/claude-CLAUDE.md` の影響を確認する。
- Git/PR 運用トピック変更時は `entrypoints/codex-app-commit-instructions.md` と `entrypoints/codex-app-pr-instructions.md` を同一変更で同期する。

## 変更前チェック（最低限）
- 参照パスが実在すること（`topics/*`, `entrypoints/*`, `local/*`）。
- 追加したトピックが `README.md` と `core.md` の両方から辿れること。
- `core.md` / `topics/*.md` / `entrypoints/*` にローカル専用ドキュメント参照が紛れ込んでいないこと。
- `scripts/check-all.sh` を「変更の区切りごと」と「コミット直前」に実行すること。

## Git 運用メモ（このリポジトリ）
- このリポジトリでは `git push` は行わない。
- リモート反映はユーザーの明示指示がある場合のみ実施する。
