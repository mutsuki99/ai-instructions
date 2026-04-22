# CLAUDE.md (User memory entrypoint)

# core.md を常駐で読み込む（Always-on rules + トピック Index を含む）
@~/.ai-instructions/core.md

# topics/*.md はオンデマンド参照
# core.md 内の Always-on rules にパスが記載されているため、
# 該当する作業が発生した時点で自分で読みに行くこと。

## ユーザーに判断を求める際のルール
> 本節は `[invariant]` 扱い。
- ユーザーに選択・判断を求める場合は `AskUserQuestion` ツールを使うこと。

## Superpowers ドキュメント運用
- specs/plans のデフォルト出力先: `.superpowers/specs/`, `.superpowers/plans/` [default]
- spec/plan を新規作成する前に、現在のプロジェクトの `.gitignore` を確認し、`.superpowers/` が無視対象か確かめる [verify-first]
- 現在のプロジェクトが公開される可能性があると判断した場合、spec/plan にローカルパス・社内識別情報・内部 URL・認証情報を含めない判断を都度行う [verify-first]
- コマンド例はフルパスではなく相対パスまたは汎用パスを優先する [default]
- ADR に昇格するものは `docs/adr/` へ移動し、公開前提で sanitize してからコミット [default]
