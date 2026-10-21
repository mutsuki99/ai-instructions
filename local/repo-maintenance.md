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
- このリポジトリでは編集前にbranchを確認し、main/masterまたはタスク不一致なら作業branchへ切り替える。専用worktreeの対象を確認し、primaryへ差分を誤適用しない。
- このリポジトリでは main への直接マージは `--no-ff` に限り許可する（単独メンテナーのため PR レビューは不要）。fast-forward マージは禁止する。

## このリポジトリのコミット表記

Conventional Commitsの `type(scope): 件名` と日本語の本文を使い、目的・変更・影響と検証結果を記す。
本文末尾に `Breaking: yes/no`、`Tests: pass/fail/skip`、作成AIを示す `Co-authored-by:` を置く。
Codexの共同作成表記は `Co-authored-by: Codex <codex@openai.com>`。
破壊的変更は影響・移行、検証失敗/未実施は理由を明記する。本文は安全なfile/stdin経由で渡す。
これらの表記規約はこのリポジトリだけに適用し、保存・commit許可を外部投稿やmergeへ広げない。

## 編集時の基本フロー
1. `README.md` で全体構成を確認する。
2. `AGENTS.md` と本ファイルを確認する。
3. 変更対象がグローバル配布ルールかローカル運用ルールかを先に決める。

### worktree での編集時の注意（正本の罠）
- 本リポジトリは `~/.claude/` 配下へ symlink されたグローバル設定の正本であり、メインチェックアウト（`~/.ai-instructions/`）の絶対パスが injected context に現れやすい。
- worktree で `core.md` / `topics/**` 等を編集する際、この context 由来の絶対パス（`~/.ai-instructions/<file>`）をそのまま使うと、cwd の worktree ではなく **メインチェックアウトを誤って書き換える**（同名ファイルが両チェックアウトに実在し `git status` を見るまで気付きにくい）。
- 必ず worktree コピー（相対パス、または worktree ルート配下の絶対パス）を対象にする。行動則は `topics/git/branching.md` の worktree 節、機械的遮断は `local/worktree-edit-guard.md` を参照。

## 環境固有ガイダンスの責務（R49）

- `topics/env/macos-colima.md` は、実採用を確認した場合の権限・socket・版確認の条件付き保護として維持する。全projectへのColima採用や固定設定を要求しない。
- 旧UID/GID・socket path・chown・監視除外・touchの固定レシピは、現行の配布手順として復活させない。旧版はGit履歴に残す。
- 具体的な設定・対処が必要なら、実採用project自身の環境文書・Runbookを正本とする。本repoにはColimaの実行構成も移管を要する現行レシピもないため、具体ファイルへの移管は不要と判断する。架空の受皿は作らない。
- R49は「条件付き保護を維持／旧レシピは廃止／必要な実環境手順は採用projectが管理」として整理済みであり、他projectへの移管完了を意味しない。

## 同期ルール
- `topics` の追加・削除・改名時は、同一変更内で `README.md` と `core.md` の一覧を更新する。
- 常駐ルール（`core.md`）変更時は、各エントリポイントの安全ルールに影響がないか確認する（通常は変更不要）。
- Git/PR 運用トピック変更時は `entrypoints/codex-app-commit-instructions.md` と `entrypoints/codex-app-pr-instructions.md` を同一変更で同期する。
- ADR を採択する際は ADR 本文に「反映先ファイル」を明記し、`docs/adr/README.md` の索引を更新して正本への反映漏れを防ぐ。
- `topics/git/workflow.md` の参照構造を更新した際は、追加・削除された詳細ファイルに合わせて同節の同期を行う。

### グローバル規約と template 規約の cross-scope 確認

`policy/checks.json` の `cross_scope_checks.relationships` を対応関係の機械可読な正本とし、
`project-template/docs/rule-overlap-map.md` を人向けの関係説明とする。登録されたグローバル側または
template 側の規約を変更するときは、必ず次を同じ変更内で行う。

1. relationship の `contract` と、反対側にある全ファイル、対応表の該当行を確認する。
2. `shared_invariants` / `global_only` / `template_only` / `forbidden_transfer` に照らし、
   反対側も変更するか、変更不要か、差分を意図的に維持するかを判断する。
3. `review.decision` を次のいずれかにし、`rationale` と両 scope の最新 `digests` を記録する。
   - `synchronized`: 共有する意味を両側へ反映した。
   - `no_change_needed`: 反対側を確認したが、適用範囲の違いにより変更は不要だった。
   - `intentional_difference`: 適用範囲に合わせて差分を意図的に維持または追加した。
4. 対応関係自体を追加・削除・変更した場合は、`rule-overlap-map.md` の同じ ID の行も更新する。

digest は relationship に登録したファイルの相対パスと内容を対象とする。未レビュー変更時の
`scripts/check-project-template.py` のエラーに現在値を表示するため、その値を記録する。
digest の更新は意味的な同期の証明ではなく、上記判断を再実施したことを明示する確認点である。
全文一致や自動生成は行わず、各 scope の正本と template の自己完結性を維持する。

`contract.mode` は `semantic_parity`（共有意味を同等に維持）または
`scoped_adaptation`（共有原則を scope に合わせて適応）とする。`contract` は平常時の
責務境界、`review` は変更単位の判断記録であり、どちらかで他方を代用しない。

自然言語レビューでは
`scripts/check-project-template.py --json --allow-review-pending` の relationship snapshot を使う。
未レビュー digest をレビュー入力として扱う場合だけ
`scripts/check-all.sh --allow-cross-scope-review-pending` を使える。通常の `check-all.sh` は
review pending を引き続き ERROR とし、digest だけを未確認で更新する運用を許可しない。

`stable_invariants` に登録した品質優先順位、人向け重大度、依存検疫時間は限定的な内容検査を行う。
これらは `review.decision` では免除できない。安定不変条件自体を変更する場合は、両 scope の規約、
対応表、policy、テストを同じ変更で更新する。

relationship から監視対象ファイルが脱落すること自体を防ぐ契約には、`stable_invariants` の
`relationship_file_coverage` を使う。`files.global` / `files.template` に必須のリポジトリ相対パスを列挙し、
relationship の展開結果が全パスを含むことを検証する。共有規約の新規登録時は、意味の安定性が
ファイル対応の維持に依存するか確認し、依存する場合は同じ変更で coverage invariant と回帰テストを追加する。

### 承認済みglobal単独変更の限定保留

人間がtemplateの調査・設計・変更を対象外とした変更では、その意味比較を保留する。
既存の`review.decision`・paired digestsを未確認で更新せず、通常の意味レビュー成功とも扱わない。
`scripts/check-all.sh --defer-global-review <manifest.json>`で、明示登録した変更だけのglobal検査を実施できる。
広いpending許容flagとの併用は認めない。

manifestには着手`base_revision`、変更単位`unit`、global側確認`global_checks`、後日未確認の
`unreviewed_template_comparison`、対象`relationships`の`id`と現在`global_digest`、着手版から
変更した配布物の完全な`global_files`一覧と各内容hash（削除はnull）を記録する。指定外の変更・digest変化・別relationshipの
pending・template側drift・無変更指定・不正指定は失敗する。通常の独立検査と保護検査は免除しない。
採用差分ごとにglobalの確認根拠とmanifestを更新し、結果には意味比較保留を明示する。
後日の通常意味レビューで両scopeを確認して保留を解消するまで、恒久免除として流用しない。
通常意味レビューで保留を解消し、通常snapshotとフラグなしの`check-all`が成功した後は、当該変更専用のmanifestを退役させ、以降は通常snapshotと`check-all`を使う。

## project-template コンポーネント

- コンポーネント保守文書は `project-template/AGENTS.md` / `project-template/README.md` / `project-template/docs/` に置く。
- 新規プロジェクトへ配布する成果物は `project-template/template/` の内容だけとし、コンポーネント保守文書をコピーしない。
- コピーは `cp -a project-template/template/. <destination>/` 相当で行い、symlink と dotfile を保持する。
- `project-template/template/AGENTS.md` はコピー成果物であると同時に入れ子指示として作用するため、同ディレクトリ以下の編集では成果物としての自己完結性も確認する。
- template 内規約とグローバル規約の対応関係は上記 cross-scope 確認に従って管理し、意味の統廃合は別の意思決定として扱う。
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
