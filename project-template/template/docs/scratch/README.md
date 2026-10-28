# scratch（一時記録）

探索メモ・検討ドラフト・セッション引継ぎ書を置ける**一時記録層**。
チーム共有のためコミット可能だが、保存・commitは目的・許可・必要性に合わせて選ぶ。作成しただけで一律にcommitしない。恒久性は担保せず、必要なら正本へ昇格し、不要で削除が許可される記録は削除できる。
コミット可のため、秘匿情報（定義は [../conventions/documentation.md](../conventions/documentation.md)）は入れない。

## コミット可否の境界

| 置き場 | コミット | 用途 |
| --- | --- | --- |
| `docs/scratch/`（ここ） | 可 | 次セッション／他者へ**引き継ぐ必要がある**一時記録 |
| `.superpowers/` / `tmp/` | 不可（.gitignore） | 自分のセッション内で完結する一時作業 |

## ルール

- **永続化ドキュメント（spec / design / operation / conventions）や ADR からここを参照してはならない。**
  内容が定着したら永続化ドキュメント／ADR へ**昇格**させ、昇格先を参照する。
- scratch 内の相互参照は自由。
- 引継ぎ書の依頼元・連絡先は、個人名やメールアドレスではなくロール名、公開可能なチーム名、チケット ID / URL で表現する。
- 役目を終え、継続参照が不要で削除が許可される scratch は削除できる。

## 命名（推奨）

- 引継ぎ書: `<topic>-handoff.md`（テンプレート: [`handoff-template.md`](handoff-template.md)）
- 検討メモ: `<topic>-<task>.md`
- 前提・制約の検討: `<topic>-prerequisites.md`
