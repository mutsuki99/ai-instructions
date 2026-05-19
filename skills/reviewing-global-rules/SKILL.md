---
name: reviewing-global-rules
description: Use when periodically reviewing AI-agent global rules (core.md / topics/**/*.md / entrypoints/*.md) for consistency, currency, clarity, discipline, efficiency, compatibility, and footprint axes. Project-specific to the ai-instructions repository — do not deploy globally.
---

# Reviewing Global Rules

ai-instructions リポジトリで管理する AI エージェント向けグローバルルール
（`core.md` / `topics/**/*.md` / `entrypoints/*.md`）を、自然言語レベルで
定期レビューするためのプロジェクト専用スキル。

7 軸の評価を段階起動で実行し、機械チェック（`scripts/check-all.sh`）が
カバーできないドリフトを検出する。

## When to Use

- 一定期間ごとのグローバルルール定期見直し（月次・四半期等）
- 大きなツール挙動変更後（Claude Code / Codex / Superpowers 新版）の追随確認
- インシデント発生後にグローバルルールへの反映漏れを確認したいとき
- `local/global-rule-monitoring.md` の機械監視と組み合わせた自然言語レビュー

## When NOT to Use

- 他プロジェクトでの起動（本 Skill は ai-instructions の内部構造に強く依存）
- プロジェクト固有エンドポイント（`README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**`）のレビュー
- `scripts/**` の Python コードレビュー
- `skills/**` 自体のメタレビュー
- 個別ファイル変更時の単発レビュー（その用途は `topics/dev/review.md` T-1/T-2 を使う）

## Stage Selection（軸選択引数）

軸 ID を空白区切りで指定する。引数なしで全 7 軸実行。

| 軸 ID | 軸名 | プロンプト |
|---|---|---|
| `consistency` | 整合性 | `./consistency-prompt.md` |
| `currency` | 鮮度 | `./currency-prompt.md` |
| `clarity` | 明瞭性 | `./clarity-prompt.md` |
| `discipline` | 規律 | `./discipline-prompt.md` |
| `efficiency` | 効率 | `./efficiency-prompt.md` |
| `compatibility` | 互換性 | `./compatibility-prompt.md` |
| `footprint` | 消費トークン量 | `./footprint-prompt.md` |

未知の軸 ID は警告して abort する。typo を黙って無視するとレビュー漏れの原因になる。

例:
```
/reviewing-global-rules                              # 全 7 軸
/reviewing-global-rules footprint                    # 単軸
/reviewing-global-rules consistency discipline       # 2 軸
```

## Scope

**評価対象（in scope）**:
- `core.md`
- `topics/**/*.md`
- `entrypoints/*.md`

**参照入力（reference inputs。評価対象ではないが評価の根拠として参照）**:
- `policy/checks.json` の `size_limits` / `aggregate_limits` / `must_include` / `forbidden_patterns`
- `policy/global-footprint-baseline.json`
- `scripts/check_global_footprint.py` / `scripts/check-size.py` / `scripts/check-consistency.py` の Phase 0 出力
- `local/scope-contamination-review.md`（discipline 軸）

**評価対象外（out of scope）**:
- `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**` / `docs/**`
- `scripts/**` の Python 実装本体
- `policy/**` の閾値「値」以外の構造
- `skills/**` の中身
- ツール側 SDK の機能調査

評価対象外で発見した所見は Review Report v1 の `out_of_scope_marker: true` でマークし、修正提案も ADR 昇格もしない。別案件として記録のみ。

## Phase Flow

```dot
digraph phases {
    rankdir=TB;
    "Ph.0 Init & Mechanical Snapshot" [shape=box];
    "USER APPROVAL: plan" [shape=diamond style=filled fillcolor=orange];
    "Ph.1 Per-axis Review (parallel)" [shape=box];
    "Ph.2 Merge & Deduplicate" [shape=box];
    "Ph.3 ADR Promotion Triage" [shape=box];
    "USER APPROVAL: ADR candidates" [shape=diamond style=filled fillcolor=orange];
    "Ph.4 Final Report" [shape=box style=filled fillcolor=lightgreen];

    "Ph.0 Init & Mechanical Snapshot" -> "USER APPROVAL: plan";
    "USER APPROVAL: plan" -> "Ph.1 Per-axis Review (parallel)" [label="approve"];
    "USER APPROVAL: plan" -> "Ph.0 Init & Mechanical Snapshot" [label="revise"];
    "Ph.1 Per-axis Review (parallel)" -> "Ph.2 Merge & Deduplicate";
    "Ph.2 Merge & Deduplicate" -> "Ph.3 ADR Promotion Triage";
    "Ph.3 ADR Promotion Triage" -> "USER APPROVAL: ADR candidates";
    "USER APPROVAL: ADR candidates" -> "Ph.4 Final Report";
}
```

### Phase 0: Init & Mechanical Snapshot（メインエージェント）

1. 引数パース。未知の軸 ID は abort。
2. `git branch --show-current` で `main` / `master` でないこと確認。不一致なら作業ブランチへ切替を提案（`core.md` Always-on rules 準拠）。
3. `./scripts/check-all.sh` 実行。失敗時は abort し、機械チェック修正を促す。
4. `git log --since="6 months ago" --oneline -- core.md topics/ entrypoints/` 取得（currency 軸用）。
5. `.gitignore` に `.superpowers/` が含まれていることを確認（一時記録 commit 防止のため）。`[verify-first]`
6. 実行計画（対象ファイル / 選択軸 / 出力先 / ADR 判定方針）を `AskUserQuestion` で承認取得。

### Phase 1: Per-axis Review（並列ディスパッチ）

選択軸の数だけサブエージェントを並列起動する。
Claude Code は `Agent` ツール（subagent_type は `general-purpose`。ファイル読みはメインが貼り付け済みのため不要）、Codex CLI は同等の subagent 起動メカニズム。

**共通入力（全軸へ配布）**:
- 評価対象ファイル本文（メインがテキスト貼り付け）
- Phase 0 の `check-all.sh` 出力(構造化テキスト)
- Phase 0 の `git log` 直近コミット一覧
- `./report-schema.md` の Review Report v1 拡張スキーマ

**軸固有入力**:
- `currency`: `git log` 詳細形式 + 直近インシデントキーワードリスト（任意・メインが抽出）
- `discipline`: `local/scope-contamination-review.md` の D-7 チェックリスト + `policy/checks.json` の `forbidden_patterns`（重複検出回避） + `AGENTS.md` §「新規条項追加時の分類指針」
- `efficiency`: `check-size.py` 出力詳細 + `size_limits` 値
- `compatibility`: `entrypoints/` 配下のファイル本文を分離掲載（相互比較を容易にするため）
- `footprint`: `check_global_footprint.py` 出力 + `global-footprint-baseline.json` + `size_limits` / `aggregate_limits` 全値
- `consistency` / `clarity`: 共通入力のみ

**サブエージェントの責務**:
- 軸の検出対象に該当する所見を列挙
- Review Report v1 形式で構造化出力
- 確信度（high/medium/low）を所見ごとに付与
- 修正方針候補を 1〜3 個提案（ファイル書き換えはしない）
- 確信度 low かつスコープ判断不能な所見に `escalate: true`

**サブエージェント禁止事項**:
- ファイル書き換え、コミット、破壊的操作
- 自分の軸以外の所見を返すこと（他軸の領分に侵入しない）
- ツール側 SDK の調査

### Phase 2: Merge & Deduplicate（メインエージェント）

1. 同一ファイル・同一行範囲・同一原因の所見を 1 件に統合（複数軸が同じ症状を別観点から指摘するのは正常。レポート上は統合）。
2. 軸別の一時記録ファイルを書き出す: `.superpowers/reviews/<YYYY-MM-DD>-<axis>.md`
3. 統合レポート（軸横断サマリ）を組み立てる。

### Phase 3: ADR Promotion Triage（メインエージェント）

**ADR 昇格候補の判定基準**（いずれかに該当）:
- 閾値の変更を伴う（footprint 軸の size_limits 等）
- 評価軸自体の見直しを伴う
- 配置方針の大規模変更を伴う（常駐 ↔ オンデマンド再配置）
- ルール本文の方針変更を伴う（条項の削除・統廃合）

**ADR 昇格しない**:
- 個別の文言修正（clarity 軸の単発指摘）
- 1 行程度の追加・削除
- 既存方針内のリファクタリング

抽出した ADR 昇格候補をユーザーへ提示し、`AskUserQuestion` で「ADR 起票タスクを別途開始するか」確認する。本 Skill では ADR 草稿生成は行わない。

### Phase 4: Final Report（メインエージェント）

会話内で以下を提示:
- 実行軸ごとの所見件数・主要発見
- 一時記録ファイルへのパス一覧
- ADR 昇格候補の一覧
- スコープ外として記録された所見の件数
- 推奨される次アクション（修正コミット / ADR 起票 / 閾値変更 / baseline 更新）

レポートのファイル化はしない（軸別の一時記録ファイルは別途存在）。

## Sub-agent Dispatch Rules

1. **コンテキストはテキスト貼り付け**: サブエージェントにファイル読みはさせない。
2. **モデル選択**: 全軸 capable（自然言語レビューに判断力が必要）。
3. **並列起動**: 複数軸選択時は並列実行。軸間に依存はない。
4. **エスカレーション**: `escalate: true` フラグ付きの所見はユーザーに個別確認。

## Output Conventions

- **言語**: 日本語。ファイルパス・コマンド・タグ等は英語/ASCII。
- **報告形式**: Review Report v1（`./report-schema.md` に準拠）。
- **一時記録**: `.superpowers/reviews/<YYYY-MM-DD>-<axis>.md`（`.gitignore` 配下、commit 対象外）。
- **ファイル書き換え**: 本 Skill では行わない（レビューに留める）。
- **ADR**: 本 Skill 内で生成しない。Phase 3 で候補抽出のみ。

## Prompt Templates

- `./consistency-prompt.md` — 整合性軸サブエージェント
- `./currency-prompt.md` — 鮮度軸サブエージェント
- `./clarity-prompt.md` — 明瞭性軸サブエージェント
- `./discipline-prompt.md` — 規律軸サブエージェント（D-7 内包）
- `./efficiency-prompt.md` — 効率軸サブエージェント
- `./compatibility-prompt.md` — 互換性軸サブエージェント
- `./footprint-prompt.md` — 消費トークン量軸サブエージェント
- `./report-schema.md` — Review Report v1 拡張スキーマ
