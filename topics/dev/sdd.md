# SDD（仕様駆動開発）

> 全節 `[invariant]`。着手前に `topics/dev/sdd-tier.md` と `topics/dev/sdd-artifacts.md` を読み、対応難易度 Tier・成果物・承認段階を適用する。

## 原則
- 仕様ソース・目的・非対象・制約・AC・未確定事項を確認し、仮定は合意する。
- **必要十分な実装（YAGNI / KISS）**: 仕様・AC・既存契約・risk_notesの具体的品質リスクに追跡できる変更だけを、品質優先度を満たす最も単純な構造で行う。将来の推測だけで未要求の機能・抽象化・互換層・フォールバック・設定を追加しない。
- 仕様外追加は差分を提案し合意後ACへ反映。AC-xxx / TEST-xxxで追跡する。

## 必須フロー
1. 調査しTierを会話で示す。仕様 → implementation-plan → tasksを各ファイル承認または該当段階への明示指示に従い作る。
2. 計画にImplementation Gateを置き、AIのpassとユーザー承認を区別する。
3. tasks初版承認後、`topics/dev/tdd.md` で実装し、各タスク終了時にtasksを更新する。
4. Evidence・必要検証・仕様正本への反映・最終Tier通知を確認する。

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
  - <Review Report v1 参照>
open_issues:
next_actions:
```

## 適用・完了
- バグは再現/回帰AC、新規は観測可能な振る舞い、要件変更は差分を先に定義する。
- 未確定依存の実装は保留し合意した確認タスクを置く。独立した承認済み作業は進められる。再同期は `topics/dev/context-integrity.md`。
- 実行パス・契約・規約の意味に影響しない文書/コメント訂正は簡略化可。意味変更は免除せず、迷えば通常フロー。
- 緊急緩和は事後に仕様差分と回帰条件を残す。調査スパイクはユーザー明示了承時のみ。
- 完了には仕様・AC・検証・変更ファイル・差分理由/影響の追跡と未確定事項の明示が必要。
