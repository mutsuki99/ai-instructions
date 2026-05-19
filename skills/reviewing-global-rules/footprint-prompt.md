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

    ## 軸固有入力（評価の根拠 / read-only）

    以下の数値・閾値情報は、メインから Phase 0 step 6 で取得済み、または
    **Read ツールで `policy/global-footprint-baseline.json` および
    `policy/checks.json` を読んで取得**する。**baseline は比較基準として
    固定し、書き換えない**。

    ### baseline metrics (read-only、過去 snapshot)

    [メインが `policy/global-footprint-baseline.json` の `files` 部分を
     貼り付ける。ファイル別 lines / token_count の baseline 値]

    ### current metrics (read-only、現在値)

    [メインが Phase 0 step 6 で
     `uv run python -c "from scripts.check_global_footprint import collect_metrics; ..."`
     で取得した JSON の `files` 部分を貼り付ける]

    ### delta = current - baseline

    [メインが算出した差分一覧（ファイル名、lines_delta、token_count_delta）。
     差分のあるファイルのみリストする]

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
    所見が 0 件の場合も `findings: []` を含む YAML を返却すること。可能なら `run_status: ok` と `files_read: [<実際に Read したファイルパス>, ...]` を併記する（Phase 2 の検証精度向上のため）。

    `detection_target` には「トークン絶対値」「size_limits 閾値」「baseline 鮮度」
    「チェックスクリプト過不足」等の軸固有ラベルを記載する。

    確信度の判定:
    - `high`: 数値的根拠あり（閾値超過、baseline と current の乖離が明確に確認可能等）
    - `medium`: 数値的根拠は弱いが、傾向として違和感あり
    - `low`: 直感のみ。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）

    **重要**: baseline と current に差分があった場合は所見として「baseline 更新候補」を
    `proposed_actions` で報告すること。**baseline.json 自体は書き換えない**
    （Skill が footprint drift の検出対象を自分で消さないため）。
```

## メイン側の前処理

1. 評価対象ファイル本体は本軸では Read 不要（baseline + current metrics で代替）。サブエージェントが内容密度を確認したい場合は自ら Read する。
2. Phase 0 step 6 で取得した **baseline metrics**（baseline.json の files 部分）を貼り付け。
3. Phase 0 step 6 で `collect_metrics()` で取得した JSON の `files` 部分（**current metrics**）を貼り付け。
4. Phase 0 step 6 で算出した **delta**（current - baseline）を貼り付け。
5. `policy/checks.json` の `size_limits` / `aggregate_limits` を貼り付け（サブエージェントが Read で取得することも可）。
6. サブエージェント (`general-purpose`) を `run_in_background: true` で起動。
7. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-footprint.md` へ書き出す（秒精度で同日再実行を分離）。**baseline.json 自体は書き換えない**。
