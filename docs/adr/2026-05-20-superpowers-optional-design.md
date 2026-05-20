# Superpowers 適用範囲の optional 化 設計

> **ステータス**: 採用（2026-05-20）。reviewing-global-rules スキル軸横断レビュー（2026-05-19）の currency-006 / efficiency-008 / compatibility-007 / discipline-003 を反映した ADR。
> 3 提案（superpowers.md 冒頭・L8 注釈・core.md Index）をすべて実装する。実装は同日コミットで反映する。

## 背景

`topics/ops/superpowers.md` は Superpowers (spec / plan) 機能の運用ルールだが、ツール非導入時の取り扱いが曖昧。reviewing-global-rules スキル軸横断レビューで以下が指摘された:

- currency-006: Superpowers 運用節が短く、直近の Superpowers エコシステム更新に追随しているか追えない（死蔵兆候）
- efficiency-008: core.md Always-on rules から直接参照されておらず、Index 経由のみ。常駐トリガーの要否が曖昧
- compatibility-007: `[default]` で `.superpowers/specs/` `.superpowers/plans/` を fallback として書いているが、Superpowers 未導入環境で適用しようとすると意味不明。optional 化条項が無い
- discipline-003: `[default]` タグ下で Superpowers 固有ディレクトリ名を fallback として記述している（D-7 check 3 のグレーゾーン）

## 目的

`topics/ops/superpowers.md` を「Superpowers を採用するプロジェクトでのみ適用される条項集」と明示し、未導入環境からは安全にスキップできる状態にする。core.md 側の参照（Index）にも optional 性を示唆する。

## 提案

### 1. `topics/ops/superpowers.md` 冒頭に optional 化条項を追加

**現状の冒頭**:
```markdown
# Superpowers (spec / plan) 運用

> 各条項の末尾に範囲タグを明示する。タグ未指定は `[invariant]` 扱い。

## 1. 出力先

- spec / plan の出力先・コミット可否はプロジェクト規約に従う [default]
- ...
```

**提案**:
```markdown
# Superpowers (spec / plan) 運用

> **適用条件**: 本トピックは Superpowers (spec / plan) 機能を採用しているプロジェクトでのみ適用する。
> 未導入のプロジェクトでは全節をスキップしてよい。判断に迷う場合は当該プロジェクトのレビューチェックリスト・規約ファイルを確認する。
>
> 各条項の末尾に範囲タグを明示する。タグ未指定は `[invariant]` 扱い。
```

### 2. `.superpowers/specs/` `.superpowers/plans/` fallback の注釈強化

**現状 L8**:
```
- プロジェクト規約が未定義の場合は、`.gitignore` に `.superpowers/` を追加したうえで `.superpowers/specs/` / `.superpowers/plans/` を既定の出力先とする [default]
```

**提案**:
```
- プロジェクト規約が未定義かつ Superpowers を採用している場合は、`.gitignore` に `.superpowers/` を追加したうえで `.superpowers/specs/` / `.superpowers/plans/` を既定の出力先とする（Superpowers 未採用なら本条項は適用しない） [default]
```

discipline-003 の懸念（`[default]` 下で固有ディレクトリ名を fallback として書く）を、明示的な適用条件で限定することで解消する。

### 3. core.md Index 行に「（Superpowers 採用時のみ）」を付記

**現状 L57**:
```
- topics/ops/ … PR / Issue・デプロイ・依存承認・Superpowers (spec / plan) 運用
```

**提案**:
```
- topics/ops/ … PR / Issue・デプロイ・依存承認・Superpowers (spec / plan) 運用（Superpowers は採用時のみ適用）
```

Index は core.md 常駐の一部だが追加は最小（約 +8 トークン）。常駐肥大対策（ADR-A）の方針には抵触しない範囲。

ADR Draft（core.md 予算）で Index 節そのものを `topics/agent/rule-scope.md` に移送する案が検討されているが、その移送先でも optional 性は維持する。

### 4. （任意）`local/superpowers-policy.md` の参照表記の確認

本リポジトリは `local/superpowers-policy.md` を持ち、Superpowers を採用している。グローバル side で「未採用のプロジェクトはスキップ可」と明示しても、local 側で適用宣言する構造なので整合性は保たれる。

local/superpowers-policy.md 自体には変更不要（本 ADR のスコープは globally distributed files）。

## 影響範囲

### 変更ファイル
- `topics/ops/superpowers.md`: 冒頭注釈追加、L8 注釈強化
- `core.md`: Index 行への optional 注記

### 機械チェック影響
- なし（条項追加のみ、forbidden_patterns / must_include の変更なし）

### リスク
1. **「未採用ならスキップ」の判定**: エージェントは何をもって Superpowers 未採用と判断するか不明。判定ヒューリスティック例:
   - プロジェクトに `local/superpowers-policy.md` や `.superpowers/` ディレクトリの言及があるか
   - AGENTS.md / CLAUDE.md / README.md で Superpowers が言及されるか
   - 迷ったら適用する側に倒す（安全側）
   このヒューリスティックは spec 内に明記するか、未明記のままエージェント判断に委ねるか。本 ADR では「迷ったら適用」を採用方針として spec 採用後の note に残す
2. **core.md +8 トークン**: ADR Draft の縮約圧力と矛盾するが、Index 1 行の補足なので許容範囲

## 代替案

### F1. core.md Index への注記を入れず、`topics/ops/superpowers.md` 冒頭のみで宣言

→ 検討: 軽量。core.md の +8 トークンを避けたい場合の選択肢。ADR Draft（候補 A）採用なら Index 削除と整合
→ ADR Draft の候補確定後にどちらにするか決まる。本 ADR では「冒頭宣言」のみ確実に入れ、Index 注記は core.md 予算 ADR の判断と連動させる

### F2. Superpowers セクションを core.md Index から削除し、optional な topic として完全に独立化

→ 否決理由: Index は topic 一覧として機能している。削除すると本リポでも参照しにくくなる

### F3. 現状維持

→ 否決理由: optional 性の宣言が無いと未導入環境で `.superpowers/` 直書きを誤適用するリスクが残る

## 採用後の作業

1. `topics/ops/superpowers.md` 冒頭に適用条件を追加、L8 注釈強化
2. `core.md` Index 行に optional 注記（または ADR Draft の判断と連動して保留）
3. `./scripts/check-all.sh` で ERROR/WARN 確認
4. 単一コミット

## 参照所見

- currency-006, efficiency-008, compatibility-007, discipline-003

詳細: `.superpowers/reviews/2026-05-19-192041-{currency,efficiency,compatibility,discipline}.md`
