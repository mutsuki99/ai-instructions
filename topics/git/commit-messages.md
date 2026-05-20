# Git コミットメッセージ運用

## CLI 入力時のバッククォート事故防止
> 本節は `[invariant]` 扱い（シェル安全）。

- Markdown のバッククォートを CLI 引数へ混ぜると、シェル展開で本文破壊や意図しない実行が起きる。
- **原則**: `git commit -m` / `gh pr create --title/--body` に、未対策のバッククォートを含む本文を直接渡さない。
- **推奨**: 本文はファイル / 標準入力 / エディタ経由で渡す。
  - git commit: `-F`（file）またはエディタ起動（`-m` を使わない）
  - PR: `--body-file`（ファイル）または Web/エディタ入力
- やむを得ず引数で渡す場合は、バッククォートを `\`` のように必ずエスケープする。

### 安全な例（heredoc でシェル展開を停止）
```sh
git commit -F - <<'END_COMMIT_BODY'
feat(app): 表示の改善

本文中で `code` 表現を使っても安全。

Breaking: no
Tests: pass (ci)
END_COMMIT_BODY
```

## Conventional Commits 日本語運用
> 本節は `[default]` 扱い（プロジェクトで上書き可）。

- コミット本文は日本語で記述する（複数行可）。
- 形式: `type(scope): 件名`（`type` は英小文字、句読点なし）。
- 件名は 50 文字目安、本文は 72 桁折り返しを推奨。
- `BREAKING CHANGE:`、`Refs: #123` などのキーワードは英語のまま。
- 1 行目に要約、2 行目以降に目的・背景、以降に補足（影響範囲・ロールバック手順など）を書く。
- AI エージェントによるコミットであることがわかるよう `Co-authored-by:` を残す（正準表は本ファイル下記参照）。
- テスト結果は簡潔に記述し、過度な長文ログは残さない（最大 20 行程度）。
- コミット前に必ずテストを通す。

### AI エージェントの Co-authored-by 正準表記

| ツール | Co-authored-by 行（例） |
|---|---|
| Claude Code | `Co-authored-by: Claude <noreply@anthropic.com>` |
| Codex | `Co-authored-by: Codex <codex@openai.com>` |

- 具体アドレスはツール提供元の公式案内に従う（本表は記録時点の正準値）。
- ツール側の表記変更が判明したら本表を更新し、entrypoints 側のハードコード値もそれに追従させる。

## 必須メタ情報（本文末尾）
> 本節は `[default]` 扱い（プロジェクトで簡略化可）。

- `Breaking: yes/no`
- `Tests: pass/fail/skip`（必要なら括弧で最小限の補足）

### 記載ルール
- `Breaking: yes` の場合は、本文内に `BREAKING CHANGE:` を必ず併記し、影響と移行手順を書く。
- `Tests: fail/skip` の場合は、理由と追跡先（issue / PR / チケット等）を短く書く。
