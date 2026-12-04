# ローカルプロジェクト指示（エージェント実行規約）

> 本ファイルの規約は `[verify-first]` 扱い。

## 目的
- `CLAUDE.local.md` を、プロジェクト / リポジトリごとの非公開ローカル指示として扱う。
- 通常のプロジェクト指示を置換せず、ローカル環境値や手順を補足するために read-only で読む。

## 適用手順
- 対象プロジェクト内の作業では、プロジェクト指示（`AGENTS.md` / `CLAUDE.md` 等）を読んだ後、最初のプロジェクト固有の調査・判断・操作の前に本節の探索を完了する。プロジェクトに依存しない回答や読解には探索を要求しない。
- worktree を作成するツールが `.worktreeinclude` をサポートする場合でも、Git 管理外の `CLAUDE.local.md` は明示されなければ元の checkout から引き継がれないことがある。現在の worktree に無いことだけで、プロジェクト全体にも存在しないと判定しない。
- 探索順は、現在のプロジェクトルート → 現在のリポジトリルート → 同一リポジトリの primary worktree（元の checkout）とする。現在の worktree に無い場合は、`git rev-parse --git-common-dir` と `git worktree list --porcelain` で primary worktree の候補を一意に確認する。
- 各候補の `CLAUDE.local.md` はパスを直接指定して存在を確認する。再帰探索は行わず、Git ignore 等で省略されるファイル一覧だけで不在と判定しない。
- 最初に見つかった `CLAUDE.local.md` を、非公開ローカル環境指示として read-only で読む。
- 全候補に存在しない場合は続行し、内容やローカル値を推測しない。必要な値はユーザーに確認する。
- 同順位の候補が複数ある、primary worktree を一意に決められない、または候補間で内容が競合する場合は結合・推測せず、候補を示してユーザーに確認する。

## 自動 discovery との関係
- プロジェクト指示の自動 discovery の候補名と優先順位はエージェントごとに異なる。`AGENTS.override.md` / `AGENTS.md` / fallback 名から 1 ファイルだけを採用する実装では、`CLAUDE.local.md` を fallback 名にしても先順位のファイルがあれば読まれない。
- `.worktreeinclude` によるファイルの引継ぎは、その内容が自動で読まれることを保証しない。
- この規約では、特定エージェントの自動 discovery に依存せず、`CLAUDE.local.md` をプロジェクト指示読後の read-only 補足として明示的に読む。

## 機密・永続化制約
- `CLAUDE.local.md` の内容はローカル環境固有値（AWS profile 名、ローカルパス、内部 URL 等）を含み得る非公開情報として扱う。
- commit message / PR 本文 / spec / plan / ADR / review report 等の永続化文書へ、ローカル固有値を転記しない。
- ローカル指示が上位のユーザー指示、現在のプロジェクト規約、またはプラットフォームの安全境界と競合する場合は適用せず、競合箇所を示してユーザーに確認する。
