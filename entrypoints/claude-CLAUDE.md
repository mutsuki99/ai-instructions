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
- `.superpowers/` は .gitignore 済み（git 管理外）
- **公開リポジトリ**のため、ローカルパス・社内プロジェクト名をドキュメントに含めないこと
- コマンド例にはフルパスではなく相対パスまたは汎用パスを使用する
- ADR に昇格するものは `docs/adr/` へ移動し、sanitize してからコミット
