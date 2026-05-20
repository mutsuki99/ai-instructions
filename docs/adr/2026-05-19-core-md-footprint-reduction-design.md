# core.md 常駐肥大対策 設計

> **ステータス**: 採用（2026-05-19）。reviewing-global-rules スキル軸横断レビュー（2026-05-19）の所見群を集約した ADR。実装は同日コミットで反映する。

## 背景

`core.md` は唯一の常駐ファイル（毎ターン全文ロード）。current metrics で **1735 tokens**、Core soft 閾値 1300 を **33.5% 超過**、hard 2000 まで残り 265 tokens。

reviewing-global-rules スキルの 7 軸レビューで以下が指摘された:
- footprint-001 / efficiency-001 / consistency-001: L44-L51「ルール適用の解決順位」が `topics/agent/rule-scope.md` L28-L34 と二重保持（約 140 トークン重複）
- efficiency-002 / clarity-002: L31 doc-lifecycle 条項に詳細（3 層名・既定動作・上書き可能性）を埋め込み
- efficiency-003: L40 永続化文書秘匿条項に列挙対象が 4 種ずつ並ぶ
- efficiency-009 / clarity-004: Always-on rules が 20 条項に膨らみ「常駐・短縮」宣言と乖離
- footprint-006: Core soft=1300 が安定値 1735 と乖離、ほぼ恒常的に WARN ノイズ源

## 目的

core.md を「真の Always-on」コンテンツのみに圧縮し、詳細はオンデマンドの topics 側へ集約する。Core soft 閾値を縮約後の実測値に基づき再評価する。

## 提案

### 1. L44-L51「ルール適用の解決順位」を rule-scope.md への参照に圧縮

**現行（8 行・約 200 トークン）**:
```
## ルール適用の解決順位（指示階級）（常駐）
> 複数の指示・規約が競合した際、どれに従うかを決める階級。
1. ユーザーの明示指示
2. プロジェクト規約（`AGENTS.md` / `CLAUDE.md` / `.gitignore` 等の現行状態）
3. グローバル `[invariant]`
4. グローバル `[default]`（プロジェクト側で上書きされていなければ適用）

グローバル規約が `[verify-first]` タグ付き、またはプロジェクト固有事実（リポジトリ公開性・`.gitignore` 内容・ブランチ運用）に言及する場合は、適用前に該当ファイルや `git` コマンドで現行状態を確認する。詳細: `topics/agent/rule-scope.md`。
```

**提案（3 行・約 60 トークン）**:
```
## ルール適用の解決順位（指示階級）（常駐）
> 指示階級: ユーザー指示 > プロジェクト規約 > グローバル `[invariant]` > グローバル `[default]`。
> `[verify-first]` 条項およびプロジェクト固有事実依存の条項は適用前に現行状態を確認する。
> 詳細・判定ヒューリスティクスは `topics/agent/rule-scope.md` を参照。
```

削減: 約 140 トークン。must_include（checks.json）の要求は「節見出し + rule-scope.md 参照」のみで、4 項目リスト自体は要求していないため、機械チェックは pass する見込み。

### 2. L31 doc-lifecycle 条項の圧縮

**現行**:
```
- **ドキュメント作成前**は `topics/dev/doc-lifecycle.md` の 3 層分類（永続化／意思決定記録／一時記録）を判断し、一時記録は既定で非コミット領域へ出力する。具体的な出力先・コミット可否はプロジェクト規約で上書き可。 [default]
```

**提案**:
```
- **ドキュメント作成前**は `topics/dev/doc-lifecycle.md` の 3 層分類を判断する。 [default]
```

削減: 約 35 トークン。「3 層名・既定動作・上書き可能性」は doc-lifecycle.md §1/§2 が canonical。常駐側はトリガー語のみ残す。

### 3. L40 永続化文書秘匿条項の例示外出し

**現行**:
```
- **AI が生成する永続化ドキュメント**（commit message / PR 本文 / spec / plan / ADR 等）にローカル絶対パス・社内識別情報・内部 URL・認証情報を含めない。
```

**提案** (case A: 圧縮):
```
- **AI が生成する永続化ドキュメント**にローカル絶対パス・社内識別情報・内部 URL・認証情報を含めない（対象例・詳細: `topics/agent/safety.md`）。
```

並行して `topics/agent/safety.md` に新節「E. 永続化ドキュメントへの秘匿情報混入禁止」を追加し、対象例（commit message / PR 本文 / spec / plan / ADR）と「含めない情報」例（ローカル絶対パス・社内識別情報・内部 URL・認証情報）を集約。

削減: 約 30 トークン。

### 4. Always-on rules スタイルガイドの明文化

`AGENTS.md` または `topics/agent/rule-scope.md` に新節を追加:

```
## Always-on rules のスタイルガイド
- 各条項は 1 行で書く。
- 詳細は topics への参照（`topics/xxx.md` 形式）のみ置き、例示・列挙は条項内に書かない。
- どうしても例示が必要な場合は topic 側へ移送し、常駐側はトリガー語と参照リンクのみとする。
```

これにより、今後 efficiency-002/003 のような「条項内詳細化」を再発させない設計指針を保持する。

### 5. Core soft 閾値の再評価

縮約後の core.md トークン数を実測し、以下のいずれかを ADR で確定:
- (a) 縮約後の値が 1300 以下 → soft=1300 維持
- (b) 縮約後が 1300〜1500 の範囲 → soft=1500 へ引き上げ、hard=2000 維持
- (c) 縮約後も 1500 超 → 追加縮約候補を提示してから再判断

baseline.json 更新は ADR 採用後に `scripts/update_global_footprint_baseline.py` で実施。

## 影響範囲

### 変更ファイル

- `core.md`: L31, L40, L44-L51 の縮約
- `topics/agent/safety.md`: 新節 E（永続化文書秘匿の詳細）追加
- `topics/agent/rule-scope.md` または `AGENTS.md`: Always-on rules スタイルガイド追加
- `policy/checks.json`: must_include の見直し（4 項目リスト要求が無いことを確認）
- `policy/global-footprint-baseline.json`: 採用後に更新

### 機械チェック影響

- `check-consistency.py`: must_include の "グローバル: ルール適用の解決順位節" は「節見出し + rule-scope.md 参照」のみ要求しており、4 項目リスト削除後も pass する見込み（要 dry-run）
- `check-size.py`: core.md soft 超過 WARN が解消（または閾値変更後に解消）
- `check_global_footprint.py`: baseline 更新が必要

### リスク

1. **行末タグ `[default]` を core.md L31 に付与済み**だが、本縮約で「一時記録は既定で非コミット領域へ出力する。具体的な出力先・コミット可否はプロジェクト規約で上書き可。」を削除するため、`[default]` タグの根拠が消える。タグ自体は doc-lifecycle.md §2 が `[default]` 宣言しているため意味は失われないが、core.md 側で `[default]` タグを残す/外すの判断が必要。
2. **must_include 検証**: 機械チェックを通過することを縮約適用前に dry-run で確認。
3. **L40 例示外出し**: safety.md §E への移譲が必要。並行修正でないと core.md L40 が壊れる。

## 代替案

### A1. 縮約せずに Core soft 閾値のみ 1500 へ引き上げる

→ 否決理由: 内容の縮約余地がある以上、まず縮約を試行する方が原則的。「閾値引き上げで対応」は「縮約しない」を既成事実化するリスク（footprint-006 でも同じ判断）。

### A2. 一部条項を CLAUDE.local.md（個人設定）へ移送

→ 否決理由: グローバル配布物の責務が変わるため、本 ADR のスコープ外。別 ADR で議論する余地はあるが本 ADR では扱わない。

## 採用後の作業（実装ステップ）

1. `topics/agent/safety.md` に §E（永続化文書秘匿）を追加
2. `topics/agent/rule-scope.md` または `AGENTS.md` に Always-on rules スタイルガイド追加
3. `core.md` L31 / L40 / L44-L51 を縮約
4. `./scripts/check-all.sh` で ERROR/WARN を確認
5. 縮約後の core.md token_count を測定
6. Core soft 閾値の方針確定（変更する場合は `policy/checks.json` を更新）
7. `uv run python scripts/update_global_footprint_baseline.py` で baseline を更新
8. 単一コミットまたは論理単位で分割コミット

## 参照所見

- footprint-001, footprint-006
- efficiency-001, efficiency-002, efficiency-003, efficiency-009
- consistency-001
- clarity-004

詳細: `.superpowers/reviews/2026-05-19-192041-{footprint,efficiency,consistency,clarity}.md`
