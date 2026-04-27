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
- spec/plan の出力先・コミット可否はプロジェクト規約に従う [default]
- プロジェクト規約が未定義なら、`.gitignore` で除外されたディレクトリへ出力する [verify-first]
- spec/plan にローカル絶対パス・社内識別情報・内部 URL・認証情報を含めない [invariant]
- コマンド例はフルパスではなく相対パスまたは汎用パスを優先する [default]
- ADR への昇格は、各プロジェクトの ADR 保存先規約に従い、公開可否を判断したうえで sanitize する [verify-first]
