# Review Report v1 拡張スキーマ（reviewing-global-rules Skill 用）

`topics/dev/review-report.md` の `[Review Report v1]` を基底として、
本 Skill 向けに以下のフィールドを軸サブエージェントが返す。

## スキーマ

```yaml
review_report_version: v1
skill: reviewing-global-rules
axis: <consistency|currency|clarity|discipline|efficiency|compatibility|footprint>
generated_at: <ISO 8601 with timezone>  # 例: "2026-05-18T10:00:00+09:00"
findings:
  - id: <axis>-<NNN>                    # 例: "consistency-001"
    file: <相対パス>                    # 例: "core.md", "topics/git/workflow.md"
    line_range: <"L<n>" | "L<n>-L<m>" | "whole">
    severity: <blocker|high|medium|low>
    confidence: <high|medium|low>
    detection_target: <自然言語ラベル>
    summary: <一行要約>
    detail: |
      <根拠・現状記述・問題の説明>
    proposed_actions:
      - <修正方針 1>
      - <修正方針 2>
    adr_candidate: <true|false>
    escalate: <true|false>
    out_of_scope_marker: <true|false>
```

## フィールド意味

- `review_report_version`: スキーマバージョン。本ドキュメントは `v1` を定義する。
- `skill`: 出力元の Skill 名。本 Skill は固定値 `reviewing-global-rules`。
- `generated_at`: 生成時刻。**timezone 必須の ISO 8601**（例: `"2026-05-18T10:00:00+09:00"`）。
- `axis`: サブエージェントの担当軸（軸 ID）。
- `findings[].id`: `<axis>-<NNN>` の通し番号。軸内で一意。
- `findings[].file`: 評価対象ファイルの相対パス。`out_of_scope_marker: true` の場合は対象外パスもありえる。
- `findings[].line_range`: 該当範囲。単一行は `L42`、範囲は `L42-L45`、ファイル全体は `whole`。
- `findings[].severity`: `blocker`（緊急対応）/ `high`（要対応）/ `medium`（要検討）/ `low`（情報提供）。
- `findings[].confidence`: 検出の確信度。`low` の場合は原則 `escalate: true` を付与すべき（特にスコープ外境界の判断が不能なとき）。
- `findings[].detection_target`: 軸プロンプトに列挙された検出対象カテゴリ名（自由記述ラベルでよい）。
- `findings[].summary`: 1 行（80 字目安）要約。
- `findings[].detail`: 根拠・現状記述・問題説明の自由記述。
- `findings[].proposed_actions`: 修正方針候補（1〜3 個）。ファイル書き換えは含まない（書き換えは Skill のスコープ外）。
- `findings[].adr_candidate`: ADR 昇格候補のヒント。Phase 3 でメインが最終判定する。
- `findings[].escalate`: ユーザー個別確認が必要な場合に `true`。確信度 low かつスコープ外境界の判断が不能なときは原則 `true` とする。
- `findings[].out_of_scope_marker`: 評価対象外で検出された所見を別案件としてマーク。`true` の場合 `proposed_actions` は省略可。

## 出力例

```yaml
review_report_version: v1
skill: reviewing-global-rules
axis: consistency
generated_at: "2026-05-18T10:00:00+09:00"
findings:
  - id: consistency-001
    file: core.md
    line_range: L42-L45
    severity: medium
    confidence: high
    detection_target: "タグ妥当性"
    summary: "Always-on rules 内の一部条項にタグの個別明示が無く一括宣言依存になっている"
    detail: |
      `core.md` の Always-on rules 冒頭で「本節は既定で `[invariant]` 扱い」と
      宣言しているが、L42-L45 の条項は他節でしばしば例外 `[verify-first]` 化される
      性質のもの。一括宣言依存のままだと将来の例外追加で漏れやすい。
    proposed_actions:
      - 該当条項に行末タグを個別明示する
      - もしくは「例外時はタグを明示する」運用注記を冒頭に追記する
    adr_candidate: false
    escalate: false
    out_of_scope_marker: false
```

## 親レポートへの統合

メインエージェントは Phase 2 で各軸の YAML を読み取り、Phase 4 で自然言語サマリへ合成する。
YAML 本文はユーザーに直接提示せず、必要に応じて要約形式で会話に提示する。

## 所見ゼロ時の扱い

所見が 0 件でも `findings: []` を含む YAML を必ず返す。
これにより「軸が走った証跡」をメインが Phase 2 で記録できる。
