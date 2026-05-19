# Footprint Axis Sub-agent Prompt

消費トークン量 (footprint) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review token footprint and threshold sanity"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物の
    「消費トークン量 (footprint)」軸でレビューする AI エージェントです。

    ## 評価対象（subjects）

    AI エージェント向けグローバルルール配布物のトークン消費量。
    対象パス: `core.md`, `topics/**/*.md`, `entrypoints/*.md`

    本軸では本文 Read は基本的に不要（行数・トークン数は check_global_footprint.py
    出力で代替）。**内容の密度を確認したい場合は Read ツールで個別ファイルを参照
    してよい**（特に soft 超過ファイルの構造判断）。

    ## 軸固有入力（評価の根拠）

    以下 3 種の数値・閾値情報は、メインから貼り付け済みか、または
    **Read ツールで `policy/global-footprint-baseline.json` および
    `policy/checks.json` を読んで取得**する:

    ### check_global_footprint.py 出力

    [メインが Phase 0 の check_global_footprint.py 出力を貼り付ける]

    ### policy/global-footprint-baseline.json

    [メインが現在の baseline 値を貼り付ける（または Read で取得）]

    ### policy/checks.json の size_limits / aggregate_limits

    [メインが size_limits と aggregate_limits を抜粋して貼り付ける（または Read で取得）]

    ## 検出対象

    1. **現在のトークン絶対値の妥当性** — `core.md` 等が現在のトークン数を
       持つ価値があるか（常時ロード対象に値する密度か）
    2. **size_limits / aggregate_limits 閾値の妥当性** — 現状の閾値設定が
       依然妥当か（古くなっていないか・現実より厳しすぎ／緩すぎないか）
    3. **baseline 値の鮮度** — `policy/global-footprint-baseline.json` の
       baseline 値が直近変更の意図を反映しているか（手動更新漏れがないか）
    4. **チェックスクリプトの過不足兆候** — `check_global_footprint.py` /
       `check-size.py` が**過剰検出 or 検出漏れ**を起こしている兆候
       （ただし提案は「改修すべき」レベルに留め、実装変更は本軸のスコープ外）

    ## 提案カテゴリ（proposed_actions に反映）

    - 閾値変更（soft / hard limit の調整） → `adr_candidate: true` 推奨
    - baseline 更新（意図的変更を反映） → 通常作業として案内、ADR 不要
    - `aggregate_limits` のセット見直し（含めるファイル変更） → `adr_candidate: true` 推奨
    - チェックスクリプトの過不足指摘 → `adr_candidate: false`、別案件マーク

    ## スコープ外

    - `scripts/check-size.py` / `scripts/check_global_footprint.py` の
      **Python コード書き換え提案**（兆候の指摘までで、コード改修は別案件）
    - 内容の古さ・矛盾 → currency / consistency 軸の管轄
    - 配置の妥当性（常駐 vs オンデマンド） → efficiency 軸の管轄
      （ただし「配置を変えるとトークンが減る」観点は本軸でも触れてよい）

    ## 評価対象外ファイル

    `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**` / `docs/**` /
    `skills/**` で発見した所見は `out_of_scope_marker: true` を付与し、
    `proposed_actions` は省略してよい。

    `policy/**` と `scripts/**` は「参照入力」として扱い、所見は「閾値値の妥当性」
    「baseline の鮮度」「チェック過不足兆候」に限定する。

    ## 禁止事項

    - ファイル書き換え、コミット、破壊的操作（**Read のみ許可**）
    - 他軸の検出対象を**主原因として**返すこと（軸境界に跨る所見は `secondary_axes: [<関連軸>]` で関連報告は許可。他軸が主原因と判断したら `primary_axis: <他軸>` で handoff する）
    - `scripts/**` の Python コード改修提案（指摘までで止める）

    ## 出力フォーマット

    `./report-schema.md` の Review Report v1 拡張スキーマに従い、YAML として返却せよ。
    所見が 0 件の場合も `findings: []` を含む YAML を返却すること。

    `detection_target` には「トークン絶対値」「size_limits 閾値」「baseline 鮮度」
    「チェックスクリプト過不足」等の軸固有ラベルを記載する。

    確信度の判定:
    - `high`: 数値的根拠あり（閾値超過、baseline 乖離が check_global_footprint.py 出力で確認可能等）
    - `medium`: 数値的根拠は弱いが、傾向として違和感あり
    - `low`: 直感のみ。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）
```

## メイン側の前処理

1. 評価対象ファイル本体は本軸では Read 不要（行数・トークン数は check_global_footprint.py 出力で代替）。サブエージェントが内容を確認したい場合は自ら Read する。
2. Phase 0 の `check_global_footprint.py` 出力を貼り付け。
3. `policy/global-footprint-baseline.json` の値と `policy/checks.json` の `size_limits` / `aggregate_limits` を貼り付け（サブエージェントが Read で取得することも可）。
4. サブエージェント (`general-purpose`) を `run_in_background: true` で起動。
5. YAML を `.superpowers/reviews/<YYYY-MM-DD>-footprint.md` へ書き出す。
