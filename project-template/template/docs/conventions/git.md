# Git 運用規約

## 1. ブランチ運用

- `main`（または `master`）へ**直接 push しない**。必ず作業ブランチを切る。
- 作業ブランチ名は **`<type>/<scope>`** 形式（例: `feat/login`, `fix/null-guard`, `docs/adr-update`）。
  `<type>` は下記コミット規約の type に準じる。
- AI ツールが自動生成したブランチ名は、その名前だけでタスクを説明できるか確認し、説明できなければ
  意味のある名前へ `git branch -m` でリネームする。確認は編集開始前・初回 push 前・PR 作成前に行う。
- 編集前に現在ブランチを確認する: `git branch --show-current`。
  `main` / `master` 上、または今回のタスクと無関係なブランチなら作業ブランチへ切り替える。
- linked worktree で作業する場合は、`git rev-parse --show-toplevel` で現在の worktree ルートを確認し、
  ファイルの作成・変更をその配下に限定する。ツールや指示に表示された絶対パスが別 checkout を
  指す場合があるため、そのまま編集先へ流用せず、現在の worktree を基準に解決する。
- 作業完了後はマージ済みブランチを掃除する: `git branch --merged <default-branch>`（`<default-branch>` は
  既定ブランチ名 `main` / `master` 等に置換）で確認し、今回作成したマージ済みブランチを
  `git branch -d` で削除（`-D` は明示指示時のみ）。

## 2. コミットメッセージ（Conventional Commits・日本語）

形式:

```
<type>(<scope>): <要約（日本語）>

<本文：背景・理由・変更概要（日本語）>

<footer：必要なメタ情報>
```

- **type**: `feat` / `fix` / `docs` / `refactor` / `test` / `chore` / `build` / `ci` など。
- **粒度**: 1 コミット 1 目的。仕様変更と実装、実装とフォーマットを混ぜない。
- **本文**: 「何を・なぜ」を日本語で書く。「どうやって」は差分が語るので最小限。
- **footer の必須メタ**（該当時）:
  - 破壊的変更: `BREAKING CHANGE: <内容>`
  - テストの有無・方針: `Tests: <追加/変更/なし＋理由>`
  - 共同作業者: `Co-authored-by: <name> <email>`
- 生成物・ローカルキャッシュ・秘匿情報をコミットしない（`.gitignore` を整備。§3）。

## 3. `.gitignore` と `.worktreeinclude` の整備

- `.gitignore` はプロジェクトの技術スタックに合わせて見直す。巨大な汎用 ignore を丸ごと貼らず、
  実際に使う言語・フレームワーク・ツールに必要な項目だけを追加する。
- コミットしないもの: 生成物、依存ディレクトリ、ローカルキャッシュ、個人用ツール作業領域、
  秘密情報を含む環境ファイル。
- コミットするもの: ロックファイル、公開可能な設定サンプル、再現性に必要な設定、
  CI / ビルド定義。
- `.env` 系の実値ファイルはコミットしない。共有が必要な場合は `.env.example` /
  `.env.<name>.example` を用意し、値はプレースホルダにする。

`.worktreeinclude` は、対応ツールが worktree を作成するときに、Git 管理外のローカルファイルを
元の checkout から引き継ぐための許可リストとして扱う。

- テンプレート既定値は `CLAUDE.local.md` のみとし、必須項目として維持する。ファイル本体はコミットしない。
- `.worktreeinclude` の有効な項目は `.gitignore` の対象に限る（`.worktreeinclude` ⊆ `.gitignore`）。
  `.gitignore` の全項目を `.worktreeinclude` へ移す必要はない。
- 追加するのは、worktree で必要で、安全に複製できるプロジェクト固有ファイルに限る。可能なら広いパターンではなく
  ファイル単位の正確なパスを使う。
- `.env` / `.env.*`、秘密情報、キャッシュ、生成物、依存ディレクトリ、ツールの状態ディレクトリは、
  テンプレート既定値へ追加しない。個別プロジェクトで追加する場合も、必要性と複製先での露出リスクを確認する。
- `.env.example` / `.env.<name>.example` のような追跡対象の公開サンプルは追加しない。
- include 項目を追加するときは、対応する ignore 項目も同じ変更で確認する。ignore を解除・削除するときは、
  対応する include 項目も削除する。

## 4. シェル安全（コミット時）

- メッセージにバッククォートや `$()` を含めると展開されうる。**heredoc** で渡すことを推奨:

  ```sh
  git commit -F - <<'EOF'
  feat(scope): 要約
  
  本文。
  EOF
  ```

## 5. 参照系コマンドの正規形

read-only 操作は prefix を固定し、可変値を prefix に含めない。複合（`|` `&&` `;` `$()`）は分割実行する。

- `git status` / `git diff` / `git log` / `git branch --show-current` / `git branch --merged`
- `gh pr view` / `gh pr checks`

## 6. PR

- PR の粒度はコンポーネント／論理単位。レビュー可能な大きさに保つ。
- PR 本文には、最低限として概要・背景・仕様ソース・変更点・影響範囲・破壊的変更の有無・
  動作確認を含める。実装変更では受け入れ基準と仕様差分も示す。
- 動作確認には実行コマンドと結果を記載する。未実施の場合は理由と残存リスクを明示する。
- レビュー結果を載せる場合は [review.md](review.md) の人向けレビューサマリを使い、未確認事項と
  次アクションを隠さない。
- 重要変更は [review.md](review.md) の多層レビューを適用する。
- **マージ時はリモートブランチも削除**し、残存ブランチがノイズにならないようにする。
  - 推奨: リポジトリ設定で "Automatically delete head branches" を有効化しておく。
  - 手動でマージする場合は `gh pr merge --delete-branch` を使うか、
    マージ後に `git push <remote> --delete <branch>` でリモートブランチを削除する。
  - `main` / `master` などの保護ブランチは対象外。
