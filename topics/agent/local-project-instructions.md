# ローカルプロジェクト指示（エージェント実行規約）

> 本ファイルの規約は `[verify-first]` 扱い。

## 目的
- `CLAUDE.local.md` を、プロジェクト / リポジトリごとの非公開ローカル指示として扱う。
- 通常のプロジェクト指示を置換せず、ローカル環境値や手順を補足するために read-only で読む。

## 適用手順
- プロジェクト指示（`AGENTS.md` / `CLAUDE.md` 等）を読んだ後、最初の実質的アクション前に本節の探索を完了する。
- Codex-managed worktree では、Git 管理外の `CLAUDE.local.md` は `.worktreeinclude` に指定されない限り Local checkout からコピーされない。現在の worktree に無いことだけで、プロジェクト全体にも存在しないと判定しない。
- 探索順は、現在のプロジェクトルート → 現在のリポジトリルート → 同一リポジトリの primary worktree（Codex App の Local checkout）とする。現在の worktree に無い場合は、`git rev-parse --git-common-dir` と `git worktree list --porcelain` で primary worktree の候補を一意に確認する。
- 最初に見つかった `CLAUDE.local.md` を、非公開ローカル環境指示として read-only で読む。
- 全候補に存在しない場合は続行し、内容やローカル値を推測しない。必要な値はユーザーに確認する。
- 同順位の候補が複数ある、primary worktree を一意に決められない、または候補間で内容が競合する場合は結合・推測せず、候補を示してユーザーに確認する。

## Codex discovery との関係
- Codex の自動 discovery は、同階層で `AGENTS.override.md` / `AGENTS.md` / fallback 名のうち最初の 1 ファイルだけを採用する。
- `CLAUDE.local.md` を fallback 名に入れても、同階層に `AGENTS.override.md` や `AGENTS.md` があれば自動では読まれない。
- この規約では、`CLAUDE.local.md` を自動 discovery ではなく、プロジェクト指示読後の read-only 補足として扱う。

## 機密・永続化制約
- `CLAUDE.local.md` の内容はローカル環境固有値（AWS profile 名、ローカルパス、内部 URL 等）を含み得る非公開情報として扱う。
- commit message / PR 本文 / spec / plan / ADR / review report 等の永続化文書へ、ローカル固有値を転記しない。
- ローカル指示が上位のユーザー指示、現在のプロジェクト規約、またはプラットフォームの安全境界と競合する場合は適用せず、競合箇所を示してユーザーに確認する。
