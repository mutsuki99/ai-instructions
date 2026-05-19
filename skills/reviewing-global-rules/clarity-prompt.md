# Clarity Axis Sub-agent Prompt

明瞭性 (clarity) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review global rules for clarity issues"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「明瞭性 (clarity)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル群を **Read ツール** で読み込み、明瞭性の観点で所見を列挙してください。テキスト貼り付けは廃止。

    - `core.md`
    - `topics/**/*.md`（`find topics -name '*.md'` で実ファイル一覧を取得）
    - `entrypoints/*.md`（4 ファイル）

    ## 機械チェック結果（重複検出回避用）

    [メインが Phase 0 の check-all.sh 出力（軸関連 WARN 抜粋）を貼り付ける]

    ## 検出対象

    1. **曖昧表現** — 「適切に」「必要に応じて」「等」など、解釈余地が広く
       実行時にエージェントが判断に詰まる表現
    2. **二重解釈余地** — 一文が複数の処理を意味しうる構造
       （例: 「A または B を実施し、C する」が「(A または B を実施し C) する」か
       「A、または (B を実施し C) する」か曖昧）
    3. **用語不統一** — 同じ概念が複数語で表現されている
       （例: 「常駐ルール」「常駐」「Always-on rules」が同義かどうか曖昧）
    4. **検証手段欠落** — 「○○せよ」「○○を確認」と書かれているが、
       満たしたことを具体的にどう確認するか（コマンド・参照先）が不明

    ## スコープ外

    - 文体・表記揺れの完全統一（Lint レベル）— 意味解釈に影響するものに絞る
    - 条項間の矛盾 → consistency 軸の管轄
    - 内容の古さ → currency 軸の管轄
    - スコープ汚染 → discipline 軸の管轄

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
    - `high`: 該当表現が解釈分岐を生むことを 1 例で示せる
    - `medium`: 文脈次第で解釈分岐が起きうるが、現状用法では問題ない可能性
    - `low`: 違和感はあるが具体的な分岐例を示せない。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）
```

## メイン側の前処理

1. 評価対象ファイルパスリストを構築（例: `find core.md entrypoints topics -name '*.md'`）。サブエージェントが自ら Read する設計のため、本文貼り付けは不要。
2. Phase 0 の `check-all.sh` 出力（軸関連 WARN 抜粋）を貼り付け。
3. サブエージェント (`general-purpose`) を `run_in_background: true` で起動。
4. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-clarity.md` へ書き出す（秒精度で同日再実行を分離）。
