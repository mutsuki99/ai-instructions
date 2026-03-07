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

## トークン予算と常駐/オンデマンド方針

### 背景
- グローバル CLAUDE.md はすべてのプロジェクトから読み込まれる。
- プロジェクト側にも独自の CLAUDE.md / AGENTS.md があるため、グローバル常駐分が大きいとコンテキストを圧迫する。
- `@import`（`@` ディレクティブ）はオンデマンドではなく **常駐**（起動時に全展開）である。

### 原則
- **常駐は `core.md` のみ**。`topics/*.md` は `@import` しない。
- `core.md` の Always-on rules に各トピックのパスと要約を記載し、エージェントが必要時に自力で読みに行く導線を維持する。
- 新しいトピックを追加する場合も、`core.md` の Always-on rules / Index にパスを追記するだけとし、`@import` は追加しない。

### 判断基準（常駐にしてよい条件）
以下の **すべて** を満たす場合のみ、例外的に `@import` を追加してよい。
- エージェントが最初のアクションを起こす **前に** 知っていなければ安全上の問題がある。
- `core.md` の 1 行要約では不十分で、詳細手順がないと誤動作する。
- ユーザーが明示的に常駐化を承認している。

### Codex CLI 向けエントリポイント（`entrypoints/codex-AGENTS.md`）
- Codex CLI は `@import` 非対応のため、`core.md` の Always-on rules を **転記** する例外構成を取っている。
- 転記内容の同期は `policy/checks.json` の `must_include` チェックで担保する。
- この例外により Claude 向けより大きくなるが、**soft limit（900 tokens）付近を維持する**。
- `core.md` の Always-on rules を変更した場合は、同一変更内で `codex-AGENTS.md` を手動同期する。
- 新トピック追加時は、`codex-AGENTS.md` にもパス参照を 1 行追加する（詳細は書かない）。
- 既に soft limit に近いため、追加時は既存行の圧縮で相殺することを検討する。

### モニタリング
- `scripts/check-all.sh` のサイズチェックで各エントリポイントのトークン数を監視する。
- Claude 向け常駐合計の目安: **core.md 単体（約 1,100 tokens）を大きく超えないこと**。
- Codex CLI 向けの目安: **soft limit 900 tokens 以内**（転記のため Claude より大きくなる）。

## Git 運用メモ（このリポジトリ）
- このリポジトリでは `git push` は行わない。
- リモート反映はユーザーの明示指示がある場合のみ実施する。
