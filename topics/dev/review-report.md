# 構造化レビュー記録 [Review Report v1]

> 本ファイルの全節は `[invariant]` 扱い。永続的な Evidence やエージェント間受け渡しが必要な場合だけ読む。

観点とトリガーは `topics/dev/review.md`、会話・PR 向けの形式は `topics/dev/review-summary.md` が正本。

## テンプレ

```text
[Review Report v1]
trigger: T-1 | T-2 | T-3 | T-4
scope: changed_only | comprehensive
target_kind: code | docs | mixed | other
perspectives_applied:
  - C-1, C-2, C-3, C-4, C-5, C-6
  - D-1, D-2, D-3, D-4, D-5, D-6, D-7  # ドキュメント対象時のみ
delegation:
  - task: <作業内容>
    result: <要約>
findings:
  - id: F-001
    perspective: C-1 | D-3 | ...
    location: <file:line または 範囲>
    severity: blocker | high | medium | low
    issue: <説明>
resolved:
  - F-001: <修正概要>
residual:
  - F-xxx: <残った課題と次アクション>
unresolved:
  - <推測で判断できず未確認の項目>
```

## 運用

- `findings` が空でも、適用観点と委譲結果を記録する。
- `blocker` / `high` または residual が残る場合は完了判定せず、次アクションへ引き継ぐ。
- SDD の `review_report_ref:` にはこのブロックまたは保存先を記録し、対象全文は貼り付けない。
