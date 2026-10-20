# AGENTS.md (Global defaults for Codex CLI)

**最初のアクション前に `~/.ai-instructions/core.md` を読む。** [invariant]

## core 読込前の安全ルール
> `[invariant]`。応答言語のみ `[default]`。読込後は core を正本とし、差分は core 優先。
- 日本語で応答する。英語はユーザーの明示指定時、または成果物要件上必要な場合に限る。 [default]
- 編集前に `git branch --show-current` と対象checkoutを確認し、許可範囲とプロジェクト方針に合う作業先を使う。
- 依存追加（npm/cargo/pip等）は原則禁止。
- 仕様に依存する判断は `~/.ai-instructions/topics/agent/doc-lookup.md` に従い、対象版に合う根拠を確認する。
- 追加許可が必要なときは `~/.ai-instructions/topics/agent/tool-exec-report.md` に従い影響を示す。回答方法は適切なものを選び、質問UIを許可条件にしない。
