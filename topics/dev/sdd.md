# SDD（仕様駆動開発）

> 本ファイルの全節は `[invariant]` 扱い（開発手順）。

## SDD（仕様駆動開発）

### 基本方針
- 実装変更（機能追加・バグ修正）は、**仕様を先に明確化してから実装する**。
- 仕様は最小でも、**目的 / 非対象 / 受け入れ条件 / 制約 / 未確定事項**を定義する。
- 不明点は推測で埋めず、確認質問で解消する。暫定仮定は明示して合意を取る。
- TDD のテストケースは、仕様で定義した受け入れ条件から導出する。
- ロングセッションでは `topics/dev/context-integrity.md` の再同期ルールを適用する。

### 必須フロー（エージェント作業）
1. 仕様ソース（Issue、要求メモ、ADR、会話ログなど）を特定し、参照先を明記する。
2. 仕様を最小単位で整理する（目的・非対象・受け入れ条件・制約・未確定事項）。
3. 受け入れ条件をテスト観点へ分解し、優先順を決める。
4. `topics/dev/tdd.md` に従って Red → Green → Refactor で実装する。
5. 作業報告または PR に、**仕様 ↔ テスト ↔ 変更点**の対応を残す。

### SDD プロトコル
- `Snapshot` → `Implementation Gate` → `Evidence` の順で運用する。Snapshot は開始時・仕様変更時・コンテキスト再同期時に更新し、通常ターンは差分と未解決事項だけを追記する。
- 見出し・キー名・ID 形式（`AC-xxx` / `TEST-xxx`）は以下のテンプレートどおりに固定する。

#### A. Snapshot（開始・仕様変更・再同期時）
以下の形式をそのまま使う。`TBD` のまま実装開始してはいけない。

```text
[SDD Snapshot vN]
spec_source:
goal:
non_goals:
constraints:
acceptance_criteria:
  - AC-001:
  - AC-002:
unresolved:
assumptions:
changed_from_prev:
  - no-change / <delta>
```

#### B. Implementation Gate（実装前）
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

#### C. Evidence（実装後）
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

### 適用ルール
- **バグ修正**: 再現条件を仕様として固定し、修正後は回帰条件を受け入れ条件に残す。
- **新規実装**: 外部から観測できる振る舞い（API、UI、ジョブ結果など）の受け入れ条件を先に定義する。
- **要件変更**: 既存仕様との差分を先に明文化し、差分に対応するテストを追加・更新する。
- **仕様未確定**: 実装を進めず、先に確認事項をユーザーへ提示する。

### 禁止事項
- 仕様ソースが不明なまま実装に着手すること。
- 受け入れ条件を定義せずに「完了」と判断すること。
- 仕様変更を記録せずに実装だけを先行させること。
- 推測で仕様を補完し、確認なしで確定扱いにすること。
- 受け入れ条件 ID（`AC-xxx`）なしの実装着手。

### 例外の扱い
- ドキュメント・コメント修正など実行パスに影響しない変更は、SDD の必須適用対象外（簡略化可）。判定に迷う場合は通常フローに倒す。
- 緊急障害対応で先に緩和策を入れる場合も、事後に仕様差分と回帰条件を記録する。
- 調査目的のスパイク実装は、ユーザー明示了承がある場合のみ許容する。

### 完了条件（Definition of Done）
- 仕様ソースと受け入れ条件が、作業報告または PR で追跡可能である。
- 受け入れ条件に対応するテスト結果が確認できる。
- 仕様差分がある場合、変更理由と影響範囲が記録されている。
- `AC -> TEST -> 変更ファイル` の追跡対応が確認できる。

---
