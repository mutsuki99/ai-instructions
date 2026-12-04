# reviewing-global-rules Skill 用スキーマ

本skill専用の構造化スキーマとして、
本 Skill 向けに以下のフィールドを軸サブエージェントが返す。

> 定期見直し用途の必須最小フィールドは `axis` / `findings`。
> `adr_candidate` / `escalate` / `out_of_scope_marker` / `related` 等はSkill固有の補助情報。
> 引継ぎに必要な場合は `unresolved` / `delegation` を optional に追加してよい。

## スキーマ

```yaml
review_report_version: v1
skill: reviewing-global-rules
axis: <consistency|currency|clarity|discipline|efficiency|compatibility|footprint|cross-scope>
generated_at: <ISO 8601 with timezone>  # 例: "2026-05-19T10:00:00+09:00"
task_difficulty: <low|medium|high>       # optional: 担当の難易度
requested_model: <model ID or tier>      # optional: 起動時に指定したモデル
requested_reasoning_effort: <setting>    # optional: 起動時に指定した推論設定
run_status: <ok|partial|failed>          # optional: 軸サブエージェントの実行成否
files_read: [<path>, ...]                # optional: サブエージェントが Read したファイル
findings:
  - id: <axis>-<NNN>                     # 例: "consistency-001"。軸内で一意。
    file: <相対パス>                     # cross-scope 以外は必須
    line_range: <"L<n>" | "L<n>-L<m>" | "whole">  # cross-scope 以外は必須
    relationship_id: <登録 ID または候補 ID>      # cross-scope では必須
    subjects:                             # cross-scope では必須
      - scope: <global|template>
        file: <相対パス>
        line_range: <"L<n>" | "L<n>-L<m>" | "whole">
    transfer_action: <sync_to_global|sync_to_template|keep_difference|remove_from_global|remove_from_template|register_relationship|split_relationship>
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
    related: [<axis>-<id>, ...]          # optional: マージ後に Phase 2 で記入される軸横断リンク
    primary_axis: <axis>                 # optional: 主原因が自軸なら自軸 ID、他軸主原因なら handoff 先
    secondary_axes: [<axis>, ...]        # optional: 同一所見が関係する他軸
```

## フィールド意味

- `review_report_version`: スキーマバージョン。本ドキュメントは `v1` を定義する。
- `skill`: 出力元の Skill 名。本 Skill は固定値 `reviewing-global-rules`。
- `generated_at`: 生成時刻。**timezone 必須の ISO 8601**（例: `"2026-05-19T10:00:00+09:00"`）。
- `task_difficulty` (optional): 割り当てられた作業の難易度。
- `requested_model` / `requested_reasoning_effort` (optional): 起動時の指定値。実行結果から取得できない場合に、実効値を推測して書かない。必要ならコントローラーが一時記録のヘッダーへ追記する。
- `axis`: サブエージェントの担当軸（軸 ID）。
- `run_status` (optional): 軸サブエージェントの実行成否。`ok` / `partial`（一部ファイル未読等） / `failed`。Phase 2 のマージで「軸が走ったが空 findings」「軸が失敗で空 findings」を区別するのに使う。
- `files_read` (optional): サブエージェントが実際に Read したファイルパス一覧。検証目的（評価対象範囲の証跡）。
- `findings[].id`: `<axis>-<NNN>` の通し番号。軸内で一意。
- `findings[].file`: 評価対象ファイルの相対パス。`out_of_scope_marker: true` の場合は対象外パスもありえる。
- `findings[].line_range`: 該当範囲。単一行は `L42`、範囲は `L42-L45`、ファイル全体は `whole`。
- `findings[].relationship_id`: cross-scope 所見が属する relationship。未登録重複では候補 ID。
- `findings[].subjects`: cross-scope の根拠となる global/template の複数箇所。
  登録・契約不備で片側しかない場合は1件でもよい。
- `findings[].transfer_action`: 意味の同期方向、差分維持、転記削除、登録追加、関係分割の提案。
- `findings[].severity`: `blocker`（緊急対応）/ `high`（要対応）/ `medium`（要検討）/ `low`（情報提供）。
- `findings[].confidence`: 検出の確信度。`high` / `medium` / `low`。
- `findings[].detection_target`: 軸プロンプトに列挙された検出対象カテゴリ名（自由記述ラベルでよい）。
- `findings[].summary`: 1 行（80 字目安）要約。
- `findings[].detail`: 根拠・現状記述・問題説明の自由記述。
- `findings[].proposed_actions`: 修正方針候補（1〜3 個）。**評価対象ファイルへの具体的な修正提案を含めてよい**（例: 「該当行を `X` に書き換える」「セクションを別ファイルへ移管する」）。ただし Skill 自身は実際の書き換え操作を行わず、提案までに留める。書き出しが許容されるのは `.superpowers/reviews/` 配下の一時記録のみ（メイン Phase 2 の責務）。
- `findings[].adr_candidate`: ADR 昇格候補のヒント。Phase 3 でメインが最終判定する。
- `findings[].escalate`: ユーザー個別確認が必要な場合に `true`。**確信度 `low` 単独では原則 false。`low` かつ「自軸／他軸／スコープ外」の境界判断が明確に不能な場合のみ `true`** とする（low 全件への自動付与は避ける）。
- `findings[].out_of_scope_marker`: 評価対象外で検出された所見を別案件としてマーク。`true` の場合は原則として `adr_candidate: false`、`escalate: false`、`proposed_actions: []`（省略可）とする。
- `findings[].related` (optional): Phase 2 マージで軸横断の同根所見をリンクするために記入される軸別 ID リスト。サブエージェントが先に他軸との関連を示したい場合も任意に記入してよい。
- `findings[].primary_axis` (optional): 主原因の軸。自軸が主原因なら自軸 ID、他軸が主原因と判断する場合は他軸 ID を入れて handoff として扱う。
- `findings[].secondary_axes` (optional): 同一所見が関係する他軸 ID のリスト。「自分の軸が主だが他軸でも検出されうる」と判断したときに記入する。これにより Phase 2 でのマージ精度が上がる。

### 確信度判定の運用基準

各軸プロンプトで定義する具体的な判定基準と整合させる:

- `high`: 該当箇所を 1 行特定でき、検出対象に明確に該当する客観的根拠あり
- `medium`: 該当箇所は特定できるが、解釈次第で別意図とも読める
- `low`: 兆候はあるが裏付けが弱い。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）

### severity の運用目安

- `blocker`: 評価対象ファイルが現状で使用不能 / 重大な誤動作を引き起こす
- `high`: 実行時に明確な問題が起きうる、または ADR 級の構造問題
- `medium`: 解釈分岐・重複・整合性で実害が出うる
- `low`: 表現の細部・将来リスクの記録

## 出力例

```yaml
review_report_version: v1
skill: reviewing-global-rules
axis: consistency
generated_at: "2026-05-19T10:00:00+09:00"
run_status: ok
files_read:
  - core.md
  - topics/dev/review.md
  - topics/dev/doc-lifecycle.md
findings:
  - id: consistency-001
    file: core.md
    line_range: L42-L45
    severity: medium
    confidence: high
    detection_target: "タグ妥当性"
    summary: "Always-on rules 内の条項に [verify-first] タグが部分的にしか付与されておらず判定基準が不明確"
    detail: |
      core.md L21 で「本節は既定で [invariant] 扱い」と宣言されているが、
      L42-L45 の一部条項は環境状態に依存するため [verify-first] が必要。
      行末タグの有無で判定するには冒頭宣言と個別タグの併用ルールが必要。
    proposed_actions:
      - 該当条項に行末タグ [verify-first] を個別明示する
      - もしくは「環境依存条項は冒頭宣言から除外する」運用注記を追記
    adr_candidate: false
    escalate: false
    out_of_scope_marker: false
    secondary_axes: [discipline]
```

## 親レポートへの統合（Phase 2 マージ規則）

メインエージェントは Phase 2 で各軸の YAML を読み取り、以下の規則で統合する:

1. **マージ対象**: 通常軸は `file` が同一かつ `line_range` が完全一致または部分重複している所見群。cross-scope は同一 `relationship_id` かつ根本原因が同じ所見群。`detection_target` が異なっても根本原因が同じなら統合対象。
2. **代表所見**: マージグループから 1 件を代表に選ぶ（severity が最も高いもの優先、同等なら confidence 順）。
3. **軸横断リンク**: 代表所見の `related` フィールドに、マージで吸収された他軸の所見 ID をリストアップする。
4. **`primary_axis` / `secondary_axes` の参照**: サブエージェントが事前に記入していれば、それを尊重して代表所見を選ぶ。

YAML 本文はユーザーに直接提示せず、Phase 4 で必要に応じて要約形式で会話に提示する。

## 所見ゼロ時の扱い

所見が 0 件でも `findings: []` を含む YAML を必ず返す。
これにより「軸が走った証跡」をメインが Phase 2 で記録できる。
さらに `run_status: ok` も併記すると「軸の実行が成功して 0 件だった」のか「失敗で 0 件だった」のかを区別できる。

## 不正出力時の扱い

サブエージェント出力の不正は 2 種に分けて処理する:

### parse 不能 / 必須フィールド欠落 → `failed` + 再ディスパッチ

YAML として parse 不能、または `axis` / `findings` が欠落している場合（parse 不能なら出力 YAML 内に `run_status` を書けないため、メインが外形的に判定する）:

1. 該当軸を `run_status: failed` 扱いとしてメイン側で記録
2. 修正方針を添えて同一軸で再ディスパッチを試みる
3. 2 回失敗したらユーザーにエスカレートする

cross-scope では各所見の `relationship_id` / `subjects` / `transfer_action` も必須。
欠落時は同じく `failed` として再ディスパッチする。

### 値域外 → `partial` + 記録のみ

`severity` / `confidence` / `primary_axis` / `secondary_axes` の値域外（例: `severity: warning`、未知の軸 ID 等）は parse 可能だが規約違反とみなし、`run_status: partial` で記録し再ディスパッチはしない。所見自体は採用し、後続の Phase 2 マージでメインが値域を補正する。
