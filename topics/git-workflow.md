# Git 運用

## Git 運用

### CLI 入力時のバッククォート（``）事故防止
Markdown のインラインコード表現（バッククォート）を **CLI の引数** に混ぜると、シェルがコマンド置換として解釈し、意図しない実行や本文破壊が起きることがあります。

- **原則**：`git commit -m` / `gh pr create --title/--body` などで、未対策のバッククォートを含む本文を **直接** 渡さない。
- **推奨（安全）**：本文はファイル/標準入力/エディタ経由で渡す（シェル展開を回避する）。
  - git commit: `-F`（file）またはエディタ起動（`-m` を使わない）
  - PR: `--body-file`（ファイル）または Web/エディタ入力
- **やむを得ず引数で渡す場合**：
  - バッククォートは `\`` のように **必ずエスケープ**する。
  - 可能なら **単一引用符**（`'...'`）で囲む（ただし `'` 自体を含む場合は注意）。

安全な例（heredoc のクォートでシェル展開を止める）：
```sh
git commit -F - <<'EOF'
feat(app): 表示の改善

本文中で `code` 表現を使っても安全。

Breaking: no
Tests: pass (ci)
EOF
```

安全な例（PR 本文をファイルで渡す）：
```sh
cat > /tmp/pr-body.md <<'EOF'
## 目的
- 〜

本文中で `code` 表現を使っても安全。
EOF

gh pr create --title "feat(app): 〜" --body-file /tmp/pr-body.md
```

---

### Git / コミットメッセージ（Conventional Commits 日本語運用）
- **コミット本文は日本語**で記述します。複数行可。
- 形式：`type(scope): 件名`（`type` は英小文字、句読点なし）
  - 件名は **~50 文字目安**、本文は **72 桁折り返し**を推奨。
  - `BREAKING CHANGE:`、`Refs: #123` などのキーワードは**英語のまま**。
- 1 行目に簡潔な要約。
- 2 行目以降に目的・背景は必ず残すこと。
- 3 行目以降に補足情報・影響範囲・ロールバック手順など。
- AI エージェントによるコミットであることがわかるように、 `Co-authored-by:` を残すこと。
- 数10行のコメントは視認性が悪くなるので test 結果は残さないこと。最大でも 20 行程度まで。
- コミットする前には必ずテストを通す。

#### 追記必須メタ情報（コミット本文の末尾）
コミット本文の末尾に、次の 2 行を必ず含める（形式固定）。

- `Breaking: yes/no`
- `Tests: pass/fail/skip`（必要なら括弧で最小限の補足: 例 `Tests: pass (make test)`）

記載ルール:
- `Breaking: yes` の場合は、本文内に **`BREAKING CHANGE:`** を必ず併記し、影響と移行手順を書く。
- `Tests: fail/skip` の場合は、理由と追跡先（issue / PR / チケット等）を短く書く。

例：
```
fix: 設定ファイルの権限ミスを修正

背景: Docker コンテナ内で volume mount された設定ファイルのパーミッションが root 固定になっていたため、
CI 実行時に読み取り不能となっていた。
chmod ではなく COPY 時の owner 指定に変更。

Breaking: no
Tests: pass (ci)
```

---

### Git リモート（upstream / origin）の取り扱い
- fork 運用を想定し、**upstream（上流）= origin と決め打ちしない**。
- 上流判定が必要な場合は、まず **`git remote -v`** で確認する（読み取りなので Permission 不要）。
- 判定ルール（原則）:
  - `upstream` という名前の remote が存在すれば、それを上流として扱う。
  - `upstream` が無く `origin` のみの場合は、origin を上流として扱う（単独リポジトリ運用の可能性）。
  - push は **原則 `origin`**。`upstream` への push は明示的な指示がある場合のみ。

---

### ブランチ運用（main / master 直作業禁止 + タスク不一致ブランチ禁止）
- **`main` / `master` ブランチ上で直接作業しない**。
- **今回タスクと無関係なトピックブランチのまま作業を開始しない**。
  - 例: 以前の作業ブランチに乗ったまま別タスクの変更を入れない。
- タスク開始時に、ファイル編集や `git add` の前に次を確認する:
  - `git branch --show-current` で現在ブランチ名を確認する。
  - 現在ブランチが今回タスクの対象ブランチかを確認する（ブランチ名と依頼内容が一致しているか）。
- 現在ブランチが `main` / `master`、または今回タスクと不一致の場合は、
  作業ブランチを作成または切り替えてから着手する。
  - 例: `git switch -c feat/<topic>` / `git switch -c fix/<topic>` / `git switch -c chore/<topic>`
- `main` / `master` 直作業を含め、「このブランチで続ける」指示がユーザーから明示されている場合のみ、例外として継続する。

#### 作業ブランチ作成時の起点ルール（必須）
- 新規の作業ブランチは、**`main` / `master` / ユーザーが指定したリリースブランチ**のいずれかから作成する。
- 指定がない限り、`main`（または既存運用が `master` の場合は `master`）を起点にする。
- 過去タスクの作業ブランチや、今回タスクと無関係なブランチを起点にしない。

#### 作業ブランチ作成前のリモート最新化（必須）
- 作業ブランチ作成前に、起点ブランチのリモート更新状況を確認し、**最新コミットを取り込んでから**分岐する。
- 推奨手順（`upstream` があれば `upstream`、なければ `origin` を利用）:
  1. `git remote -v`
  2. `git fetch <upstream-remote> --prune`
  3. `git switch <base-branch>`
  4. `git pull --ff-only <upstream-remote> <base-branch>`
  5. `git switch -c <work-branch>`

---

### Git コマンドの実行ルール（git add / commit / push / rebase / etc..）
- 変更を伴う git 操作は「高リスクな書き込み操作」。
- 読み取りのみ（Permission 不要）: `git status`, `git diff`, `git log`, `git show`, `git branch`, `git tag`, `git remote -v` など。
- 書き込み（Permission 必須）: `git add`, `git commit`, `git push`, `git rebase`, `git merge`, `git reset`（オプション次第）など。

#### 書き込み操作の標準フロー（短縮版）
- 書き込み操作を扱うときは、**まず実行するコマンドをそのまま提示**する。
- その直後に、**事前確認の質問は挟まず**、Codex の Permission 機能で **approve 要求に進む**。
- approve が得られなかった場合:
  - コマンドは **実行しない**。
  - 代わりに、ユーザーが手動実行できるよう **コマンドを正確に再掲**して終了する。
- Permission が利用できない状況では、**提案とコマンド提示のみ**行い、実行はしない。

#### `git push` 前の上流更新チェック（必須）
- `git push` の直前に、リモート `main` / `master`（起点がリリースブランチならそのリリースブランチも）との差分を確認する。
- リモート側に更新がある場合は、**push 前に必ず rebase** し、コンフリクト解消とテスト再実行を完了させる。
- 推奨手順（`upstream` があれば `upstream`、なければ `origin`）:
  1. `git fetch <upstream-remote> --prune`
  2. `git rebase <upstream-remote>/<base-branch>`
  3. コンフリクト解消後にテストを再実行
  4. 必要に応じて `git push --force-with-lease origin <work-branch>`

---

### Git add ルール（誤追加防止）
- `.gitignore` の内容に従い、不要なファイルはコミット対象にしません。
- `git add` は書き込み操作なので Permission 必須。
- ただし誤追加防止のため、実行前に **追加予定ファイルの一覧を提示**する（読み取りなので Permission 不要）。
  - 例: `git status -sb` または `git diff --name-only`
- 一覧提示 → `git add ...` コマンド提示 → Permission 要求、の順に行う。
- MCP を使っている環境では、タスクと関係のない差分が出やすいため、これらはコミットも破棄もせずに無視すること。
  - .serena/* など。

---
