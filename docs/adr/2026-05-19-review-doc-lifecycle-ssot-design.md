# review.md / doc-lifecycle.md SSOT 整理と D-7 分割 設計

> **ステータス**: 採用（2026-05-19）。reviewing-global-rules スキル軸横断レビュー（2026-05-19）の所見群を集約した ADR。実装は同日コミットで反映する。

## 背景

`topics/dev/review.md` は current metrics で **2771 tokens**、Topics soft=2000 を **38.5% 超過**（単一トピックとしては最大、Topics soft 唯一の超過）。

reviewing-global-rules スキルの 7 軸レビューで以下が指摘された:
- footprint-002: 単一トピック最大、§4.3 D-7 判定軸（4 問ヒューリスティック）が散文的解説で他の表形式と粒度不整合
- efficiency-004: §4.1（D-6 の層の役割）/ §4.2（D-6 移送方向表）が `topics/dev/doc-lifecycle.md` §3 と相互参照ループ（どちらが canonical か曖昧）
  - review.md §4.1: 「3 層の canonical 定義は doc-lifecycle.md §1」
  - doc-lifecycle.md §3: 「具体的な移送方向・検出症状は review.md D-6 §4.2 が canonical」
  - → 互いに canonical 参照しあう、片方の更新がもう片方に追随しない
- efficiency-005: §4.3 D-7 判定軸の 4 問は review.md の他の表形式と整合せず分離候補
- clarity-012: D-7 の「具体的な検出語例は各プロジェクトの固有レビューチェックリストを参照」が空参照
- clarity-011: 「永続化レイヤー」「永続層」「永続化ドキュメント」用語不統一

## 目的

1. review.md と doc-lifecycle.md の D-6 関連記述で canonical を片方に集約し、相互参照ループを解消
2. D-7 判定軸を独立トピックへ分離して review.md の soft 超過を解消
3. 用語「永続化レイヤー」の正準定義を確立

## 提案

### 1. D-6 移送方向表の canonical を doc-lifecycle.md に集約

**現状**:
- review.md §4.2 (L63-L70): 4 方向移送表（詳細）
- doc-lifecycle.md §3 (L31-L36): 「具体的な移送方向・検出症状は review.md D-6 §4.2 が canonical」と参照のみ

**提案**:
- 移送方向表本体を `doc-lifecycle.md` §3 に移動し、こちらを canonical にする（3 層分類の定義は既に doc-lifecycle.md §1 が canonical なので、層関連の SSOT が 1 ファイルに集約される）
- review.md §4.2 は「D-6 でチェックする移送方向の詳細は `doc-lifecycle.md` §3 を参照」と参照ポインタのみに圧縮

### 2. D-7 判定軸の独立トピック化

**現状**: review.md §4.3 (L72-L83) に 4 問のヒューリスティック解説（散文形式・約 300〜400 トークン）

**提案**:
- 新ファイル `topics/dev/scope-contamination-heuristics.md` を作成
- 4 問の判定軸とその解説をこちらへ移送
- review.md §4.3 は「D-7 の判定軸（自然言語チェック）は `topics/dev/scope-contamination-heuristics.md` を参照」と 1 行参照に圧縮
- `local/scope-contamination-review.md` との関係を明示（local は ai-instructions 固有の検出語例、グローバル側は判定軸のみ canonical）

### 3. D-7 検出語例の空参照を抽象例で補強（clarity-012）

新ファイル `topics/dev/scope-contamination-heuristics.md` 内に、グローバル側で参照可能な抽象的検出語例を追加:

```
### 検出語例（汎用）
プロジェクト固有の検出語は固有レビューチェックリストに置く。
グローバル側で再利用可能な抽象例:
- 特定パス: `.foo/`, `docs/bar/`, `~/<dir>/`
- 組織・チーム名: 「弊社」「社内」「<組織名>」
- リポジトリ公開性: 「公開リポジトリ」「private リポ」（条件文・確認手順は OK、断定は NG）
- ブランチ運用: 「main」「master」直書き（`[verify-first]` で扱う）
```

### 4. 用語「永続化レイヤー」の正準定義（clarity-011）

`doc-lifecycle.md` §1 冒頭に用語注を追加:

```
> 用語: 「永続化レイヤー」=「永続化ドキュメント / 意思決定記録 / 一時記録」3 層の総称。
> 単独で「永続化ドキュメント」を指す場合は短縮せず明示する。「永続層」表記は使用しない（廃止）。
```

review.md / doc-lifecycle.md / その他 topic 内の「永続層」表記を「永続化レイヤー」または「永続化ドキュメント」に置換。

## 影響範囲

### 変更ファイル

- `topics/dev/doc-lifecycle.md`: §1 に用語定義追加、§3 に移送方向表を取り込み
- `topics/dev/review.md`: §4.2 を参照ポインタに圧縮、§4.3 を参照ポインタに圧縮
- `topics/dev/scope-contamination-heuristics.md`: 新規作成（D-7 判定軸 + 抽象例）
- `policy/checks.json`: `required_files` に新規トピックを追加（追加忘れがあると check-consistency.py が ERROR）
- `policy/global-footprint-baseline.json`: 採用後に更新

### 機械チェック影響

- `check-consistency.py`: required_files への新規トピック追加が必要
- `check-size.py`: review.md soft 超過 WARN が解消
- `check_global_footprint.py`: baseline 更新が必要（topics ファイル数が 1 件増、tokens は再分配）

### リスク

1. **新規トピック追加のコスト**: 26 ファイル → 27 ファイル。常駐ではなくオンデマンドなので runtime cost は軽微だが、SSOT 監視対象が 1 件増える
2. **D-6 移送方向表の location**: review.md は「レビュー観点」、doc-lifecycle.md は「作成時の層分類」。移送方向は「作成時の判断 + 事後レビュー」の両方で参照されるため、location をどちらに置くかは設計判断。本 spec は doc-lifecycle.md 推奨だが「review.md にあった方が D-6 観点として読みやすい」という意見も成立
3. **clarity-012 抽象例の妥当性**: 「弊社」「社内」「<組織名>」を例示として残すこと自体が、グローバル配布物に組織関連語を持ち込むことになる。文脈上は「検出語例」として明確だが、forbidden_patterns に引っかからないことを dry-run で確認

## 代替案

### B1. D-6 移送方向表を review.md に集約（doc-lifecycle.md §3 を削除）

→ 検討: 一案。review.md は「レビュー観点（事後）」、doc-lifecycle.md は「作成時（事前）」と棲み分けるなら、移送方向は「事後検出」寄りなので review.md が canonical という選択もあり得る。
→ ただし review.md は soft 超過しており、こちらに集約するとさらに肥大化するため不採用。

### B2. D-7 判定軸を分離せず、review.md §4.3 を表形式に書き換える

→ 検討: 軽量だが、review.md soft 超過の主因は §4.1〜4.3 全体の冗長性であり、§4.3 の表化だけでは効果が小さい。
→ §4.3 全体（約 400 トークン）を分離する方が縮約効果が大きいため、本案採用。

### B3. 新規ファイル `topics/dev/scope-contamination-heuristics.md` を作らず、`local/scope-contamination-review.md` のみに集約

→ 否決理由: D-7 判定軸はグローバル汎用ルール。local 側に置くと本リポ専用扱いになり、配布物の独立性が損なわれる。

## 採用後の作業（実装ステップ）

1. `topics/dev/scope-contamination-heuristics.md` を新規作成（D-7 判定軸 + 抽象例）
2. `topics/dev/doc-lifecycle.md` §1 冒頭に用語注追加、§3 に移送方向表を取り込み
3. `topics/dev/review.md` §4.2 / §4.3 を参照ポインタへ圧縮
4. `policy/checks.json` の `required_files` に新トピックを追加
5. 「永続層」表記を全 topic で検索し「永続化レイヤー」または「永続化ドキュメント」に置換
6. `./scripts/check-all.sh` で ERROR/WARN を確認
7. `uv run python scripts/update_global_footprint_baseline.py` で baseline を更新
8. 単一コミットまたは論理単位で分割コミット

## 参照所見

- footprint-002
- efficiency-004, efficiency-005
- clarity-011, clarity-012

詳細: `.superpowers/reviews/2026-05-19-192041-{footprint,efficiency,clarity}.md`
