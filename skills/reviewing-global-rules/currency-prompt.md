# Currency Axis Sub-agent Prompt

鮮度 (currency) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review global rules for currency drift"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「鮮度 (currency)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル群を **Read ツール** で読み込み、鮮度の観点で所見を列挙してください。テキスト貼り付けは廃止。

    - `core.md`
    - `topics/**/*.md`（`find topics -name '*.md'` で実ファイル一覧を取得）
    - `entrypoints/*.md`（4 ファイル）

    ## Phase 0 入力

    ### 機械チェック結果（重複検出回避用）

    [メインが check-all.sh 出力をここに貼り付ける]

    ### 直近 6 ヶ月の git log（評価対象ファイルのみ）

    [メインが `git log --since="6 months ago" --oneline -- core.md topics/ entrypoints/` 出力をここに貼り付ける]

    ## 検出対象

    1. **古い記述** — 言及されているツール・コマンド・仕様が現状と乖離
       （例: 廃止されたフラグ、改名されたツール名、現存しないオプション）
    2. **直近インシデント反映漏れ** — git log の直近修正コミットの主旨が
       対応ルールに反映されているか（コミット message と現行条項の乖離）
    3. **死蔵ルール** — 直近 6 ヶ月の git log で該当条項が一切言及・修正
       されていない、かつ実セッションで利用される徴候が薄いルール
       （あくまで heuristic。確信度は medium 以下に留めること）
    4. **ツール挙動変化未追随** — Claude Code / Codex / Superpowers の
       機能変化に追随していない記述

    ## スコープ外

    - ツール側 SDK 仕様の調査自体（兆候の指摘までで、SDK 確認は本軸の責任ではない）
    - 個別文言の曖昧さ → clarity 軸の管轄
    - 配置の効率性 → efficiency 軸の管轄
    - タグ妥当性 → consistency / discipline 軸の管轄

    ## 評価対象外ファイル

    `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**` / `docs/**` /
    `scripts/**` / `policy/**` / `skills/**` で発見した所見は
    `out_of_scope_marker: true` を付与し、`proposed_actions` は省略してよい。

    ## 禁止事項

    - ファイル書き換え、コミット、破壊的操作（**Read のみ許可**）
    - 他軸の検出対象を**主原因として**返すこと（軸境界に跨る所見は `secondary_axes: [<関連軸>]` で関連報告は許可。他軸が主原因と判断したら `primary_axis: <他軸>` で handoff する）
    - ツール側 SDK の機能調査（兆候を超えた断定）

    ## 出力フォーマット

    `./report-schema.md` の Review Report v1 拡張スキーマに従い、YAML として返却せよ。
    所見が 0 件の場合も `findings: []` を含む YAML を返却すること。可能なら `run_status: ok` と `files_read: [<実際に Read したファイルパス>, ...]` を併記する（Phase 2 の検証精度向上のため）。

    確信度の判定:
    - `high`: ツール挙動変化や仕様乖離が確認できる客観的根拠あり
    - `medium`: 兆候はあるが解釈余地あり（特に死蔵ルール判定は medium 以下推奨）
    - `low`: 直感的な違和感のみ。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）
```

## メイン側の前処理

1. 評価対象ファイルパスリストを構築（例: `find core.md entrypoints topics -name '*.md'`）。サブエージェントが自ら Read する設計のため、本文貼り付けは不要。
2. Phase 0 の `check-all.sh` 出力（軸関連 WARN 抜粋）と `git log` 出力を貼り付け。
3. サブエージェント (`general-purpose`) を `run_in_background: true` で起動。
4. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-currency.md` へ書き出す（秒精度で同日再実行を分離）。
