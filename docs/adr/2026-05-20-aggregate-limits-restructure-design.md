# aggregate_limits セット再構成 設計

> **ステータス**: 採用（2026-05-20）。reviewing-global-rules スキル軸横断レビュー（2026-05-19）の footprint-004 を反映した ADR。
> **採用案修正**: コード変更セッションセット soft=11000 提案 → **soft=10500 へ調整**（縮約圧力を残す方針）。hard=13000 は据え置き。
> 実装は同日コミットで反映する。

## 背景

`policy/checks.json` の `aggregate_limits[0]`「Claude Code 高頻度参照セット合算」は core.md + 6 つの topic（security-deps / workflow / sdd / context-integrity / tdd / deploy）の合算で soft=8000 / hard=10000 を判定している。

reviewing-global-rules スキル軸横断レビューで以下が指摘された:
- footprint-004: コード変更時は core.md の Always-on rules が `topics/dev/review.md` (T-1) と `topics/dev/doc-lifecycle.md` （3 層分類）を常時参照する条項を持つにもかかわらず、aggregate_limits の集計対象に含まれていない。これらを加えると hard を超過する可能性がある（実測 10282 > hard=10000）

## 目的

aggregate_limits を「常駐セット」と「コード変更セッション合算セット」の 2 つに分離し、シナリオごとの実態を機械チェックで監視できるようにする。

## 提案

### 1. 既存セットを「Claude Code 常駐セット」として残置

セット名を「Claude Code 常駐セット合算」へ変更し、現状の 7 ファイル構成は維持。これは「セッション開始時に core.md が示すルールセット」を表現する。

ADR-A/B 適用後の実測:
- core.md: 1627
- topics/ops/security-deps.md: 1206
- topics/git/workflow.md: 584
- topics/dev/sdd.md: 1136
- topics/dev/context-integrity.md: 792
- topics/dev/tdd.md: 753
- topics/ops/deploy.md: 655
- **total: 6753 (現 soft=8000、hard=10000 とも内）**

閾値は **現状の soft=8000 / hard=10000 を維持**（余裕あり）。

### 2. 「コード変更セッション合算」セットを新規追加

`aggregate_limits` 配列に 2 つ目を追加。常駐セットに `topics/dev/review.md` と `topics/dev/doc-lifecycle.md` を加える。

ADR-B 適用後の実測（review.md 縮減済み）:
- 常駐セット 6753 + review.md (2228) + doc-lifecycle.md (1301) = **10282**

閾値候補:
- (a) soft=11000 / hard=13000 — 現状を許容、+10% 余裕
- (b) soft=10500 / hard=12500 — 縮約圧力を残しつつ現実的
- (c) soft=10000 / hard=12000 — 厳し目、現状でも +282 で WARN（縮約圧力）

「コード変更セッション」はコード変更を伴う実作業で発火するため、それなりに長期間ロードされる。常駐セット (10000) より高い閾値が許容される（純粋常駐ではなく条件付き常駐）。

推奨: **soft=11000 / hard=13000**（候補 a）。理由:
- 現状 10282 は ADR-B 縮約後の値。さらなる縮約は ADR Draft (core.md 予算) で議論される範囲
- 当面 WARN 発生を抑え、別 ADR の閾値判断ノイズを減らす
- hard=13000 は「これ以上はコード変更セッションのコンテキスト圧迫が顕著」のラインとして余裕を持たせる

## 影響範囲

### 変更ファイル
- `policy/checks.json`: `aggregate_limits` に第 2 セット追加、既存セット名変更
- `policy/global-footprint-baseline.json`: 採用後に更新（aggregate metrics は baseline 対象外なので影響なし）

### 機械チェック影響
- `check-size.py` の `check_aggregate_limits` は配列全体を走査するため、2 セット目を追加すれば自動的にチェック対象になる
- セット名変更は WARN メッセージの出力文言だけ変わる

### リスク
1. **閾値の妥当性**: ADR Draft（core.md 予算）の確定により core.md がさらに縮約された場合、aggregate も連動して再評価が必要
2. **「コード変更セッション」の定義の曖昧さ**: 実際は doc-only 変更でも doc-lifecycle.md は参照される。セット名は「コード変更」より「拡張オンデマンドセット」など中立的にしてもよい

## 代替案

### D1. 既存セットに review.md / doc-lifecycle.md を追加（1 セット集約）

→ 否決理由: 常駐負荷 (core.md セッション開始時) と条件付き常駐負荷 (コード変更時) が混在し、どちらの監視が発火しているか判定できなくなる

### D2. 新規セットを追加せず、現状維持

→ 否決理由: footprint-004 の指摘「コード変更セッションで実態が監視されていない」が未解消のまま残る

## 採用後の作業

1. `policy/checks.json` `aggregate_limits` を 2 セット構成に再編
2. `./scripts/check-all.sh` で ERROR なし・WARN は新セットの集計表示のみを確認
3. 単一コミットで反映

## 参照所見

- footprint-004

詳細: `.superpowers/reviews/2026-05-19-192041-footprint.md`
