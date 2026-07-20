# SDD（仕様駆動開発）

> 本ファイルの全節は `[invariant]` 扱い（開発手順）。

## 基本方針

- 実装前に仕様ソースと、目的・非対象・受け入れ条件・制約・未確定事項を確認する。
- 不明点を推測で確定せず、暫定仮定は明示して合意を取る。
- 受け入れ条件には `AC-xxx`、対応テストには `TEST-xxx` を付ける。
- 長い作業の仕様状態と再同期は `topics/dev/context-integrity.md` の Canonical Context を使う。短い作業では仕様ソースへの参照で代替できる。

## 必須フロー

1. 仕様ソースを特定し、最小仕様を整理する。
2. 受け入れ条件をテスト観点へ分解する。
3. 次の Implementation Gate を通す。
4. `topics/dev/tdd.md` に従って実装する。
5. Evidence に仕様・テスト・変更点の対応を残す。

### Implementation Gate（実装前）
```text
[Implementation Gate]
target_ac:
  - AC-001
mapped_tests:
  - TEST-001 (for AC-001)
touch_files:
impacted_docs:
  - <path> : <反映方針>
risk_notes:
gate_result: pass/fail
```

### Evidence（実装後）
```text
[Post-Change Evidence]
traceability:
  - AC-001 -> TEST-001 -> <file>
test_results:
review_report_ref:
  - <Review Report v1 のブロック、または参照箇所>
open_issues:
next_actions:
```

## 適用ルール
- **バグ修正**: 再現条件を仕様として固定し、修正後は回帰条件を受け入れ条件に残す。
- **新規実装**: 外部から観測できる振る舞い（API、UI、ジョブ結果など）の受け入れ条件を先に定義する。
- **要件変更**: 既存仕様との差分を先に明文化し、差分に対応するテストを追加・更新する。
- **仕様未確定**: 実装を進めず、先に確認事項をユーザーへ提示する。

## 例外
- ドキュメント・コメント修正など実行パスに影響しない変更は、SDD の必須適用対象外（簡略化可）。判定に迷う場合は通常フローに倒す。
- 緊急障害対応で先に緩和策を入れる場合も、事後に仕様差分と回帰条件を記録する。
- 調査目的のスパイク実装は、ユーザー明示了承がある場合のみ許容する。

## 完了条件

- 仕様ソース、受け入れ条件、テスト結果、変更ファイルを追跡できる。
- 仕様差分がある場合は理由と影響範囲が記録されている。
- 未確定事項を完了扱いしていない。
