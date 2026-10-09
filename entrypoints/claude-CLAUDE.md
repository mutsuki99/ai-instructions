# CLAUDE.md (User memory entrypoint)

# core.md を常駐で読み込む（Always-on rules を含む）
@~/.ai-instructions/core.md

# topics/**/*.md はオンデマンド参照
# core.md 内の Always-on rules にパスが記載されているため、
# 該当する作業が発生した時点で自分で読みに行くこと。

## ユーザーに判断を求める際のルール
追加許可が必要なときは `topics/agent/tool-exec-report.md` に従い、判断に必要な影響を説明する。回答方法は利用可能で適切なものを選び、特定の質問UIを許可の条件にしない。
