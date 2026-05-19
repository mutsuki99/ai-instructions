# Efficiency Axis Sub-agent Prompt

効率 (efficiency) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review global rules for efficiency (placement and density)"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「効率 (efficiency)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル群を **Read ツール** で読み込み、効率（配置の妥当性と分量配分）の
    観点で所見を列挙してください。テキスト貼り付けは廃止。

    - `core.md`
    - `topics/**/*.md`（`find topics -name '*.md'` で実ファイル一覧を取得）
    - `entrypoints/*.md`（4 ファイル）

    ## 軸固有入力

    ### baseline metrics (read-only、過去 snapshot)

    [メインが `policy/global-footprint-baseline.json` の `files` 部分（ファイル別 lines / token_count）を貼り付ける]

    ### current metrics (read-only、現在値)

    [メインが Phase 0 step 6 で `uv run python -c "from scripts.check_global_footprint import collect_metrics; ..."` で取得した JSON の `files` 部分を貼り付ける]

    ### policy/checks.json の size_limits

    [メインが policy/checks.json の size_limits 配列を貼り付ける]

    ## 検出対象

    1. **常駐配分の妥当性** — `core.md` に置かれている条項のうち、
       「常時ロード」する価値（頻度 × 重要度）に対してサイズが過大なもの
       （`topics/*.md` へ外出ししたほうがコスパが良いもの）
    2. **オンデマンド振り分け漏れ** — `core.md` 内で詳細化されすぎている記述で、
       本来 `topics/*.md` へ外出しすべき箇所
    3. **フットプリント対重要度のコスパ** — 個別ファイルが size_limits 内であっても、
       内容の重要度に対してサイズが過剰／過小なもの
    4. **未活用 topics 検出** — `topics/*.md` のうち、`core.md` の Always-on rules
       や Index から参照されていない、または事実上使われていない可能性のあるファイル

    ## スコープ外

    - 個別文言のリライト → clarity 軸の管轄
    - トークン絶対値の閾値妥当性 → footprint 軸の管轄
    - 内容の古さ → currency 軸の管轄

    ## 評価対象外ファイル

    `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**` / `docs/**` /
    `scripts/**` / `policy/**` / `skills/**` で発見した所見は
    `out_of_scope_marker: true` を付与し、`proposed_actions` は省略してよい。

    ## 禁止事項

    - ファイル書き換え、コミット、破壊的操作（**Read のみ許可**）
    - 他軸の検出対象を**主原因として**返すこと（軸境界に跨る所見は `secondary_axes: [<関連軸>]` で関連報告は許可。他軸が主原因と判断したら `primary_axis: <他軸>` で handoff する）
    - ツール側 SDK の機能調査

    ## 出力フォーマット

    `./report-schema.md` の Review Report v1 拡張スキーマに従い、YAML として返却せよ。
    所見が 0 件の場合も `findings: []` を含む YAML を返却すること。可能なら `run_status: ok` と `files_read: [<実際に Read したファイルパス>, ...]` を併記する（Phase 2 の検証精度向上のため）。

    確信度の判定:
    - `high`: 該当条項のサイズと内容（重要度・頻度）の乖離を具体的に示せる
    - `medium`: 配置に違和感はあるが、代替配置のメリットが大きいとは言い切れない
    - `low`: 直感的な再配置案。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）

    配置変更を含む提案（常駐 ↔ オンデマンド再配置）は `adr_candidate: true` を付与
    することを推奨（メイン側で Phase 3 で最終判定）。
```

## メイン側の前処理

1. 評価対象ファイルパスリストを構築（例: `find core.md entrypoints topics -name '*.md'`）。サブエージェントが自ら Read する設計のため、本文貼り付けは不要。
2. Phase 0 step 6 で取得した baseline metrics（`policy/global-footprint-baseline.json` の files 部分）を貼り付け。
3. Phase 0 step 6 で `collect_metrics()` で取得した JSON の `files` 部分を貼り付け。
4. `policy/checks.json` の `size_limits` を抜粋して貼り付け。
5. サブエージェント (`general-purpose`) を `run_in_background: true` で起動。
6. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-efficiency.md` へ書き出す（秒精度で同日再実行を分離）。
