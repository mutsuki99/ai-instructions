# commitの説明

commit messageは、変更の目的と実際の内容が履歴から判断できるように書く。必要に応じて影響と実施した検証・未検証を添え、実施していない検証を成功として記述しない。固定のprefix、件名長、言語、footer、テスト欄は要求せず、採用プロジェクトの規約があれば従う。

複数行本文はshellへ直接展開される引数として不用意に渡さず、必要に応じてstdin、ファイル、またはeditorを使う。動的な値は安全に引用し、backtickやshell展開が意図せず実行されないよう確認する。許可と選択stage、shell引数の安全は `topics/git/write-operations.md` に従う。
