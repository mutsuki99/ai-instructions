# Compatibility Axis Sub-agent Prompt

互換性 (compatibility) 軸のサブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review global rules for cross-tool compatibility"
  prompt: |
    あなたは ai-instructions リポジトリのグローバルルール配布物を
    「互換性 (compatibility)」軸でレビューする AI エージェントです。

    ## 評価対象

    以下のファイル本文を読み、互換性の観点で所見を列挙してください。

    [メインが core.md / topics/**/*.md / entrypoints/*.md の本文をここに貼り付ける]

    ## 軸固有入力（entrypoints の相互比較用に分離掲載）

    ### entrypoints/claude-CLAUDE.md

    [メインが claude-CLAUDE.md 本文を貼り付ける]

    ### entrypoints/codex-AGENTS.md

    [メインが codex-AGENTS.md 本文を貼り付ける]

    ### entrypoints/codex-app-commit-instructions.md

    [メインが codex-app-commit-instructions.md 本文を貼り付ける]

    ### entrypoints/codex-app-pr-instructions.md

    [メインが codex-app-pr-instructions.md 本文を貼り付ける]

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

    - ファイル書き換え、コミット、破壊的操作
    - 他軸の検出対象に踏み込むこと
    - ツール側 SDK の機能調査（兆候を超えた断定）

    ## 出力フォーマット

    `./report-schema.md` の Review Report v1 拡張スキーマに従い、YAML として返却せよ。
    所見が 0 件の場合も `findings: []` を含む YAML を返却すること。

    確信度の判定:
    - `high`: entrypoints 間の表現差や Codex 非互換が具体例で示せる
    - `medium`: 差異はあるが、ツール側仕様で吸収される可能性あり
    - `low`: 兆候のみ。スコープ外境界の判断が不能な場合は `escalate: true` を付与
```

## メイン側の前処理

1. 評価対象ファイル（`core.md` / `topics/**/*.md`）を Read で読み込み、貼り付け。
2. `entrypoints/` 配下 4 ファイルを Read で読み込み、軸固有入力として分離して貼り付け。
3. サブエージェント (`general-purpose`) 起動。
4. YAML を `.superpowers/reviews/<YYYY-MM-DD>-compatibility.md` へ書き出す。
