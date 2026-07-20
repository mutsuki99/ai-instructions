# ローカル運用ルール（このリポジトリ専用）

プロジェクトの目的・正本定義・スコープ分離は `AGENTS.md` を参照。

## リポジトリ事実（SSOT）

- 本リポジトリは **GitHub 上で公開** されており、コミット履歴は第三者が閲覧可能である。
- 公開先: `https://github.com/mutsuki99/ai-instructions`

> 本節は本リポジトリ固有事実の SSOT。`AGENTS.md` § 前提 などからの参照はここを唯一の出典とする。
> グローバル配布物（`core.md` / `topics/**/*.md` / `entrypoints/*`）からは本節を参照しない。

## 公開リポジトリ運用の詳細

コミット前に以下が含まれていないことを確認する:
- ローカルファイルシステムのフルパス（具体パターンは `.githooks/pre-commit` を参照）
- 社内プロジェクト名・リポジトリ名（`policy/checks.json` の forbidden_patterns で管理）
- 組織名・チーム名・個人の識別情報
- 内部 URL・IP アドレス・認証情報

- AI が自動生成するドキュメント（spec/plan 等）は特にローカル情報が混入しやすい。
- `scripts/check-all.sh` の forbidden_patterns チェックと `.githooks/pre-commit` が検出を支援する。

## マージポリシー（ローカル例外）
- このリポジトリでは main への直接マージを許可する（単独メンテナーのため PR レビューが不要）。

## 編集時の基本フロー
1. `README.md` で全体構成を確認する。
2. `AGENTS.md` と本ファイルを確認する。
3. 変更対象がグローバル配布ルールかローカル運用ルールかを先に決める。

### worktree での編集時の注意（正本の罠）
- 本リポジトリは `~/.claude/` 配下へ symlink されたグローバル設定の正本であり、メインチェックアウト（`~/.ai-instructions/`）の絶対パスが injected context に現れやすい。
- worktree で `core.md` / `topics/**` 等を編集する際、この context 由来の絶対パス（`~/.ai-instructions/<file>`）をそのまま使うと、cwd の worktree ではなく **メインチェックアウトを誤って書き換える**（同名ファイルが両チェックアウトに実在し `git status` を見るまで気付きにくい）。
- 必ず worktree コピー（相対パス、または worktree ルート配下の絶対パス）を対象にする。行動則は `topics/git/branching.md` の worktree 節、機械的遮断は `local/worktree-edit-guard.md` を参照。

## 同期ルール
- `topics` の追加・削除・改名時は、同一変更内で `README.md` と `core.md` の一覧を更新する。
- 常駐ルール（`core.md`）変更時は、各エントリポイントの安全ルールに影響がないか確認する（通常は変更不要）。
- Git/PR 運用トピック変更時は `entrypoints/codex-app-commit-instructions.md` と `entrypoints/codex-app-pr-instructions.md` を同一変更で同期する。
- ADR を採択する際は ADR 本文に「反映先ファイル」を明記し、`docs/adr/README.md` の索引を更新して正本への反映漏れを防ぐ。
- `topics/git/workflow.md` の参照構造を更新した際は、追加・削除された詳細ファイルに合わせて同節の同期を行う。

## project-template コンポーネント

- コンポーネント保守文書は `project-template/AGENTS.md` / `project-template/README.md` / `project-template/docs/` に置く。
- 新規プロジェクトへ配布する成果物は `project-template/template/` の内容だけとし、コンポーネント保守文書をコピーしない。
- コピーは `cp -a project-template/template/. <destination>/` 相当で行い、symlink と dotfile を保持する。
- `project-template/template/AGENTS.md` はコピー成果物であると同時に入れ子指示として作用するため、同ディレクトリ以下の編集では成果物としての自己完結性も確認する。
- template 内規約とグローバル規約の対応関係は `project-template/docs/rule-overlap-map.md` で管理し、意味の統廃合は別の意思決定として扱う。
- 本コンポーネントを含むモノリポジトリ全体にはルート `LICENSE` の MIT License を適用する。コピー後のプロジェクトは `project-template/template/README.md` のライセンス欄を利用者が設定する。
- global footprint の対象は引き続き `core.md` / `topics/**/*.md` / `entrypoints/*.md` に限定し、project-template を混入させない。

### import 前履歴の調査

- モノリポジトリ内の project-template の履歴は import コミットから始まり、取り込み元の個別コミット履歴は含まれない。
- import 前の変更理由を調べる場合は、`docs/adr/2026-07-20-project-template-monorepo-import.md` に記録した provenance を基点に旧 project-template リポジトリを参照する。
- 旧リポジトリを削除・アーカイブする場合は本運用を先に見直し、必要な履歴の保存場所と参照方法を別途決定する。

## 変更前チェック（最低限）
- 参照パスが実在すること（`topics/**/*`, `entrypoints/*`, `local/*`）。
- 追加したトピックが `README.md` と `core.md` の両方から辿れること。
- `core.md` / `topics/**/*.md` / `entrypoints/*` にローカル専用ドキュメント参照が紛れ込んでいないこと。
- `topics/` 直下は 1 段のサブディレクトリのみ許可（2 段以上のネストは禁止）。

## トークン予算と常駐/オンデマンド方針

### 背景
- グローバル CLAUDE.md はすべてのプロジェクトから読み込まれる。
- プロジェクト側にも独自の CLAUDE.md / AGENTS.md があるため、グローバル常駐分が大きいとコンテキストを圧迫する。
- `@import`（`@` ディレクティブ）はオンデマンドではなく **常駐**（起動時に全展開）である。

### 原則
- **配布物の常駐は `core.md` のみ**。`topics/**/*.md` は `@import` しない。
- `core.md` の Always-on rules に各トピックのパスと要約を記載し、エージェントが必要時に自力で読みに行く導線を維持する。
- 新しいトピックを追加する場合も、`core.md` の Always-on rules / Index にパスを追記するだけとし、`@import` は追加しない。

### 判断基準（常駐にしてよい条件）
以下の **すべて** を満たす場合のみ、例外的に `@import` を追加してよい。
- エージェントが最初のアクションを起こす **前に** 知っていなければ安全上の問題がある。
- `core.md` の 1 行要約では不十分で、詳細手順がないと誤動作する。
- ユーザーが明示的に常駐化を承認している。

### Codex CLI 向けエントリポイント（`entrypoints/codex-AGENTS.md`）
- Codex CLI は `@import` 非対応だが、ファイル読み取りは可能。
- **ブートストラップ方式**: エントリポイントに「`core.md` を最初に読め」という指示と最低限の安全ルールだけを置き、core.md 以降はオンデマンドで読ませる。
- core.md の Always-on rules を転記しない（Claude ルートと同じ重複排除の原則）。
- エントリポイントに残す安全ルールは以下に限定する（core.md 読み込み前に違反すると取り返しがつかないもの）:
  - `core.md` 読み込み指示
  - 日本語応答
  - ブランチ確認
  - 依存追加禁止
  - AWS CLI 形式

## Git hooks のセットアップ
- リポジトリクローン後に以下を実行する:
  ```
  git config core.hooksPath .githooks
  ```
- `.githooks/pre-commit` がコミット前にローカルパス検出を実行する。
- 社内プロジェクト名などの詳細チェックは `scripts/check-all.sh` で実行する。

### モニタリング
- `scripts/check-all.sh` のサイズチェックで各エントリポイントのトークン数を監視する。
- Claude 向け起動時ロード合計の目安: **~1,800 tokens 以内**（`entrypoints/claude-CLAUDE.md` + `@import` される `core.md` の合算）。2026-04-28 時点で約 1,753 tokens。
- Codex CLI 向けの目安: **~300 tokens 程度**（`entrypoints/codex-AGENTS.md` のブートストラップのみ。`core.md` は初回アクション時に読み込むためここには含めない）。2026-04-28 時点で約 254 tokens。
- 上記の数値は `rule-scope-boundary` プランでカテゴリタグ（`[invariant]` / `[default]` / `[verify-first]`）と解決順位節を導入した結果であり、**根本削減（解決順位節の `topics/agent/rule-scope.md` への一本化、短縮形タグへの切替など）は別途検討する**。
