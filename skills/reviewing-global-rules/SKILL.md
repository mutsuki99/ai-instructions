---
name: reviewing-global-rules
description: Use when periodically reviewing ai-instructions global rules for consistency, currency, clarity, discipline, efficiency, compatibility, footprint, and semantic transfer with project-template. Covers global-only review and cross-scope drift, ownership, and forbidden-transfer checks. Project-specific to the ai-instructions repository — do not deploy globally.
---

# Reviewing Global Rules

ai-instructions のグローバルルールを自然言語レベルで定期レビューし、
`skills/generating-project-docs/project-template/template/` との意味契約も確認するプロジェクト専用スキル。

8 軸の評価を段階起動で実行し、機械チェック（`scripts/check-all.sh`）が
カバーできないドリフトを検出する。

## When to Use

- 一定期間ごとのグローバルルール定期見直し（月次・四半期等）
- 大きなツール挙動変更後（Claude Code / Codex / Superpowers 新版）の追随確認
- インシデント発生後にグローバルルールへの反映漏れを確認したいとき
- `local/global-rule-monitoring.md` の機械監視と組み合わせた自然言語レビュー
- global と project-template の共有意味・責務・転記禁止事項を見直すとき

## When NOT to Use

- 他プロジェクトでの起動（本 Skill は ai-instructions の内部構造に強く依存）
- プロジェクト固有エンドポイント（`README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**`）のレビュー
- project-template 単体を全品質軸でレビューする用途（cross-scope は両者の意味境界だけを扱う）
- `scripts/**` の Python コードレビュー
- `skills/**` 自体のメタレビュー
- 個別ファイル変更時の単発レビュー（その用途は `topics/dev/review.md` を使う）

## Stage Selection（軸選択引数）

軸 ID を空白区切りで指定する。引数なしで全 8 軸実行。
`global` は既存の global 7 軸へ展開するプリセットであり、軸 ID ではない。

| 軸 ID | 軸名 | プロンプト |
|---|---|---|
| `consistency` | 整合性 | `./consistency-prompt.md` |
| `currency` | 鮮度 | `./currency-prompt.md` |
| `clarity` | 明瞭性 | `./clarity-prompt.md` |
| `discipline` | 規律 | `./discipline-prompt.md` |
| `efficiency` | 効率 | `./efficiency-prompt.md` |
| `compatibility` | 互換性 | `./compatibility-prompt.md` |
| `footprint` | 消費トークン量 | `./footprint-prompt.md` |
| `cross-scope` | global/template 意味境界 | `./cross-scope-prompt.md` |

未知の軸 ID は警告して abort する。typo を黙って無視するとレビュー漏れの原因になる。

例:
```
/reviewing-global-rules                              # 全 8 軸
/reviewing-global-rules global                       # global 7 軸
/reviewing-global-rules cross-scope                  # 転記・責務境界のみ
/reviewing-global-rules footprint                    # 単軸
/reviewing-global-rules consistency discipline       # 2 軸
```

## Scope

**global 7 軸の評価対象（in scope）**:
- `core.md`
- `topics/**/*.md`
- `entrypoints/*.md`

**cross-scope 軸の評価対象（in scope）**:
- 上記 global 配布物
- `skills/generating-project-docs/project-template/template/` 配下の Markdown
  （`find skills/generating-project-docs/project-template/template -name '*.md'` で一覧化）
- relationship 登録・契約不備に限り `policy/checks.json` と
  `skills/generating-project-docs/project-template/docs/rule-overlap-map.md`

**参照入力（reference inputs。評価対象ではないが評価の根拠として参照）**:
- `policy/checks.json` の `size_limits` / `aggregate_limits` / `must_include` / `forbidden_patterns`
- `policy/global-footprint-baseline.json`
- `scripts/check_global_footprint.py` / `scripts/check-size.py` / `scripts/check-consistency.py` の Phase 0 出力
- `local/scope-contamination-review.md`（discipline 軸）
- `local/repo-maintenance.md` の cross-scope 確認
- `skills/generating-project-docs/project-template/AGENTS.md`
- `scripts/check-project-template.py --json --allow-review-pending` の snapshot

**評価対象外（out of scope）**:
- `README.md` / `AGENTS.md` / `CLAUDE.md` / `local/**` / `docs/**`
- `scripts/**` の Python 実装本体
- `policy/**` の閾値「値」以外の構造
- `skills/**` の中身
- ツール側 SDK の機能調査

評価対象外で発見した所見は 本Skill専用スキーマの `out_of_scope_marker: true` でマークし、
修正提案も ADR 昇格もしない。cross-scope の契約・登録不備は保守対象なので例外とする。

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

1. 引数パース。`global` は global 7 軸へ展開し、未知の軸 ID は abort。
2. `git branch --show-current` で `main` / `master` でないこと確認。不一致なら作業ブランチへ切替を提案（`core.md` Always-on rules 準拠）。
3. cross-scope 選択時は
   `uv run python scripts/check-project-template.py --json --allow-review-pending` で
   relationship snapshot を取得し、
   `./scripts/check-all.sh --allow-cross-scope-review-pending` を実行する。
   未レビュー digest は WARN として cross-scope 入力へ渡す。それ以外の ERROR は abort。
   cross-scope 非選択時は従来どおり `./scripts/check-all.sh` の ERROR で abort。
4. `git log --since="6 months ago" --oneline -- core.md topics/ entrypoints/` を取得する。
   cross-scope 選択時は `skills/generating-project-docs/project-template/template/`, `policy/checks.json`,
   `skills/generating-project-docs/project-template/docs/rule-overlap-map.md` も履歴対象に加える。
   移設前の履歴も拾うため、同じ `git log` に旧パスの `project-template/template/` と
   `project-template/docs/rule-overlap-map.md` を併記する。
5. `.gitignore` に `.superpowers/` および `.codex/` が含まれていることを確認（一時記録と Codex 配置の commit 防止のため）。`[verify-first]`
6. **軸固有 metrics 取得**（efficiency / footprint 軸選択時のみ必須。**read-only**）:
   - **baseline metrics** (read-only、過去 snapshot): `policy/global-footprint-baseline.json` を Read。**書き換え禁止**（baseline は比較基準として固定する）
   - **current metrics** (read-only、現在値): 以下のコマンドで JSON 取得する（LLM 推測ではなく既存スクリプトの関数を呼ぶ）:
     ```sh
     uv run python -c "from scripts.check_global_footprint import collect_metrics; import json; print(json.dumps(collect_metrics(), ensure_ascii=False, indent=2))"
     ```
     baseline.json と同じ構造の JSON が標準出力される（`model` / `files` / `groups`）
   - **delta**: メインが `current - baseline` を計算し、差分のあるファイル一覧（ファイル名、`lines_delta`、`token_count_delta`）を軸入力に含める
   - `policy/checks.json` の `size_limits` / `aggregate_limits` を Read → efficiency / footprint 軸の閾値根拠
   - **baseline 自動更新は禁止**: `scripts/update_global_footprint_baseline.py` を Phase 0 内で実行しない。差分があれば footprint 軸の所見として「baseline 更新候補」を `proposed_actions` で報告する（footprint drift の検出対象を Skill が自分で消さないため）
   - 上記コマンドが失敗する / 必要な metrics が取得できない場合は該当軸を abort（軸入力が空のまま実行すると false negative を生む）
   - **環境制約**: `uv` の cache 初期化に書き込みが必要なため、完全 read-only sandbox では失敗しうる。失敗時は該当軸（efficiency / footprint）をスキップして他軸の評価を継続する
7. 実行計画（対象・選択軸・担当のモデルと推論設定・一時出力先・ADR 判定方針）を `AskUserQuestion` で承認取得。追加の統合担当を使う条件とモデルも含め、計画外なら起動前に再承認を得る。

> **並列実行**: step 1〜6 は独立に並列実行可能（git branch / check-all.sh / git log / .gitignore verify / metrics 取得）。step 7 のみ前段完了後に発火する。

### Phase 1: Per-axis Review（並列ディスパッチ）

選択軸の数だけサブエージェントを並列起動する。
Claude Code は `Agent` ツールを `run_in_background: true` で並列ディスパッチし、完了通知を順次受信する（subagent_type は `general-purpose`、Read 権限あり）。Codex CLI は同等の subagent 起動メカニズムを使用（並列実行のセマンティクスはツール依存。並列起動が不可能な場合は逐次実行に降格してよい）。

> **ツール用語の補注**: 本 SKILL.md は Claude Code 寄りの語彙（`Agent` / `Skill` / `AskUserQuestion` / `run_in_background`）を使用している。Codex CLI / Codex App では:
> - `Agent` ツール → 同等の subagent 起動メカニズム（無ければ逐次実行）
> - `AskUserQuestion` → テキスト出力での明示質問
> - `run_in_background` → ツールの async サポート有無に依存（無ければ逐次）
> ツール非対応で実行不能な手順がある場合、ユーザーに明示してから進行する。

**共通入力（global 7 軸へ配布）**:
- 評価対象ファイルパスリスト（`core.md`, `topics/**/*.md`, `entrypoints/*.md`）。サブエージェントは Read ツールで自ら本文を読み込む（テキスト貼り付けは廃止: ファイル数 × 軸数のトークン爆発回避）
- Phase 0 の `check-all.sh` 出力（**軸別に関連 WARN を抜粋して強調**することを推奨。例: footprint 軸には size_limits 関連 WARN、compatibility 軸には codex_app_sync 関連 WARN を強調）
- Phase 0 の `git log` 直近コミット一覧
- `./report-schema.md` の 本Skill専用スキーマへの参照

**軸固有入力**:
- `currency`: `git log` 詳細形式 + 直近インシデントキーワードリスト（任意・メインが抽出）
- `discipline`: `local/scope-contamination-review.md` の 配布スコープ チェックリスト + `policy/checks.json` の `forbidden_patterns`（重複検出回避） + `AGENTS.md` §「新規条項追加時の分類指針」
- `efficiency`: Phase 0 step 6 で取得した baseline metrics + current metrics + `size_limits` 値 + `check-all.sh` の関連 WARN 抜粋
- `compatibility`: `entrypoints/` 配下のファイルパスを分離掲載（サブエージェントが Read で相互比較）
- `footprint`: Phase 0 step 6 で取得した baseline metrics + current metrics + delta + `size_limits` / `aggregate_limits` 全値 + `check-all.sh` の関連 WARN 抜粋
- `consistency` / `clarity`: 共通入力のみ
- `cross-scope`: checker JSON snapshot + global/template の Markdown 一覧 +
  `local/repo-maintenance.md` + `skills/generating-project-docs/project-template/AGENTS.md` +
  `skills/generating-project-docs/project-template/docs/rule-overlap-map.md`

**サブエージェントの責務**:
- 渡されたファイルパスリストを Read ツールで読む
- 軸の検出対象に該当する所見を列挙
- 本Skill専用スキーマで構造化出力（`run_status` / `files_read` を含めて返却推奨）
- 担当の難易度・指定モデル・推論設定と、実際に確認した範囲を返す
- 確信度（high/medium/low）を所見ごとに付与
- **評価対象ファイルへの**修正方針候補を 1〜3 個提案（書き換え自体は行わない）
- cross-scope 所見では `relationship_id` / `subjects` / `transfer_action` を返す
- 確信度 low **かつ**「自軸／他軸／スコープ外」の境界判断が**明確に不能**な所見にのみ `escalate: true`（low 全件への自動付与は避ける）
- 軸境界に跨る所見は、自軸が主原因（primary_axis）と判断できれば自軸で報告し、`secondary_axes: [<関連軸>]` フィールドで関連軸を示してよい。逆に他軸が主原因と判断したら `primary_axis: <他軸>` を付けて handoff する

**サブエージェント禁止事項**:
- **評価対象ファイル**の書き換え、コミット、破壊的操作（**Read のみ許可**。`.superpowers/reviews/` への一時記録書き出しはメインの責務）
- 自分の軸の検出対象に該当しない所見を「主原因として」返すこと（secondary_axes 経由の関連報告は許可）
- ツール側 SDK の調査

### Phase 2: Merge & Deduplicate（メインエージェント）

1. **入力検証と保存** — 各軸の出力を受領したら以下で検証し、機密を除いた所見と担当・対象版・範囲・モデル・推論設定を軸別一時ファイルへ保存する。不正な原出力は保存せず、失敗理由のみを残す。後続にはその参照先を渡す。
   - **YAML として parse 可能か** → 不能なら `run_status: failed` 扱いとして再ディスパッチ（parse 不能の場合 YAML 内に `run_status` を書けないため、メイン側で外形的に判定する）
   - **必須フィールド (`axis` / `findings`) が存在するか** → 欠落なら `run_status: failed` 扱いとして再ディスパッチ
   - **`severity` / `confidence` が値域内** (`blocker|high|medium|low` / `high|medium|low`)、および `primary_axis` / `secondary_axes` が有効な軸 ID か → 値域外は `run_status: partial` として記録（再ディスパッチしない）
   - 再ディスパッチを 2 回繰り返したらユーザーにエスカレートする
2. **マージ規則** — 以下を満たす所見群を 1 件に統合する:
   - `file` が同一
   - `line_range` が完全一致または部分重複
   - 同一原因と判断できる（軸固有の `detection_target` 表現は別でも、根本原因が同じなら統合対象）
   - サブエージェントが `primary_axis` / `secondary_axes` を記入していれば、これを尊重して代表所見を選ぶ
   - 代表所見は severity が最も高いもの優先、同等なら confidence 順
   - 統合後の代表所見は `related: [<axis>-<id>, ...]` で吸収された他軸の所見 ID をリンクとして保持
   - cross-scope 所見は同一 `relationship_id`（未登録候補を含む）かつ同一原因なら、
     `file` / `line_range` が異なっても統合する
3. 各軸ファイルに統合後の `related` 情報を追記し、結果を保存した同じファイルを維持する。タイムスタンプは秒精度とし、同日再実行で上書きしない。
4. 統合レポート（軸横断サマリ）を組み立てる（マージ後の代表所見一覧）。

### Phase 3: ADR Promotion Triage（メインエージェント）

**ADR 昇格候補の判定基準**（いずれかに該当）:
- 閾値の変更を伴う（footprint 軸の size_limits 等）
- 評価軸自体の見直しを伴う
- 配置方針の大規模変更を伴う（常駐 ↔ オンデマンド再配置）
- ルール本文の方針変更を伴う（条項の削除・統廃合）
- relationship の ownership、sync mode、転記禁止方針の変更を伴う

**ADR 昇格しない**:
- 個別の文言修正（clarity 軸の単発指摘）
- 1 行程度の追加・削除
- 既存方針内のリファクタリング

抽出した ADR 昇格候補をユーザーへ提示し、`AskUserQuestion` で「ADR 起票タスクを別途開始するか」確認する。本 Skill では ADR 草稿生成は行わない。

### Phase 4: Final Report（メインエージェント）

会話内へは `topics/dev/review.md` の**判断可能な会話報告**に準じて提示する。YAML 本文は貼らない。含める要素:
- 総評 1 行（実行軸・結論）＋ 実行軸ごとの所見件数・主要発見
- 検出事項（severity は日本語ラベル。観点・所見の記号 ID は出さず平易な日本語で述べる）
- cross-scope 実行時は同期方向、差分維持、登録追加、転記削除の件数
- ADR 昇格候補の一覧 / スコープ外として記録された所見の件数
- 一時記録ファイルへのパス一覧
- 次アクション（修正コミット / ADR 起票 / 閾値変更 / baseline 更新）

レポートのファイル化はしない（軸別の一時記録ファイルは別途存在）。

## Sub-agent Dispatch Rules

1. **コンテキストはファイルパスリスト + Read 権限**: サブエージェントには評価対象ファイルパスリストを渡し、Read ツールで本文を読ませる。テキスト貼り付けは廃止（全評価対象ファイル × 軸数のトークン重複爆発を回避）。
2. **モデル選択**: `topics/agent/task-routing.md` に従う。明確な事実確認は低消費モデルの実効 `xhigh` 以上、規約の意味・矛盾・責務境界の判断は初回から必要能力のある許可済みモデルへ分ける。追加の統合担当は Phase 0 の承認計画に従う。
3. **並列起動**: 複数軸選択時は `run_in_background: true` で並列ディスパッチし、完了通知を順次受信する。軸間に依存はない。
4. **エスカレーション**: `escalate: true` フラグ付きの所見はユーザーに個別確認。発火条件は「確信度 low **かつ** 境界判断が明確に不能」に限定し、low 全件への自動付与は避ける。

## Output Conventions

- **言語**: 日本語。ファイルパス・コマンド・タグ等は英語/ASCII。
- **報告形式**: 本Skill専用スキーマ（`./report-schema.md` に準拠）。
- **一時記録**: `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-<axis>.md`（`.gitignore` 配下、commit 対象外、タイムスタンプ秒精度で同日再実行を分離）。
- **評価対象ファイルの書き換え**: 本 Skill では一切行わない（レビューに留める）。
- **`.superpowers/reviews/` への書き出し**: メインエージェントが各軸出力の受領時に実施（評価対象ファイル書き換え禁止の例外）。
- **ADR**: 本 Skill 内で生成しない。Phase 3 で候補抽出のみ。

## Prompt Templates

- `./consistency-prompt.md` — 整合性軸サブエージェント
- `./currency-prompt.md` — 鮮度軸サブエージェント
- `./clarity-prompt.md` — 明瞭性軸サブエージェント
- `./discipline-prompt.md` — 規律軸サブエージェント（配布スコープ 内包）
- `./efficiency-prompt.md` — 効率軸サブエージェント
- `./compatibility-prompt.md` — 互換性軸サブエージェント
- `./footprint-prompt.md` — 消費トークン量軸サブエージェント
- `./cross-scope-prompt.md` — global/template 意味契約軸サブエージェント
- `./report-schema.md` — 本Skill専用スキーマ
