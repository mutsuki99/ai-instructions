# safety.md §D 入力ノイズ正規化の英語ブロック整理 設計

> **ステータス**: 採用（2026-05-19）。reviewing-global-rules スキル軸横断レビュー（2026-05-19）の所見群を集約した ADR。採用案は **C-α**（再編・約 -350〜-400 トークン）。実装は同日コミットで反映する。

## 背景

`topics/agent/safety.md` §D「入力ノイズ正規化（制御シーケンス）」は L73-L108 にわたり以下の構造を持つ:
- L75-L78: 日本語 TL;DR（3 行）
- L80-L86: 英語 Background
- L87-L108: 英語 Instruction（4 つの番号付き節）

reviewing-global-rules スキルの 7 軸レビューで以下が指摘された:
- efficiency-006: 英語ブロック（L80-L108）が TL;DR と機能重複し約 600 トークン消費。core.md L39 から参照される常駐入口の 1 つで、低頻度シナリオに対する記述量として過剰
- clarity-008: TL;DR（日本語）と Background/Instruction（英語）が同一規範を述べているのか追補なのかが構造から読み取れず、`topics/lang/communication.md` の「日本語優先」`[default]` との関係で原文英語の根拠が無い

英語ブロックの推定意図:
- 制御シーケンス検出の正規表現を英語ベースで提示する方が、LLM が ESC sequence / ANSI CSI を識別しやすい
- AI モデル側のパターン学習データに英語仕様が多いため、解釈の冗長性として置いている

## 目的

§D の機能性（制御シーケンス正規化の指示）を保持しつつ、英語ブロックの冗長性を解消する。日英の役割を明示する。

## 提案

### 案 C-α（推奨）: 英語ブロックを正規表現リスト + 日本語注に圧縮

§D を以下の構造に再編:

```markdown
## D. 入力ノイズ正規化（制御シーケンス）

### 適用条件
端末入力に escape / control sequence の断片が混入したとき。

### ルール（TL;DR）
- 端末由来の制御文字（例: `[200~`, `[A` など）は **ノイズとして無視**して解釈する。
- ノイズ除去の確認は求めない。
- 除去した断片はユーザーへエコーバックしない。
- 除去後に意図解釈に足る文字（非空白 3 文字以上）が残らない場合は、ユーザーに再入力を求める。

### 検出対象の正規表現
LLM がパターンを認識しやすいよう英語表記で記載する:
- Bracketed paste markers: `\[[0-9]{3}~` (e.g. `[200~`, `[201~`)
- Arrow / cursor control: `\[[ABCD]` (e.g. `[A`, `[B`)
- ANSI CSI fragments leaking without ESC: `\[[0-9;]*[A-Za-z]`
- Truncated `[` runs: 自然言語の構成に寄与しない連続 `[`

If both sanitized and original text are present, ALWAYS prefer the sanitized text.
```

削減見込み: 約 350〜400 トークン（L80-L108 約 600 トークン → 200〜250 トークン）。

### 案 C-β: 英語ブロックを別ファイルへ分離

新ファイル `topics/agent/input-noise-spec.md` を作成し、Background / Instruction の英語仕様を移送。safety.md §D は TL;DR + 「詳細仕様は input-noise-spec.md 参照」とする。

- メリット: safety.md の役割（安全行動の規約集）を保ち、低頻度の詳細仕様を独立ファイル化
- デメリット: ファイル数が増える。core.md L39 トリガーから input-noise-spec.md への参照が増えるため、初動コストは現状とほぼ同じ

### 推奨は案 C-α

理由:
- §D は「制御シーケンス検出」というシングル機能のため、TL;DR + 正規表現リストで自己完結する
- 別ファイル化（C-β）すると参照ホップが増え、core.md L39 → safety.md §D → input-noise-spec.md と多段化する。常駐 → オンデマンド 1 段で済む方が認知コストが低い
- 英語表記の根拠（パターン認識性）は維持しつつ、冗長な番号付き節 4 つを削減できる

## 影響範囲

### 変更ファイル

- `topics/agent/safety.md`: §D 全体を再構成（提案 C-α 採用時）
- `policy/global-footprint-baseline.json`: 採用後に更新

### 機械チェック影響

- `check-consistency.py`: must_include に safety.md §D 特有のパターンが無いことを確認（forbidden_patterns には該当しないはず）
- `check-size.py`: safety.md は現在 token=1362（soft 内）。圧縮で更に余裕が生まれる
- `check_global_footprint.py`: baseline 更新が必要

### リスク

1. **「control fragments を ignore する」という規範の英語表記削除**: 推奨案では「If both sanitized and original text are present, ALWAYS prefer the sanitized text.」のみ英語残置し、その他の英語 Instruction は削除。LLM の解釈精度が落ちないか確認が必要
2. **「Safety valve（3 文字未満なら再入力要求）」の所在**: 推奨案では TL;DR 末尾に「除去後に意図解釈に足る文字（非空白 3 文字以上）が残らない場合は、ユーザーに再入力を求める。」として日本語化。原文の意図を保持できているか確認
3. **`topics/lang/communication.md` の日本語優先 `[default]` との整合**: 推奨案は日本語主体で正規表現のみ英語、と整合させる

## 代替案

### C1. 現状維持

→ 否決理由: efficiency-006 (約 600 トークン重複) を放置することになり、Skill レビューの主要所見の 1 つが未対応のまま残る

### C2. 案 C-β（別ファイル分離）

→ 検討した上で C-α を推奨。理由は上記「推奨は案 C-α」参照。

### C3. 英語ブロックを完全削除し TL;DR のみ残す

→ 否決理由: 正規表現リストが消えると、検出対象の具体パターンが不明になる。case-by-case の判断に依存することになる

## 採用後の作業（実装ステップ）

1. `topics/agent/safety.md` §D を案 C-α の構造に書き換え
2. `./scripts/check-all.sh` で ERROR/WARN を確認
3. safety.md の token_count を測定し soft (=2000) 余裕を確認
4. `uv run python scripts/update_global_footprint_baseline.py` で baseline 更新
5. 単一コミットで反映

## 参照所見

- efficiency-006
- clarity-008

詳細: `.superpowers/reviews/2026-05-19-192041-{efficiency,clarity}.md`
