# Compatibility Axis Sub-agent Prompt

互換性 (compatibility) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review global rules for cross-tool compatibility"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「互換性 (compatibility)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル群を **Read ツール** で読み込み、互換性の観点で所見を列挙してください。テキスト貼り付けは廃止。

    - `core.md`
    - `topics/**/*.md`（`find topics -name '*.md'` で実ファイル一覧を取得）

    ## 軸固有入力（entrypoints を相互比較のため個別 Read）

    以下 4 ファイルを **個別に Read** し、相互比較せよ。各 entrypoint は同じ
    グローバルルールへの異なる入口だが、Codex App は他者（Codex App）向けに
    転記しており同期ミスのリスクが高い:

    - `entrypoints/claude-CLAUDE.md`
    - `entrypoints/codex-AGENTS.md`
    - `entrypoints/codex-app-commit-instructions.md`
    - `entrypoints/codex-app-pr-instructions.md`

    ## 検出対象

    1. **entrypoints 間同期漏れ** — `claude-CLAUDE.md` / `codex-AGENTS.md` /
       `codex-app-*` の間で、同じ意図のルールが表現差を持ち、片方の更新が
       他方に反映されていない（特に `policy/checks.json` の `codex_app_sync`
       で機械検証されていない自然言語レベルの差異）
    2. **Claude Code 固有表現の Codex 適合性** — `Skill` / `Agent` ツール名等が
       Codex CLI / Codex App で解釈不能 or 別意味になりうる箇所
    3. **Superpowers 表現の optional 化状況** — Superpowers 前提の記述が
       Superpowers 未導入環境で詰まらないように、optional として書かれているか
    4. **ツール挙動差の取り扱い** — Claude Code と Codex で挙動が異なる
       機能（ツール名・引数仕様等）が、両ツール対応の文脈で適切に扱われているか

    ## スコープ外

    - ツール側 SDK 仕様の調査自体（兆候の指摘までで、SDK 確認は責任外）
    - `policy/checks.json` の `codex_app_sync` で機械検証されている `required_keywords`（既出）
    - 個別文言の曖昧さ → clarity 軸の管轄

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
    - `high`: entrypoints 間の表現差や Codex 非互換が具体例で示せる
    - `medium`: 差異はあるが、ツール側仕様で吸収される可能性あり
    - `low`: 兆候のみ。**自軸／他軸／スコープ外の境界判断が明確に不能な場合のみ** `escalate: true` を付与（low 全件への自動付与は避ける）
```

## メイン側の前処理

1. 評価対象ファイル（`core.md` / `topics/**/*.md`）および `entrypoints/` 配下 4 ファイルのパスリストを構築。サブエージェントが自ら Read する設計のため、本文貼り付けは不要。
2. サブエージェント (`general-purpose`) を `run_in_background: true` で起動。
3. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-compatibility.md` へ書き出す（秒精度で同日再実行を分離）。
