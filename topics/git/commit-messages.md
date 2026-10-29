# commitの説明

commit messageは、変更の目的と実際の内容が履歴から判断できるように書く。影響と実施した検証・未検証を必要な範囲で示す。

書式はユーザー指定・採用プロジェクトの規約を優先する。それ以外の既定（`[default]`）は、Conventional Commitsの `type(scope): 件名` と日本語本文とし、本文末尾に `Breaking: yes/no`、`Tests: pass/fail/skip`、AIによるコミットには適切な `Co-authored-by:` を置く。

破壊的変更がある場合は、利用者への影響と移行手順を書く。既定書式では `Breaking: yes` と `BREAKING CHANGE:` を併記する。

検証が失敗または未実施の場合は、理由と既存の追跡先（Issue / PR / チケット等）を短く書き、追跡先がなければ未設定と明記する。既定書式では `Tests: fail/skip` で示す。実施していない検証を成功として記述しない。検証の選び方は `topics/dev/tdd.md` に従う。

本文をshellへ渡すときの引数安全、書込み許可とstage対象の選別は `topics/git/write-operations.md` に従う。
