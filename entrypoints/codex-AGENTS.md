# AGENTS.md (Global defaults for Codex CLI)

**最初のアクションの前に `~/.ai-instructions/core.md` を読み込むこと。** [invariant]
core.md に常駐ルール・トピック一覧・MCP 推奨が記載されている。

## 安全ルール（core.md 読み込み前でも遵守）
> 本節は `[invariant]` 扱い。ただし「応答言語」のみ `[default]`。
> core.md 読み込み後は core.md 側の正本に従う（本節と差分が出た場合は core.md が優先）。
- 応答は **日本語** を優先する。 [default]
- 編集前に `git branch --show-current` でブランチ確認し、`main` / `master` または今回タスクと不一致のブランチなら作業ブランチへ切り替える。 [invariant]
- 依存追加（npm/cargo/pip 等）は原則禁止。 [invariant]
- AWS CLI は `aws <service> <operation>` から書き始め、`--profile`/`--region` は末尾に置く。先頭に環境変数を付けない。 [invariant]
- ライブラリ / API / CLI 等の仕様を扱うときは `~/.ai-instructions/topics/agent/doc-lookup.md` に従う（`ctx7` CLI はサンドボックス外で実行する）。 [default]
- ユーザーに選択・判断を求める場合は、Codex CLI / Codex App が提供する構造化選択肢機能があればそれを優先する（詳細: `~/.ai-instructions/topics/agent/tool-exec-report.md` §「ユーザーへの選択・判断要求」）。 [invariant]
