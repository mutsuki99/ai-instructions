# AGENTS.md (Global defaults for Codex CLI)

このファイルは **Codex CLI** のグローバル指示のエントリポイントです（できるだけ短く保つ）。
詳細は ~/.ai-instructions/ 配下のトピックを **必要時に必ず開いて参照** してください。
このファイルの Hard rules は `~/.ai-instructions/core.md` の Always-on rules を転記したものです。正本は `core.md` です。

## Core（常駐）
- 以後の応答は **日本語** を優先する。
- 環境は **macOS**。Docker/colima 特有の制約（ボリューム権限、docker.sock 等）があることを前提に検討する。
- 競合時の優先順位: **セキュリティ > 正しさ > 保守性 > 速度**。

## Hard rules（短縮）
- 依存追加（npm/cargo/pip 等）は原則禁止。必要時は `~/.ai-instructions/topics/security-deps.md` の承認フローに従う。
- 編集前に `git branch --show-current` でブランチ確認し、`main` / `master` または今回タスクと不一致のブランチなら作業ブランチへ切り替える（詳細: `~/.ai-instructions/topics/git-workflow.md`）。
- 作業ブランチは `main` / `master` / 指定リリースブランチの最新コミットから作成する（作成前に `fetch` + `pull --ff-only` で同期）。
- Git の書き込み操作（add/commit/push/rebase 等）は `~/.ai-instructions/topics/git-workflow.md` の標準フローに従う（`push` / `rebase` は承認前提）。
- `git` / `gh` / `aws` の read-only 操作は `~/.ai-instructions/topics/prefix-rules.md` の正規形で実行する。
- 実装変更（機能追加・バグ修正）は `~/.ai-instructions/topics/sdd.md` と `~/.ai-instructions/topics/tdd.md` を原則適用し、まず仕様を明確化したうえで、少なくともバグ修正は再現テストから開始する。
- ロングセッションや仕様変更が多い作業では `~/.ai-instructions/topics/context-integrity.md` の再同期プロトコルを適用する。
- `git push` 直前にリモート `main` / `master` 更新を確認し、更新があれば rebase とコンフリクト解消後に push する。
- 作業完了時は `git branch --merged main`（`master` 運用なら `master`）でマージ済みブランチを確認し、不要分のみ `git branch -d` で削除する。未マージブランチは削除しない（`-D` は明示指示時のみ）。
- PR の作成・レビューは `~/.ai-instructions/topics/pr.md` に従う（サイズ基準・テンプレ・検証項目）。
- deploy 作業は `~/.ai-instructions/topics/deploy.md` に従い、可能な場合は `cdk diff` などの公式 diff/plan で対象環境との差分を確認し、想定外差分があれば実行せず報告する。
- macOS×Docker(colima) の問題は `~/.ai-instructions/topics/macos-colima.md` を参照。
- 入力に制御シーケンス混入の疑いがある場合は `~/.ai-instructions/topics/input-noise.md` を参照し、正規化してから解釈する。

## 推奨 MCP
- serena mcp / context7 mcp が使用できる場合は積極利用（詳細: `~/.ai-instructions/core.md`）。
