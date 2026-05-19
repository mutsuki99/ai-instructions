# Git 書き込み操作

> 本ファイルは `topics/git/workflow.md` の詳細トピック。読み取り/書き込み操作の分類、書き込み前の安全フロー、`git add` の対象制約を定義する。本ファイルの全節は `[invariant]` 扱い（Git 安全規約）。

## Git コマンドの実行ルール
- 変更を伴う git 操作は「高リスクな書き込み操作」として扱う。
- 読み取りのみ: `git status`, `git diff`, `git log`, `git show`, `git branch`, `git tag`, `git remote -v` など。
- 書き込み: `git add`, `git commit`, `git push`, `git rebase`, `git merge`, `git reset`（オプション次第）など。
- `git merge` / `git rebase` による main 統合は `workflow.md` のマージポリシーに従う。

### 書き込み操作の標準フロー（短縮版）
- 書き込み操作を扱うときは、**まず実行するコマンドをそのまま提示**する。
- その直後に、**事前確認の質問は挟まず**、ツールの承認機能（Claude Code / Codex CLI の Permission 等）で approve 要求へ進む。
- approve が得られなかった場合:
  - コマンドは実行しない。
  - 代わりに、ユーザーが手動実行できるようコマンドを正確に再掲して終了する。
- 承認機能が利用できない状況では、**提案とコマンド提示のみ**行い、実行はしない。

### `git add` ルール（誤追加防止）
- `.gitignore` に従い、不要ファイルをコミット対象にしない。
- `git add` は書き込み操作のため Permission 必須。
- ただし誤追加防止のため、実行前に **追加予定ファイル一覧を提示**する（例: `git status -sb` / `git diff --name-only`）。
- 一覧提示 → `git add ...` コマンド提示 → Permission 要求、の順で行う。
- MCP 利用環境で混入しやすいタスク外差分（例: `.serena/*`）はコミットも破棄もせず無視する。
