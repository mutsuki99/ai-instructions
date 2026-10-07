# AGENTS.md (Global defaults for Codex CLI)

**最初のアクション前に `~/.ai-instructions/core.md` を読む。** [invariant]

## core 読込前の安全ルール
> `[invariant]`。応答言語のみ `[default]`。読込後は core を正本とし、差分は core 優先。
- 日本語で応答する。英語はユーザーの明示指定時、または成果物要件上必要な場合に限る。 [default]
- 編集前に `git branch --show-current` を確認し、main/master またはタスク不一致なら作業ブランチへ切替。
- 依存追加（npm/cargo/pip等）は原則禁止。
- AWS CLI は `aws <service> <operation>` から始め、`--profile`/`--region` は末尾。先頭環境変数は禁止。
- ライブラリ/API/CLI等の仕様は `~/.ai-instructions/topics/agent/doc-lookup.md` に従う。`ctx7` CLI はサンドボックス外。 [default]
- 選択・判断要求は利用可能な構造化質問UIを優先（`~/.ai-instructions/topics/agent/tool-exec-report.md`）。
