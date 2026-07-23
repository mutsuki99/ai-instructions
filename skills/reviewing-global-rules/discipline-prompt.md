# Discipline Axis Sub-agent Prompt

規律 (discipline) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

本軸は `local/scope-contamination-review.md`（D-7）を**必須サブセット**として内包する。

```
Task tool (general-purpose):
  description: "Review global rules for discipline (scope contamination, taxonomy, boundary)"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「規律 (discipline)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル群を **Read ツール** で読み込み、規律の観点で所見を列挙してください。テキスト貼り付けは廃止。

    - `core.md`
    - `topics/**/*.md`（`find topics -name '*.md'` で実ファイル一覧を取得）
    - `entrypoints/*.md`（4 ファイル）

    ## 軸固有入力

    ### D-7 自然言語チェック（必須サブセット）

    [メインが local/scope-contamination-review.md の §「自然言語チェック（D-7 の問い）」を貼り付ける]

    ### policy/checks.json の forbidden_patterns（重複検出回避）

    [メインが policy/checks.json の forbidden_patterns 配列を貼り付ける]

    上記の機械的検出パターンで既にカバーされる文字列は本軸の対象外。
    **自然言語レベル**の規律違反に集中せよ。

    ### AGENTS.md の §「新規条項追加時の分類指針」

    [メインが AGENTS.md の該当節を貼り付ける]

    ## 検出対象

    1. **D-7 の自然言語チェック 1〜5（必須）**
       - この行は別プロジェクトでも字義どおり真か
       - 固有事実を婉曲表現で持ち込んでいないか
       - タグでスコープを偽装していないか
       - 検出器の盲点を補えているか
       - 過去の同種事象を再発していないか
    2. **タグ妥当性（discipline 視点）** — `[invariant]` / `[default]` / `[verify-first]`
       の付与が分類指針に照らして妥当か（consistency 軸の純粋な漏れ検出より、
       「タグでスコープを偽装している」可能性に注目）
    3. **新規条項分類指針遵守** — `AGENTS.md` の指針に照らして、最近追加された
       条項が `[invariant] / [default] / [verify-first]` のいずれかに正しく分類されているか
    4. **配布物 vs プロジェクト固有の境界** — `topics/` / `core.md` 側に紛れた
       プロジェクト固有事実（D-7 観点と一部重複するが、ここでは「混入の構造」に
       注目し、再発防止策の提案を含める）

    ## スコープ外

    - `policy/checks.json` の `forbidden_patterns` で機械検出される文字列パターン（既出）
    - 個別文言の曖昧さ → clarity 軸の管轄
    - 配置の効率性 → efficiency 軸の管轄
    - global と project-template 間の共有意味・転記方向 → cross-scope 軸の管轄

    ## 評価対象外ファイル

    `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**` / `docs/**` /
    `scripts/**` / `policy/**` / `skills/**` で発見した所見は
    `out_of_scope_marker: true` を付与し、`proposed_actions` は省略してよい。

    ただし、`AGENTS.md` の「新規条項追加時の分類指針」と現行 `core.md` / `topics/`
    の整合性検証で `core.md` / `topics/` 側の所見を出す場合は通常スコープ。

    ## 禁止事項

    - ファイル書き換え、コミット、破壊的操作（**Read のみ許可**）
    - 他軸の検出対象を**主原因として**返すこと（軸境界に跨る所見は `secondary_axes: [<関連軸>]` で関連報告は許可。他軸が主原因と判断したら `primary_axis: <他軸>` で handoff する）
    - ツール側 SDK の機能調査

    ## 出力フォーマット

    `./report-schema.md` の Review Report v1 拡張スキーマに従い、YAML として返却せよ。
    所見が 0 件の場合も `findings: []` を含む YAML を返却すること。可能なら `run_status: ok` と `files_read: [<実際に Read したファイルパス>, ...]` を併記する（Phase 2 の検証精度向上のため）。

    `detection_target` には D-7 のチェック番号（1〜5）またはタグ妥当性・
    分類指針遵守・境界違反などの軸固有ラベルを記載する。

    確信度の判定:
    - `high`: 該当箇所を 1 行特定でき、規律違反が明確（D-7 のチェック番号で示せる）
    - `medium`: 違反候補だが解釈余地あり
    - `low`: 兆候のみ。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）
```

## メイン側の前処理

1. 評価対象ファイルパスリストを構築（例: `find core.md entrypoints topics -name '*.md'`）。サブエージェントが自ら Read する設計のため、本文貼り付けは不要。
2. `local/scope-contamination-review.md` の §「自然言語チェック（D-7 の問い）」を抜粋して貼り付け。
3. `policy/checks.json` の `forbidden_patterns` を抜粋して貼り付け。
4. `AGENTS.md` の §「新規条項追加時の分類指針」を抜粋して貼り付け。
5. サブエージェント (`general-purpose`) を `run_in_background: true` で起動。
6. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-discipline.md` へ書き出す（秒精度で同日再実行を分離）。
