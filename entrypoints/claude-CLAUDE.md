# CLAUDE.md (User memory entrypoint)

# core.md を常駐で読み込む（Always-on rules + トピック Index を含む）
@~/.ai-instructions/core.md

# topics/*.md はオンデマンド参照
# core.md 内の Always-on rules にパスが記載されているため、
# 該当する作業が発生した時点で自分で読みに行くこと。

## ユーザーに判断を求める際のルール
> 本節は `[invariant]` 扱い。
- ユーザーに選択・判断を求める場合は `AskUserQuestion` ツールを使うこと。
