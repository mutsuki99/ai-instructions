# CLAUDE.md (User memory entrypoint)

# core.md を常駐で読み込む（Always-on rules + トピック Index を含む）
@~/.ai-instructions/core.md

# topics/*.md はオンデマンド参照
# core.md 内の Always-on rules にパスが記載されているため、
# 該当する作業が発生した時点で自分で読みに行くこと。

## ユーザーに判断を求める際のルール
- ユーザーに選択・判断を求める場合は `AskUserQuestion` ツールを使うこと。

## Superpowers ドキュメント運用
- specs/plans の出力先: .superpowers/specs/, .superpowers/plans/
- git 管理下に置く（worktree・セッション復旧に必要）
- 作業完了後、ADR に昇格するものは docs/adr/ へ移動し、元ファイルは削除してコミット
