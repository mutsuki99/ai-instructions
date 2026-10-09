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
- `skills/**/SKILL.md` と補助 prompt / reference は常駐ではないため global baseline から分離し、`check-size.py` のファイル単位 soft/hard 上限で監視する。

## レビュー時の確認点
- 増減したファイルが意図した責務分割に一致しているか。
- `README.md` と `core.md` の index 同期が完了しているか。
- Codex App 向け短縮指示の同期が必要な変更かどうか。
- グローバル配布物（`core.md` / `topics/**/*.md` / `entrypoints/*.md`）にプロジェクト固有事実が混入していないか（`local/scope-contamination-review.md` の D-7 チェックを実施）。
- `reviewing-global-rules` の cross-scope 軸で、登録済み relationship の共有意味、
  scope 固有詳細、転記禁止事項、未登録重複を確認したか。
- project-template は global footprint に含めず、意味境界のレビューだけを別に実施したか。

## `aggregate_limits` の運用

`policy/checks.json` の `aggregate_limits` は同時に読む経路の合算 token を監視する。現在値は `./scripts/check-all.sh` で取得し、文書へ時点値を固定しない。

- セット定義（`files`）の変更は本ファイルでの意図記録と `policy/checks.json` の同時編集を必須とする。
- **Bootstrap 最大セット**: 最大の tool entrypoint と `core.md`。常駐量を表す。
- **標準実装セット**: Bootstrap + SDD + TDD + review。通常のコード変更で同時参照する範囲。
- **コード・文書変更セット**: 標準実装 + doc lifecycle + review summary。
- dependency / deploy / context resync / structured report は発火時だけ読む補助topicとし、個別上限とtopics合算で監視する。
- SDDとTDDの現行実体を標準実装とコード・文書変更の両セットへ含める。削除済みのTier・成果物文書は含めず、監視する結果を入口で確認する。
- セット変更時は現行の必読導線と同時参照の意図を同期する。旧読み込みクラスは `docs/adr/2026-07-20-global-rules-refactoring-design.md` の歴史的判断として保持する。

## `policy/global-footprint-baseline.json` の `model` フィールド運用

baseline.json の `model` フィールド（現状 `"gpt-5"`）は token count 計算に使った tokenizer を示す。モデルが変わると同一文書でも token 数の意味が変わる。

- `model` を変更する際は必ず `uv run python scripts/update_global_footprint_baseline.py` で全 baseline 値を再計算する。
- 新 `model` と旧 baseline を比較すると無意味な差分が生じるため、`check_global_footprint.py` は model 不一致をエラーとして扱う。
