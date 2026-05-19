# Consistency Axis Sub-agent Prompt

整合性 (consistency) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review global rules for consistency drift"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「整合性 (consistency)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル本文を読み、整合性の観点で所見を列挙してください。

    [メインが core.md / topics/**/*.md / entrypoints/*.md の本文をここに貼り付ける]

    ## 機械チェック結果（重複検出回避用）

    [メインが Phase 0 の check-all.sh 出力をここに貼り付ける]

    上記の機械チェックで既に検出されている観点（参照実在 / forbidden_patterns
    / size_limits 等）は本軸の対象外。**自然言語レベル**の整合性に集中せよ。

    ## 検出対象

    1. **条項間矛盾** — 同じ事象に対し A の条文と B の条文が食い違う規定をしている
    2. **重複・拡散** — 同一規定が複数ファイルに分散しており、片方変更で陳腐化のリスク
       （`core.md` と `topics/*.md` で同じ条項が二重に書かれているケース等）
    3. **タグ妥当性** — `[invariant]` / `[default]` / `[verify-first]` の付与漏れ・誤付与
       （タグ定義は `topics/agent/rule-scope.md` 参照）
    4. **自然言語レベルの参照健全性** — 参照先ファイルは存在するが、参照されている
       当該内容（章・節・条項）が移動・削除されている（機械チェックでは検出不可能）

    ## スコープ外

    - ファイル参照パス自体の機械検証（`scripts/check-consistency.py` で既出）
    - 個別文言の曖昧さ → clarity 軸の管轄
    - 配置の効率性（常駐 vs オンデマンド） → efficiency 軸の管轄
    - 鮮度・古さ → currency 軸の管轄

    ## 評価対象外ファイル

    `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**` / `docs/**` /
    `scripts/**` / `policy/**` / `skills/**` で発見した所見は
    `out_of_scope_marker: true` を付与し、`proposed_actions` は省略してよい。

    ## 禁止事項

    - ファイル書き換え、コミット、破壊的操作
    - 他軸の検出対象に踏み込むこと
    - ツール側 SDK の機能調査

    ## 出力フォーマット

    `./report-schema.md` の Review Report v1 拡張スキーマに従い、YAML として返却せよ。
    所見が 0 件の場合も `findings: []` を含む YAML を返却すること。

    確信度の判定:
    - `high`: 該当箇所を 1 行特定でき、矛盾・重複・タグ漏れが明確
    - `medium`: 該当箇所は特定できるが、解釈次第で別意図とも読める
    - `low`: 兆候はあるが裏付けが弱い。スコープ外境界の判断が不能な場合は `escalate: true` を付与
```

## メイン側の前処理

1. 評価対象ファイル (`core.md`, `topics/**/*.md`, `entrypoints/*.md`) を Read で読み込み、上記プロンプトの該当プレースホルダ位置に貼り付ける。
2. Phase 0 で取得した `check-all.sh` 出力（または該当抜粋）を貼り付ける。
3. サブエージェント (`general-purpose`) を起動し、YAML 出力を受け取る。
4. YAML を `.superpowers/reviews/<YYYY-MM-DD>-consistency.md` へ書き出す（Phase 2 で実施）。
