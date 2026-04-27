# 配布スコープ汚染レビュー（ai-instructions 固有）

`topics/dev/review.md` の D-7「配布スコープの整合」を ai-instructions リポジトリで実施するための具体チェックリスト。検出器（`policy/checks.json` の `forbidden_patterns`）でカバーできない自然言語レベルの混入を、目視と問いかけで発見する。

## 対象ファイル
- グローバル配布物（混入が起きうる側）
  - `core.md`
  - `topics/**/*.md`
  - `entrypoints/*.md`
- 固有レイヤー（移送先）
  - `AGENTS.md` / `README.md`
  - `local/*.md`

> 上記のグロブ集合は `policy/checks.json` の `forbidden_patterns`（globs フィールド）が正本。差分が出たら本ファイル側を追従させる。

## 自然言語チェック（D-7 の問い）

各行について以下を順に問う。

1. **この行は別プロジェクトでも字義どおり真か？**
   - NG 例: `spec/plan の出力先は .superpowers/specs/`（`.superpowers/` は本リポ固有のパス規約）
   - OK 例: `spec/plan の出力先はプロジェクト規約に従う`

2. **固有事実を婉曲表現で持ち込んでいないか？**
   - NG 例: `公開前提で sanitize`（ai-instructions が公開リポであることを暗黙の前提にしている）
   - OK 例: `公開可否を判断したうえで sanitize`（プロジェクト側の状態に依存する条件文）

3. **タグでスコープを偽装していないか？**
   - 「`[default]` を付けたから汎用」は **false**。内容に固有パスが残っていれば固有のまま。

4. **検出器の盲点を補えているか？**
   - 検出器は文字列パターンと許可正規表現で動作する。コードフェンス内の例示・条件文・引用は許可されうるが、許可ルールに乗じて固有事実が紛れていないか個別に確認する。

5. **過去の同種事象を再発していないか？**
   - `git log -S '<キーワード>' -- entrypoints/ topics/ core.md` で同種事象の履歴を確認する（例: キーワードに `公開前提` や `.superpowers/` を入れる）。
   - 再発検出時は `policy/checks.json` の `forbidden_patterns` を強化する。

## 実施タイミング

- T-2（ドキュメント整備時）に必須適用。`topics/dev/review.md` の D-7 を起点に発火する。
- グローバル配布物（`core.md` / `topics/**/*.md` / `entrypoints/*.md`）を変更する PR / コミット直前。
- `local/global-rule-monitoring.md` のレビュー時の確認点に含める。

## サブエージェント委譲

`Agent` ツール（`Explore` または `general-purpose`）に以下のブリーフィングで委譲する:

> 対象ファイル群を読み、`local/scope-contamination-review.md` の自然言語チェック 1〜5 を各行に適用せよ。違反候補を `[Review Report v1]` 形式で返却せよ。

## 検出器との関係

- 機械的検出（`policy/checks.json` `forbidden_patterns`）と本チェックは **二重防御**。
- 本チェックで検出した新パターンは、再発防止のため可能な限り検出器側へ昇格させる。

## 参照
- `topics/dev/review.md` D-7 — 抽象観点定義
- `policy/checks.json` — 機械的検出ルール
- `local/superpowers-policy.md` — 移送先の正本
- `local/global-rule-monitoring.md` — グローバルルール増減の継続監視
