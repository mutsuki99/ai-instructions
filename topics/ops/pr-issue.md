# PR / Issue 作成・レビュー運用

## PR のサイズと方針
> サイズは `[default]`（プロジェクトで上書き可）。基本方針は `[invariant]`。
- 小≤200行、中201〜400行、401行以上は目的単位の分割を原則検討。機械的変更（lint/rename/generated等）の大差分は本文に理由を示す。依存PRは分けマージ順を示す。 [default]
- 一つの目的に絞り大差分は分割検討。PR前にブランチ名が目的を説明するか確認し、自動採番名は `topics/git/branching.md` でrename/維持判断する。
- タイトルはConventional Commits互換を推奨。本文は下記テンプレが正本で、最低限の概要/背景/仕様/変更/影響/破壊的変更/動作確認を埋める。
- 実装は仕様ソース・AC・必要時の仕様差分を明記。Breaking: yesなら影響・移行・rollbackを具体化。
- テストはコマンド/結果（✅/❌/Skip）を記載し長ログは要約＋参照。レビューは `topics/dev/review.md` T-4、人向け提示は `topics/dev/review-summary.md`。重点観点を先に示す。
- lockfile等の生成物が差分を支配すれば理由を示すか可能なら分割する。

## マージ方式
> `[default]`。
履歴を残すmerge commitを第一選択。プロジェクト/ユーザーが別方式を指定、または作業に比べcommit数が過剰場合は例外。ローカル直接mergeも `--no-ff` を第一選択。

## マージ後のリモートブランチ削除
> `[default]`。
- mergeと削除を一連の作業として計画し、merge承認時に削除対象・影響・コマンドも示す。削除前にマージ済み状態と残すべき理由がないことを read-only で確認。
- default/保護/長期運用branch、未完stacked PRの参照、規約/ユーザー指示/deploy/共同作業で必要なbranchは保持。
- 保持理由・規約・指示がなければマージ済みremoteを削除。可能なら `gh pr merge --delete-branch`。自動削除されなければ再確認して手動削除。
- 保持要否を判断できない場合は削除せず事実/不明点を示し判断を求める。未削除/失敗は理由、削除時はリモート ref が存在しないことを確認した結果を完了報告する。

### PR テンプレ（本文に貼り付けて使用）
> 本節は `[default]` 扱い（テンプレ）。

```
## 概要
-

## 背景
-
-

## 仕様
- 仕様ソース:
- 受け入れ条件:
- 仕様差分（ある場合）:

## 変更点
-
-

## 影響範囲
- 影響: （ユーザー影響 / API互換 / DB互換 / 設定変更 / SLO など該当するもの）
- リスクと対策:

## 破壊的変更
- Breaking: yes/no
-

## 動作確認
- `{実施したテスト/コマンド}` : ✅

## ロールアウト / ロールバック（必要な場合）
- ロールアウト手順:
  -
- ロールバック手順:
  -

## 運用メモ（必要な場合）
- 監視/メトリクス:
- ログ:
- Feature flag:
- マイグレーション:
- Runbook 更新:
```

## AI 作成の明記（PR / Issue / コメント共通）
> `[invariant]`。
AIが生成したPR/Issue本文・レビューコメント・一般コメントすべてを含む。人が編集/投稿する場合も本文末尾に表示する。
- Claude Code: `🤖 Generated with [Claude Code](https://claude.com/claude-code)`
- Codex: `🤖 Generated with Codex`

## 完了報告（PR / Issue 共通）
> `[invariant]`。
PR/Issueの作成・更新時はクリック可能なURLを必ず応答に含める（Markdownリンク/プレーンURL可）。
