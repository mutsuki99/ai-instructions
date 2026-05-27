# グローバルルール増減の継続監視

## 監視対象
- `core.md`
- `topics/**/*.md`
- `entrypoints/*.md`

## 監視指標
- ファイル数（追加/削除）
- 行数合計
- token_count 合計（`gpt-5` のエンコーディング）
- グループ別集計（core / topics / entrypoints / all）

## 実行コマンド
- 通常: `./scripts/check-all.sh`
- ベースライン更新: `uv run python scripts/update_global_footprint_baseline.py`
  （AI 自動実行禁止、ユーザー明示承認必須）

## 運用ルール
- グローバル配布ルールを増減した変更では、`check-all.sh` の監視結果を確認する。
- 差分が意図通りであり、**かつユーザーが差分を確認し明示承認した場合にのみ**、
  同一変更でベースラインを更新する。AI エージェントは独自判断で
  `update_global_footprint_baseline.py` を実行しない。差分監視が
  「変更時の意図確認」として機能するための必須条件である。
- 差分が意図しない場合はベースラインを更新せず、構成を修正する。

> 注記: `policy/checks.json` の `group_limits` は baseline 差分とは独立した
> 絶対上限ガード（core / topics / entrypoints / all の累積 token）として機能する。
> hard 超過時は ERROR（exit 1）、soft 超過および soft 直前到達（残マージン < 5%）は WARN。
- `skills/**/SKILL.md` 本体および配下 `*-prompt.md` の行数推移も baseline 監視対象に含めるか定期的に再評価する（現状は未計測。Skill 起動時に展開されるため、常駐ではないが肥大化ドリフトの把握に有用）。

## レビュー時の確認点
- 増減したファイルが意図した責務分割に一致しているか。
- `README.md` と `core.md` の index 同期が完了しているか。
- Codex App 向け短縮指示の同期が必要な変更かどうか。
- グローバル配布物（`core.md` / `topics/**/*.md` / `entrypoints/*.md`）にプロジェクト固有事実が混入していないか（`local/scope-contamination-review.md` の D-7 チェックを実施）。

## `aggregate_limits` の運用

`policy/checks.json` の `aggregate_limits` は Claude Code が高頻度に参照するファイルセットの合算 token を監視する。soft/hard は実態の合算値 + 余裕を持たせて設定する（直近では合算 6805t に対し soft=8000 / hard=10000）。

- セット定義（`files`）の変更は本ファイルでの意図記録と `policy/checks.json` の同時編集を必須とする。
- `topics/dev/review.md` は意図的にセットから除外する: T-1/T-2/T-3 起動時のみオンデマンドロードされ、常駐セットには加えない（含めると合算が hard を超過する設計上の理由）。
- 高頻度参照ファイルを追加する場合は `soft` の余裕 (`hard - 現状合算`) が 15% 以上残るよう閾値を再設定する。

## `policy/global-footprint-baseline.json` の `model` フィールド運用

baseline.json の `model` フィールド（現状 `"gpt-5"`）は token count 計算に使った tokenizer を示す。モデルが変わると同一文書でも token 数の意味が変わる。

- `model` を変更する際は必ず `uv run python scripts/update_global_footprint_baseline.py` で全 baseline 値を再計算する。
- 新 `model` と旧 baseline を比較すると無意味な差分が生じる。`check_global_footprint.py` は `model` 不一致を警告で示す設計が望ましい（未実装なら別案件で対応）。
