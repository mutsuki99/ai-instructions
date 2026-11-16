# Worktree Edit Guard（ai-instructions 固有）

git の linked worktree 内セッションで、Edit/Write/NotebookEdit の対象が worktree ルート外
（例: 同一リポジトリのメインチェックアウト）を指す誤操作を、Claude Code 環境で機械的に遮断する運用ドキュメント。

## 背景

worktree で作業中、injected context / memory が提示する絶対パスは、しばしば別チェックアウト
（このリポジトリの場合はメインチェックアウト）を指す。エージェントが相対パスではなくこの絶対パスを
編集対象へ流用すると、cwd（worktree）ではなく別チェックアウトのファイルを書き換える事故が起きる。
同名ファイルが二つのチェックアウトに実在するため、`git status` を確認するまで気付きにくい。

プロンプト規約（`topics/git/branching.md` の worktree 節）だけでは確率的にしか防げないため、
Claude Code では PreToolUse hook で機械的にも遮断する。

## 構成

| 要素 | 配置 | 役割 |
|---|---|---|
| プロンプト規約（行動則） | `topics/git/branching.md` worktree 節 | ツール中立な行動規約（編集対象を worktree ルート配下に限定 / 編集後 git status 確認） |
| リポジトリ固有の注意 | `local/repo-maintenance.md` | このリポジトリがグローバル設定の正本であり誤パスが出やすい事情の明記 |
| 機械的遮断 | `scripts/hooks/worktree-edit-guard.sh` + `~/.claude/settings.json` | Claude Code 専用の条件付きブロック |

hook 非対応のエージェント（Codex CLI 等）はプロンプト規約側でカバーされる。

## hook スクリプト仕様

`scripts/hooks/worktree-edit-guard.sh`:
- PreToolUse の JSON を stdin から読む
- `tool_name` が `Edit` / `Write` / `NotebookEdit` の場合のみ動作（それ以外は透過）
- 対象パスは `tool_input.file_path`（NotebookEdit は `tool_input.notebook_path`）
- 入力 JSON の `cwd` が **linked worktree** のときのみ作動する
  （`git rev-parse --absolute-git-dir` と `git rev-parse --path-format=absolute --git-common-dir` の
   正規化された絶対パスが異なるかで判定する。[Git公式仕様](https://git-scm.com/docs/git-worktree#_details)を参照。
   親パスに `worktrees` を含む場合も、メインチェックアウトや非 git ディレクトリでは透過）
- 対象が worktree ルート（`git rev-parse --show-toplevel`）配下でなければ
  `hookSpecificOutput.permissionDecision: "deny"` + reason を出力
- スクラッチパッド等の一時領域（`/tmp/*` / `/private/tmp/*` / `$HOME/tmp/*`）はこのhookの遮断対象外
- 相対パスは `cwd` 起点で絶対化し、`.` / `..` と既存 symlink を解決してから判定
- 解決不能な対象は、active な linked worktree 内では安全性を確認できないため deny
- スクリプト自体の失敗（git / jq 不在等）は exit 0 で透過

設計原則: hook 自体の失敗は透過する。ただし active な linked worktree で対象パスを安全に
解決できない場合は、外部編集の可能性があるため deny する。

hookの透過は一時領域の使用許可を意味しない。配置は `topics/dev/doc-lifecycle.md` に従い、
プロジェクトの `./tmp/<task_name>/` を最優先とする。プロジェクトが存在しない作業では
`~/tmp/{AI_SaaS_or_Tool_Name}/<task_name>/` を使い、作業ごとに分ける。
`/private/tmp`・`/tmp` は使用しない。

### bypass（意図的な repo 外編集）

意図的に worktree 外を編集する必要がある場合のみ、環境変数 `AI_WORKTREE_EDIT_ACK` を非空にして
claude を起動すると hook は全面透過する（または hook を一時無効化する）。
Edit/Write ツール呼び出しにはコマンド文字列が無く ack を前置できないため、
ack はセッション単位の環境変数で与える。通常の正しい対応は「対象を worktree コピーへ修正して再実行」。

## `~/.claude/settings.json` への登録（ユーザー手動）

本リポジトリは `~/.claude/settings.json` を直接編集しない（`CLAUDE.local.md` の規約）。
ユーザーが以下を手作業で追加する。パスは自身のリポジトリ絶対パス
（例では `<absolute-path-to-ai-instructions>` で示す）に置き換える。

### 既存 PreToolUse hook の有無を確認

```sh
jq '.hooks.PreToolUse // null' ~/.claude/settings.json
```

- `null` または key 不在: 新規追加で OK
- 既に配列がある場合: 既存要素を消さないよう **append** する（例: doc-classify hook と併存）

### 追加内容（最小例）

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "<absolute-path-to-ai-instructions>/scripts/hooks/worktree-edit-guard.sh"
          }
        ]
      }
    ]
  }
}
```

絶対パスで参照する（チルダ展開は環境依存のため避ける）。

### 既存配列への append 例

```sh
AI_INSTRUCTIONS_PATH=<absolute-path-to-ai-instructions>
cp ~/.claude/settings.json ~/.claude/settings.json.bak
jq --arg hook_path "$AI_INSTRUCTIONS_PATH/scripts/hooks/worktree-edit-guard.sh" \
  '.hooks.PreToolUse += [{
    "matcher": "Edit|Write|NotebookEdit",
    "hooks": [{
      "type": "command",
      "command": $hook_path
    }]
  }]' ~/.claude/settings.json.bak > ~/.claude/settings.json
```

追加後、Claude Code を再起動。

## テスト

```sh
./scripts/hooks/test-worktree-edit-guard.sh
```

検証観点（18 件）:
1. worktree → メインチェックアウトの Edit → deny
2. worktree → worktree コピー（絶対パス）→ 透過
3. worktree → 相対パス（cwd 起点で worktree 配下に解決）→ 透過
4. `../` による worktree 外 traversal → deny
5. `/tmp/../` による許可領域 traversal → deny
6. worktree 内 symlink 経由の外部編集 → deny
7. symlink 解決後の `..` による領域外遷移 → deny
8. worktree → メインチェックアウトの Write → deny
9. worktree → メインチェックアウトの NotebookEdit → deny
10. スクラッチパッド（`/private/tmp` / `/tmp`）→ 透過
11. `$HOME/tmp`（`~/tmp/`）→ 透過
12. 親パスに `worktrees` を含むメインチェックアウト → 透過（ガード非作動）
13. メインチェックアウトのサブディレクトリ → 透過（ガード非作動）
14. メインチェックアウトへの symlink 経由 → 透過（ガード非作動）
15. `AI_WORKTREE_EDIT_ACK` bypass → 透過
16. 対象外ツール（Bash）→ 透過
17. 非 git ディレクトリ → 透過
18. 不在 cwd → 透過

## 関連

- `topics/git/branching.md` — worktree 作業のプロンプト規約
- `local/repo-maintenance.md` — 本リポジトリ運用全般（正本と配布先の関係）
- `local/doc-classification-hook.md` — 併存する別 PreToolUse hook の登録手順
