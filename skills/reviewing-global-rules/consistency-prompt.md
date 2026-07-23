# Consistency Axis Sub-agent Prompt

整合性 (consistency) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review global rules for consistency drift"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「整合性 (consistency)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル群を **Read ツール** で読み込み、整合性の観点で所見を列挙してください。テキスト貼り付けは廃止（全評価対象ファイル × 軸数のトークン爆発回避）。

    - `core.md`
    - `topics/**/*.md`（`find topics -name '*.md'` で実ファイル一覧を取得）
    - `entrypoints/*.md`（4 ファイル: claude-CLAUDE.md / codex-AGENTS.md / codex-app-commit-instructions.md / codex-app-pr-instructions.md）

    ## 機械チェック結果（重複検出回避用）

    [メインが Phase 0 の check-all.sh 出力を貼り付ける。consistency 軸では特に
     `[整合性] codex_app_sync` 関連 WARN は機械検出済みのため対象外と明示する]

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
    - global と project-template 間の意味整合 → cross-scope 軸の管轄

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
    - `high`: 該当箇所を 1 行特定でき、矛盾・重複・タグ漏れが明確
    - `medium`: 該当箇所は特定できるが、解釈次第で別意図とも読める
    - `low`: 兆候はあるが裏付けが弱い。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）
```

## メイン側の前処理

1. 評価対象ファイルパスリストを構築（例: `find core.md entrypoints topics -name '*.md'`）。サブエージェントが自ら Read する設計のため、本文貼り付けは不要。
2. Phase 0 の `check-all.sh` 出力から consistency 軸関連の WARN（整合性同期警告等）を抜粋して貼り付ける。
3. サブエージェント (`general-purpose`) を `run_in_background: true` で起動し、YAML 出力を受け取る。
4. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-consistency.md` へ書き出す（Phase 2 で実施、秒精度で同日再実行を分離）。
