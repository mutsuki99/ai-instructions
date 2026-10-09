# Git操作の共通原則

リポジトリ内を書き換える前に、対象repo/worktree、`git branch --show-current`、作業差分を確認する。リポジトリのファイル変更は対象worktree内に限り、別checkoutを指す可能性がある記憶済み・注入済み絶対パスを流用しない。許可されたrepo外成果物の出力は、この制限の対象外とする。read-only確認だけの作業では、branchの作成や切替を要求しない。

変更・同期・公開に使う基準branchとremoteは、現在のリポジトリ設定とユーザー・プロジェクトの指示から確認する。`main`、`master`、`origin`、`upstream`を一律の名前や役割とみなさず、fetch、pull、rebase等を常に要求しない。対象ref、作業差分、共有状態を確かめ、履歴変更やrefの削除はその操作を明示的に許可された範囲で行う。共有・長期運用中・未完了の依存作業に使うrefを保護し、削除対象や状態が不明なら削除しない。

コマンドは実際の副作用を見て判断する。実行ファイル、wrapper、引数、script、redirect、shell展開が対象や変更をどう変えるか確認し、ツール固有の許可方法と制約に従う。コマンドの名前、wrapper、引数順、shell構文を許可境界の迂回に使わない。コマンド文字列はコードとして扱い、動的値を安全に引用して意図しない展開・対象変更を防ぐ。特定のprefix、引数順、環境変数配置、複合コマンドの一律形式は要求しない。

branchの選定・作成・初回rename・remote refの扱いは `topics/git/branching.md`、書込み許可と選択stageは `topics/git/write-operations.md` に従う。commit説明は `topics/git/commit-messages.md` を参照する。
