# Document Selection Pre-Commit Hook（ai-instructions 固有）

`topics/dev/doc-lifecycle.md` の許可範囲・commit対象選別の確認を Claude Code 環境で機械的に起動させるための運用ドキュメント。

## 背景

AI コーディングエージェントは自律開発時、ドキュメント作成・コミットのタイミングで `topics/dev/doc-lifecycle.md` を読みに行かないことが多い。coreには記録・commit選別への導線があり、Codex App には貼り付け型 entrypoint で同期されているが、Claude Code では PreToolUse hook で機械的にも起動させる四重化を行う。

Codex CLI / Cursor / Cline 等 hook 非対応のエージェントは `core.md` / `entrypoints/` 経由でカバーされる。

## 構成

| 要素 | 配置 | 役割 |
|---|---|---|
| canonical | `topics/dev/doc-lifecycle.md` | 記録・commit選別の原則 |
| 常駐起動 | `core.md` 記録・commit選別の導線 | エージェント中立な起動契機 |
| Codex App 同期 | `entrypoints/codex-app-commit-instructions.md` 基本方針 + `policy/checks.json` required_keywords | 貼り付け型エージェント向け同期 + 検出 |
| 機械的起動 | `scripts/hooks/doc-classify-precommit.sh` + `~/.claude/settings.json` | Claude Code 専用の条件付きブロック |

## hook スクリプト仕様

`scripts/hooks/doc-classify-precommit.sh`:
- PreToolUse の JSON を stdin から読む
- `tool_name=Bash` AND `command` が `git add` または `git commit` を含む場合のみ動作
- コマンドの **先頭行** が正規表現 `^[[:space:]]*DOC_CLASS_ACK=[^[:space:]]+[[:space:]]+git[[:space:]]+(add|commit)([[:space:]]|$)` にマッチする場合のみ透過（ack スキップ、deny ループ回避）。先頭行の exact prefix のみが対象で、commit message / heredoc 本文 / echo 等への文字列混入では透過しない。
- 入力 JSON の `cwd` で対象リポジトリへ移動。`cwd` 指定で不在ディレクトリの場合は透過
- 検知範囲（保守的、global preflight）:
  - `git commit` 含む → `git diff --cached --name-only` ∪ `git diff --name-only`
  - `git add` 含む → 上記に加えて `git status --porcelain --untracked-files=all`
- 検知時は `hookSpecificOutput.permissionDecision: "deny"` + `permissionDecisionReason` を出力（exit 0）
- 案内先はグローバル正本の `~/.ai-instructions/topics/dev/doc-lifecycle.md`。
  hook の提供元と作業先が同じ Git common directory を共有し、作業先に正本がある場合は
  その worktree の `topics/dev/doc-lifecycle.md` を案内する。
- スクリプト自体の失敗（git/jq 失敗等）は exit 0 で透過

設計原則: **hook の失敗が AI の作業を止めない**。検知漏れより透過誤りの方が許容される。

### ack marker による再実行

コマンドの **先頭行** に `DOC_CLASS_ACK=<value>` を前置すると hook は透過する。先頭行の exact prefix のみが対象であり、commit message / heredoc 本文 / echo 等への文字列混入では透過しない。AI / 人は doc-lifecycle.md の対象選別を済ませた後、以下のように再実行できる。markerは確認済みの記録であり、追加の人間承認ではない。明示された保存・commit対象を分類だけで除外しない:

```
DOC_CLASS_ACK=1 git commit -F - <<'END'
...
END
```

## `~/.claude/settings.json` への登録（ユーザー手動）

本リポジトリは `~/.claude/settings.json` を直接編集しない（`CLAUDE.local.md` の規約）。
ユーザーが以下を手作業で追加する。パスはユーザー環境の絶対パス（例として下記では `<absolute-path-to-ai-instructions>` で示す）に置き換える。

### 既存 PreToolUse hook の有無を確認

```sh
jq '.hooks.PreToolUse // null' ~/.claude/settings.json
```

- `null` または key 不在の場合: 新規追加で OK
- 既に配列がある場合: 既存要素を消さないよう **append** する

### 追加内容（最小例）

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "<absolute-path-to-ai-instructions>/scripts/hooks/doc-classify-precommit.sh"
          }
        ]
      }
    ]
  }
}
```

絶対パスで参照する（チルダ展開は環境依存のため避ける）。`<absolute-path-to-ai-instructions>` を自身のリポジトリ絶対パスに置き換える。

### 既存配列への append 例

すでに `PreToolUse` に他のマッチャ・hook が登録されている場合、新規要素として配列末尾に追加する:

```sh
# 例: 既存 settings.json をバックアップ後、jq で追記
AI_INSTRUCTIONS_PATH=<absolute-path-to-ai-instructions>
cp ~/.claude/settings.json ~/.claude/settings.json.bak
jq --arg hook_path "$AI_INSTRUCTIONS_PATH/scripts/hooks/doc-classify-precommit.sh" \
  '.hooks.PreToolUse += [{
    "matcher": "Bash",
    "hooks": [{
      "type": "command",
      "command": $hook_path
    }]
  }]' ~/.claude/settings.json.bak > ~/.claude/settings.json
```

追加後、Claude Code を再起動。

## テスト

```sh
./scripts/hooks/test-doc-classify-precommit.sh
```

検証観点（16 件、negative 2 件含む）:
1. jq 存在チェック
2. tool_name != Bash → 透過
3. 非 git コマンド → 透過
4. read-only git (`git status`) → 透過
5. git commit + staged に .md/.rst なし → 透過
6. git commit + staged に .md → deny + reason
7. git commit + staged に .rst → deny
8. git commit -am + tracked modified .md → deny
9. git add + untracked .md → deny
10. git add . + untracked .md 混在 → deny
11. git add + untracked .json のみ → 透過
12. 非 git ディレクトリ → 透過
13. 不在 cwd → 透過
14. DOC_CLASS_ACK=1 先頭 prefix → 透過（ack スキップ）
15. **(negative)** commit message 本文に DOC_CLASS_ACK 文字列 → 依然 deny
16. **(negative)** heredoc 本文に DOC_CLASS_ACK 文字列（先頭行は `git commit -F - <<...`） → 依然 deny

## 関連

- `topics/dev/doc-lifecycle.md` — canonical
- `core.md` Always-on rules — 起動契機（ツール中立）
- `entrypoints/codex-app-commit-instructions.md` — Codex App 向け同期
- `policy/checks.json` `codex_app_sync` — 同期検査
- `local/repo-maintenance.md` — 本リポジトリ運用全般
