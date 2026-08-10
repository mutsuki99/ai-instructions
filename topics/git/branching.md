# Git ブランチ運用

> 本ファイルは `topics/git/workflow.md` の詳細トピック。ブランチ作成判定・分岐前同期・push 前確認・ブランチ整理を定義する。

## Git ブランチ運用

### Git リモート（upstream / origin）の取り扱い
> 本節は `[verify-first]` 扱い（実在 remote の確認が必要）。

- fork 運用を想定し、**upstream（上流）= origin と決め打ちしない**。
- 上流判定が必要な場合は、まず **`git remote -v`** で確認する（読み取りのみ）。
- 判定ルール（原則）:
  - `upstream` という名前の remote が存在すれば、それを上流として扱う。
  - `upstream` が無く `origin` のみの場合は、origin を上流として扱う。
  - push は **原則 `origin`**。`upstream` への push は明示指示がある場合のみ。

### 作業ブランチ作成時の起点ルール（必須）
> 本節は `[verify-first]` 扱い（起点ブランチ名の確認が必要）。

- 新規作業ブランチは、**`main` / `master` / ユーザーが指定したリリースブランチ**のいずれかから作成する。
- 指定がない限り、`main`（既存運用が `master` の場合は `master`）を起点にする。
- 過去タスクの作業ブランチや、今回タスクと無関係なブランチを起点にしない。

### 分岐前のリモート最新化（必須）
> 本節は `[invariant]` 扱い（手順規約）。

- 作業ブランチ作成前に、起点ブランチのリモート更新を取り込んでから分岐する。
- 推奨手順（`upstream` があれば `upstream`、なければ `origin`）:
  1. `git remote -v`
  2. `git fetch <upstream-remote> --prune`
  3. `git switch <base-branch>`
  4. `git pull --ff-only <upstream-remote> <base-branch>`
  5. `git switch -c <work-branch>`

### 自動生成ブランチ名のリネーム（必須）
> 本節は `[invariant]` 扱い（命名規約）。

- AI ツール（Claude Code / Codex 等）の worktree 機能が自動採番するブランチ名は `git log --graph` や PR 一覧の可読性を損なうため、タスク内容を反映した名前へリネームする。
- 判定は正規表現ではなく**意味**で行う。ブランチ名だけで今回のタスクを説明できなければ対象とする（対象例 `claude/sharp-curran-af84f6` / 対象外例 `claude/brew-quarantine-1ea13f`。プレフィックスや hex 接尾辞自体は許容する）。
- 確認点はいずれも実施する: 編集着手前 / 初回 `git push` 直前 / PR 作成直前（`topics/ops/pr-issue.md`）。
- リネームの判断はテンプレート（`feat/*` 等）を機械的に当てず、エージェントが都度判断する。決定時の参考:
  - ユーザーが述べたタスクの性質（feat / fix / docs / chore / refactor 等）
  - プロジェクトの既存ブランチ命名規約（`git branch -a` の観察、直近 PR の命名）
  - プロジェクト規約（`AGENTS.md` / `CLAUDE.md` 等、リポジトリのルートに配置されたルールファイル）が定める命名規則・branching ルール
- 手順:
  1. `git branch --show-current` で現在ブランチ名を取得し、その名前でタスクを説明できるか判定する。
  2. 説明できなければタスク内容と既存命名規約から新ブランチ名を決定する。
  3. `git branch -m <new-name>` でリネームする（worktree ディレクトリ名は変更しない）。
  4. リネーム結果（旧名 → 新名）をユーザーへ事後告知してから作業を続行する。
- 既に push 済みのブランチ:
  - PR 未作成かつ他者が参照していない場合は、`topics/agent/tool-exec-report.md` の手順で明示承認を得てからリネームし、新名を push して旧名のリモートブランチを削除する。
  - PR 作成済み、または他者が参照している場合は名前を維持し、リネームしなかった事実と理由をユーザーへ報告する。
- 適用外:
  - ユーザーが明示的に「このブランチ名で続けて」と指示している場合
  - 既に意味のある名前になっているブランチ（no-op）
- worktree ディレクトリ名（例: `.claude/worktrees/sharp-curran-af84f6/`）は本ルールでは変更対象外。ブランチ名とディレクトリ名が一致しなくなるが運用上の支障はない。

### worktree 内のファイル操作パス（必須）
> 本節は `[invariant]` 扱い（安全規約）。

- worktree で作業中は、ファイル編集（作成・変更）の対象を **worktree ルート配下**に限定する。
- injected context / memory / ツール表示が示す絶対パスは、別チェックアウト（同一リポジトリの他 worktree やメインチェックアウト）を指し得る。これを編集対象へそのまま流用しない。相対パス、または worktree ルート配下の絶対パスを使う。
- 編集直後に `git status` で当該作業ブランチに差分が載ったことを確認する。差分が空なら別チェックアウトを誤操作した疑いがあるため、対象パスを見直す。

### `git push` 前の上流更新チェック（必須）
> 本節は `[invariant]` 扱い（安全規約）。

- `git push` 直前に、リモート `main` / `master`（起点がリリースブランチならそのブランチも）の更新有無を確認する。
- リモート更新がある場合は、**push 前に必ず rebase** し、コンフリクト解消とテスト再実行を完了させる。
- 推奨手順（`upstream` があれば `upstream`、なければ `origin`）:
  1. `git fetch <upstream-remote> --prune`
  2. `git rebase <upstream-remote>/<base-branch>`
  3. コンフリクト解消後にテストを再実行
  4. 必要に応じて `git push --force-with-lease origin <work-branch>`

### 作業完了後のブランチ整理（推奨）
> 本節は `[invariant]` 扱い（安全規約、-D は明示指示時のみ）。

- 作業完了時に `git branch --merged main`（`master` 運用なら `master`）を実行し、マージ済み作業ブランチを確認する。
- 不要なマージ済みブランチは `git branch -d <branch>` で削除する。
- 未マージブランチは削除しない。`git branch -D` はユーザーの明示指示がある場合のみ使う。
- `backup/*` プレフィックスのバックアップブランチも作業完了時の確認対象とする（未マージ ref として作成されるため上記の `git branch --merged` では検出されない）。保持の必要が無いものは `topics/agent/tool-exec-report.md` の構造化質問手順で明示承認を得てから `git branch -D <ref>` で削除する。
