# グローバルルール増減の継続監視

## 監視対象
- `core.md`
- `topics/*.md`
- `entrypoints/*.md`

## 監視指標
- ファイル数（追加/削除）
- 行数合計
- token_count 合計（`gpt-5` のエンコーディング）
- グループ別集計（core / topics / entrypoints / all）

## 実行コマンド
- 通常: `./scripts/check-all.sh`
- ベースライン更新: `uv run python scripts/update_global_footprint_baseline.py`

## 運用ルール
- グローバル配布ルールを増減した変更では、`check-all.sh` の監視結果を確認する。
- 差分が意図通りなら、同一変更でベースラインを更新する。
- 差分が意図しない場合はベースラインを更新せず、構成を修正する。
- `skills/**/SKILL.md` 本体および配下 `*-prompt.md` の行数推移も baseline 監視対象に含めるか定期的に再評価する（現状は未計測。Skill 起動時に展開されるため、常駐ではないが肥大化ドリフトの把握に有用）。

## レビュー時の確認点
- 増減したファイルが意図した責務分割に一致しているか。
- `README.md` と `core.md` の index 同期が完了しているか。
- Codex App 向け短縮指示の同期が必要な変更かどうか。
- グローバル配布物（`core.md` / `topics/**/*.md` / `entrypoints/*.md`）にプロジェクト固有事実が混入していないか（`local/scope-contamination-review.md` の D-7 チェックを実施）。
