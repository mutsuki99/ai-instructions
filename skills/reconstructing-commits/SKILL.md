---
name: reconstructing-commits
description: Use when a branch has commits made at AI-tool-imposed granularity and the user wants to reshape them into purpose-unit commits before PR/merge, preserving identical final diff
---

# Reconstructing Commits

AI コーディングツールが生成した細切れコミット・WIP・fixup を、目的単位のコミットへ再構成するスキル。再構成前後の最終差分が完全一致すること（ツリーハッシュ等価性）をハードガードレールとして強制する。

5 フェーズをサブエージェント + メインで実行し、承認ゲートで段階的にユーザー確認を取る。

## When to Use

- AI コーディングで細切れコミットが蓄積したブランチを PR 前に整理したい
- WIP / fixup / typo fix が履歴に残っていて `git bisect` 耐性を上げたい
- プロジェクト CC 規約（`topics/git/commit-messages.md`）への準拠を一括で揃えたい

## When NOT to Use

- `main` / `master` 直作業ブランチ（プロジェクト規約で拒否）
- 作業木が clean でない（先に commit / stash する）
- 原コミットが 1 つしかない（再構成不要として早期 ABORT）
- 1 コミットを複数に**分割**したい（本スキルのスコープ外）

## Mode Detection (Phase 0)

起動時にメインエージェントがブランチ状態を検査してモードを決定する。

```dot
digraph state_detection {
    "current branch safe?\n(not main/master, clean tree)" [shape=diamond];
    "ABORT" [shape=box];
    "upstream set?" [shape=diamond];
    "Local-only mode" [shape=box];
    "ahead/behind check" [shape=diamond];
    "Pushed-safe\n(ahead>0, behind=0)" [shape=box];
    "Pushed-risky\n(behind>0 or protected)" [shape=box];
    "merge-base resolvable?" [shape=diamond];
    "Plan-then-Execute" [shape=box];
    "Propose-Only" [shape=box];

    "current branch safe?\n(not main/master, clean tree)" -> "ABORT" [label="no"];
    "current branch safe?\n(not main/master, clean tree)" -> "upstream set?" [label="yes"];
    "upstream set?" -> "Local-only mode" [label="no"];
    "upstream set?" -> "ahead/behind check" [label="yes"];
    "ahead/behind check" -> "Pushed-safe\n(ahead>0, behind=0)" [label="ok"];
    "ahead/behind check" -> "Pushed-risky\n(behind>0 or protected)" [label="risky"];
    "Local-only mode" -> "merge-base resolvable?";
    "Pushed-safe\n(ahead>0, behind=0)" -> "merge-base resolvable?";
    "Pushed-risky\n(behind>0 or protected)" -> "Propose-Only";
    "merge-base resolvable?" -> "Plan-then-Execute" [label="yes"];
    "merge-base resolvable?" -> "Propose-Only" [label="unclear"];
}
```

### Phase 0 手順（メインエージェント）

1. `git branch --show-current` でブランチ名を取得。`main` / `master` なら ABORT
2. `git status --porcelain` が空でないなら ABORT（clean tree を要求）
3. `git rev-parse --abbrev-ref @{u}` で upstream の有無を確認
4. upstream あれば `git rev-list --left-right --count @{u}...HEAD` で ahead / behind 取得
5. `<base>` 候補を解決:
   - デフォルト: `git merge-base main HEAD`
   - `main` 不在時: `master` → upstream のデフォルトブランチ順に試行
   - いずれも解決不能: ユーザーへ明示入力を求める
6. モード決定:
   - upstream なし or ahead>0 かつ behind=0 → **Plan-then-Execute 候補**
   - behind>0 or merge-base 不明瞭 → **Propose-Only 推奨**
7. ユーザーへモード・base・push 警告を提示し承認取得（AskUserQuestion 推奨）

## Phase Flow

```dot
digraph phases {
    rankdir=TB;
    "Ph.0 State Detection" [shape=box];
    "MODE APPROVAL" [shape=diamond style=filled fillcolor=orange];
    "Ph.1-2 Commit Analysis + Grouping\n(sub-agent: high-capability, xhigh/max, read-only git)" [shape=box];
    "GROUPING APPROVAL" [shape=diamond style=filled fillcolor=orange];
    "Ph.3 Message Drafting\n(sub-agent: low-cost, xhigh/max)" [shape=box];
    "MESSAGE APPROVAL" [shape=diamond style=filled fillcolor=orange];
    "Ph.4 Execution\n(main, Permission required)" [shape=box];
    "Ph.5 Verification & Metrics" [shape=box];
    "AI Synthesizes NL Report" [shape=box];
    "Propose-Only Output\n(stop at Ph.3)" [shape=box];

    "Ph.0 State Detection" -> "MODE APPROVAL";
    "MODE APPROVAL" -> "Ph.1-2 Commit Analysis + Grouping\n(sub-agent: high-capability, xhigh/max, read-only git)";
    "Ph.1-2 Commit Analysis + Grouping\n(sub-agent: high-capability, xhigh/max, read-only git)" -> "GROUPING APPROVAL";
    "GROUPING APPROVAL" -> "Ph.3 Message Drafting\n(sub-agent: low-cost, xhigh/max)" [label="ok"];
    "GROUPING APPROVAL" -> "Ph.1-2 Commit Analysis + Grouping\n(sub-agent: high-capability, xhigh/max, read-only git)" [label="revise"];
    "Ph.3 Message Drafting\n(sub-agent: low-cost, xhigh/max)" -> "MESSAGE APPROVAL";
    "MESSAGE APPROVAL" -> "Ph.4 Execution\n(main, Permission required)" [label="Plan-then-Execute"];
    "MESSAGE APPROVAL" -> "Propose-Only Output\n(stop at Ph.3)" [label="Propose-Only"];
    "Ph.4 Execution\n(main, Permission required)" -> "Ph.5 Verification & Metrics";
    "Ph.5 Verification & Metrics" -> "AI Synthesizes NL Report";
    "Propose-Only Output\n(stop at Ph.3)" -> "AI Synthesizes NL Report";
}
```

## Sub-agent Dispatch Rules

1. **Ph.1-2 Analyzer**: コミットの意図・依存・分割判断を担うため高い判断能力を持つモデルを `xhigh` / `max` で使う。`./analyzer-prompt.md` を使用。サブエージェントに **read-only git 権限**を与える（`git log` / `git show` / `git diff` / `git rev-parse`）。書き込み系・ネットワーク・ファイル書き込みは禁止
2. **Ph.3 Message Drafter**: 明確な YAML と規約抜粋から文面を整える低消費モデルを `xhigh` / `max` で使う。`./message-drafter-prompt.md` を使用。入力はテキスト貼り付け（メインが grouping YAML と**対象リポの CC 規約抜粋**を整形して渡す。下記 §Phase 3 前処理を参照）
3. **一時保存**: 受領した出力から検証済みの要点を選び、機密を除いて許可された作業別一時領域に保存する。文面担当へは手順 2 の承認済み抜粋を渡す
4. **エスカレーション**: サブエージェントが `BLOCKED` / `NEEDS_CONTEXT` を返したら追加情報を渡して再ディスパッチ。解決不能ならユーザーへエスカレーション

## Phase 3 前処理: 対象リポ CC 規約の動的検出（メイン）

スキルは ai-instructions の CC 規約を決め打ちしない。Ph.3 ディスパッチ前に、**対象リポ固有の CC 運用**をメインが検出し、抜粋本文として message drafter へ渡す。

### 検出対象の分類

検出は 2 レイヤに分ける。**AI 起因コミットであることの開示はグローバル規約として常に維持し、動的検出の対象にしない**。

**A. グローバル常駐（検出対象外・常に適用）**

- **`Co-authored-by:` 行による AI 併記** — `topics/git/commit-messages.md` の「AI エージェントによるコミットであることがわかるよう `Co-authored-by:` を残す」条項に基づき、対象リポの履歴が使っていなくても付与する。対象リポの `AGENTS.md` / `CONTRIBUTING.md` 等に**明示的な除外指示**（例:「Co-authored-by 行は付けない」）がある場合のみ、ユーザー確認のうえ除外してよい

**B. 動的検出（対象リポに合わせる）**

- 件名の言語（英 / 日）と `type(scope): subject` 形式の採用有無
- `Breaking` の表記スタイル（`yes/no` / `なし` / `none` / `BREAKING CHANGE:` ブロックのみ）
- `Tests:` trailer の粒度（`pass/fail/skip` の簡潔形式 / 実施内容の自由記述）
- `Refs:` / `Closes:` / `Fixes:` の運用（issue 番号フォーマット含む）
- `Signed-off-by:` の有無

### 検出ソース（B 層向け、優先順位順）

1. 対象リポの `AGENTS.md` / `CLAUDE.md` / `CONTRIBUTING.md` 等にコミット規約の記述があれば抜粋
2. `docs/adr/` や `docs/conventions/` にコミット規約 ADR があれば抜粋
3. 上記が無ければ `git log -30 --pretty=format:"%H%n%s%n%b%n---"` で直近コミットのメッセージを観察してシグナル抽出

### message-drafter への受け渡し

検出結果（B 層）は `message-drafter-prompt.md` 側に貼り付ける CC 抜粋へ反映する。A 層（Co-authored-by）はこの検出結果に関わらず必ず付与対象として含める。

検出不能・曖昧な場合、および A 層の除外指示が疑わしい場合はユーザーへ確認する（AskUserQuestion 推奨）。

## Phase 4: Execution（メイン + Permission）

### 4-a. バックアップブランチ作成（無条件必須）

実行開始時点の HEAD を `BEFORE_SHA` として**必ずここで**キャプチャする。Ph.5 の G-1 検証で比較基準として使うため、soft-reset / rebase 等の書き換え操作より前に取得しないと、検証が自明に pass してガードレールが無効化される。

```sh
BEFORE_SHA=$(git rev-parse HEAD)
git branch backup/reconstructing-commits/<current-branch>/$(date +%Y%m%d%H%M%S) "$BEFORE_SHA"
```

直後、メインエージェントは TodoWrite に「作業完了時のクリーンアップ」タスクを追加する。description は self-contained（スキル再読不要で実行可能）とし、**作成した実 ref 名・列挙コマンド・承認手段・削除コマンド**を含める。`<branch>` / `<ts>` 部分は本実行で確定した値に置換すること。description テンプレート例:

> 作業完了時 cleanup: `backup/reconstructing-commits/<branch>/<ts>` の削除を提案する。
> 列挙: `git branch --list 'backup/reconstructing-commits/*'`
> 各 ref について AskUserQuestion で削除可否を確認 → `git branch -D <ref>`（未マージ ref のため `-d` 不可）。

削除は作業完了時に AskUserQuestion で承認を取得してから `git branch -D <ref>` で実行する（未マージ ref のため `-d` では削除不可）。手順詳細は §Session-end Cleanup を参照。

### 4-b. 実行手法の選択

Analyzer 出力の `interleaved` と `files_overlap` の組合せで分岐:

| 手法 | 採用条件 | 備考 |
|---|---|---|
| **cherry-pick chain**（推奨デフォルト） | `files_overlap: true` または `interleaved: true`、もしくは orchestration を単純に保ちたい場合 | `git reset --hard <base>` 後、各グループを順次 cherry-pick。`action: preserve` は `git cherry-pick <sha>`、`action: squash` は `git cherry-pick --no-commit <sha1> <sha2>... && git commit -F -`。conflict が per-commit で発生するので原因特定が容易 |
| **soft-reset + re-commit** | `interleaved: false` **かつ** `files_overlap: false` の場合のみ | `git reset --soft <base>` → グループ単位で `git add -- <files>` + `git commit -F -`（heredoc 経由）。最軽量だが、ファイル重複があると最初にそのファイルを add したグループへ全差分が吸収され、後続グループが空 commit になって粒度が壊れる |
| **rebase todo 注入** | 上記が採用できない、または非対話環境で todo レベルの制御が必要な場合 | `GIT_SEQUENCE_EDITOR` で todo 注入に加え、`reword` / `squash` / `fixup` のメッセージ編集で呼ばれる `$GIT_EDITOR` も併設する必要がある（`GIT_EDITOR=true` 等） |

**重要**: `files_overlap: true` のとき soft-reset 経路を採用してはいけない（G-1 は pass するが per-commit 粒度が失われる）。

conflict 発生 / 上記いずれも失敗時は **Propose-Only へ降格**。

呼び出し例:

```sh
# cherry-pick chain
git reset --hard <base>
git cherry-pick <sha-for-preserve-group>
git cherry-pick --no-commit <sha1> <sha2>
git commit -F - <<'EOF'
<composed message for squashed group>
EOF

# rebase todo 注入
GIT_SEQUENCE_EDITOR=<todo-injector> GIT_EDITOR=true git rebase -i <base>
```

### 4-c. 失敗時の自動復旧

Ph.4 のいずれかが失敗（非 0 exit）、または Ph.5 の G-1 不一致の場合:

```sh
git reset --hard backup/reconstructing-commits/<branch>/<ts>
```

これも Permission 対象。復旧後、失敗原因と手動対応提案をユーザーへ提示。

### 4-d. Permission 必須の書き込み操作（`topics/git/write-operations.md` 準拠）

各操作の前に**コマンドを提示してから** approve を要求する:

1. `git branch backup/reconstructing-commits/<branch>/<ts>` — バックアップ作成
2. `git reset --soft <base>` or `git rebase -i <base>` — 本体再構成
3. `git add -- <files>` — グループごと（事前に追加予定ファイル一覧を提示）
4. `git commit -F -` — heredoc でメッセージ流入（バッククォート事故防止）
5. （失敗時）`git reset --hard backup/reconstructing-commits/<branch>/<ts>` — 復旧
6. （ユーザー明示指示時のみ）`git push --force-with-lease` — `--force` は使わない

## Phase 5: Verification & Metrics（メイン）

### ハードガードレール

- **G-1 ツリー等価性**:
  ```sh
  BEFORE_TREE=$(git rev-parse "${BEFORE_SHA}^{tree}")
  AFTER_TREE=$(git rev-parse HEAD^{tree})
  [ "$BEFORE_TREE" = "$AFTER_TREE" ] || FAIL
  ```
  exit code のみを評価（diff 本文を読み込まない）。fail 時は §4-c の自動復旧を発火。

- **G-2a 履歴健全性（全グループ対象）**: `<base>` 維持 / 線形履歴（マージコミット 0）の 2 点を検証。squash の有無に関わらず pass すべき基本条件
- **G-2b Patch-id 包含（`action: preserve` グループのみ）**: `action: preserve` とマークされたグループは、元の単独コミットの diff と新コミットの diff が完全一致するはずなので、`git show <sha> | git patch-id` で比較して一致を確認する。`action: squash` グループは合成 diff の性質上 patch-id が一致しないため、G-2b の検証対象外。squash グループの内容保証は G-1 のツリー等価性が担う

### ソフトガードレール（警告のみ）

- **G-3 メッセージ規約準拠**（警告）: CC 形式 / 件名 50 文字 / `Breaking:` / `Tests:` / `Co-authored-by:`
- **G-4**: 新コミット数 == 原コミット数（再構成の価値が薄い）
- **G-5**: 1 グループの diff が 500 行超
- **G-6**: Analyzer warnings の継承

### メトリクス

`./metrics-schema.md` に定義した YAML スキーマを内部表現として生成。**ユーザーには YAML の生出力を見せず、メインが自然言語の要約を合成して提示**する。

要約に含める要素:
1. ガードレール結果（G-1 pass/fail を最初に）
2. 圧縮率・分布変化の要点（何→何になったか）
3. 規約違反の具体箇所と修正提案
4. 次アクション（PR 作成 / 手動修正 / force-push 必要性）
5. 失敗時のバックアップブランチ名と復旧結果

### ログ保存（デフォルト off）

ユーザー明示指示時のみ `.superpowers/logs/commit-reconstruction/<yyyyMMdd-HHmmss>.md` へ YAML を保存。保存前に `.gitignore` に `.superpowers/` が含まれるか verify（`[verify-first]`）。

## Session-end Cleanup

Ph.5 まで完了した後、メインエージェントは**作業完了時**（タスク完了 / セッション終了 / 完了報告作成前）に本スキル由来のバックアップブランチをクリーンアップ対象として提示する。

### 手順

1. 列挙: `git branch --list 'backup/reconstructing-commits/*'`
2. 各 ref について AskUserQuestion で削除可否を確認する。判断材料:
   - 当該セッションで作成か（refname 末尾の `<timestamp>` から推定。`<timestamp>` は `YYYYMMDDHHMMSS` 形式の 14 桁数字）
   - 当該セッションで Ph.5 G-1 が pass したか（会話文脈から判定。過去セッション作成の孤児で文脈が無い場合は「不明」とし、AskUserQuestion で「保留を推奨」として提示する）
   - 元ブランチ（refname の `<branch>` 部分）が PR マージ済み／作業完了済みか
   - 元ブランチが既に削除／rename されて存在しない場合は、親不在の旨を AskUserQuestion で提示してユーザー判断を仰ぐ
3. 承認された ref を `git branch -D <ref>` で削除（バックアップは未マージ ref のため `-d` では削除不可）

### §4-c 自動復旧で使用済みのバックアップ

復旧に使った後でも ref は残置される。ユーザーが手動修正に進んだか確認のうえ削除可否を判断し、不明確なら AskUserQuestion で「保留を推奨」として提示する（AskUserQuestion 自体は省略しない）。

### 親ブランチ名の抽出

`refname = backup/reconstructing-commits/<branch>/<timestamp>` で `<timestamp>` は 14 桁数字（`YYYYMMDDHHMMSS`）。`<branch>` がスラッシュを含む場合（例 `feature/foo`）でも、末尾の `/<14 桁数字>` を剥がした残りが親ブランチ名となる。

### 同一セッション内での確実性担保

Ph.4-a でバックアップを作成したメインエージェントは、作成直後に TodoWrite で作業完了時 cleanup タスクを追加する（§4-a 参照）。作業完了報告前に未消化 todo を処理する習性により、忘却リスクを最小化する。

### クロスセッション孤児

別セッションで作成され滞留したバックアップは、`topics/git/branching.md` §作業完了後のブランチ整理 の汎用 `backup/*` チェック規約により次回作業完了時に検出される。

## Propose-Only Output

Ph.4 をスキップし、以下を**標準出力で**提示（ファイルは書き出さない — ワークツリーを汚さない）:

1. `rebase-todo.txt` 内容（`--autosquash` 形式）
2. 各グループのコミットメッセージ（heredoc 形式）
3. 手動実行手順（具体的なコマンド列）

## Output Conventions

- **言語**: 日本語。git コマンド・SHA・ファイルパス等は英語/ASCII
- **コミットメッセージ**: `topics/git/commit-messages.md` の CC 日本語運用に準拠（Breaking / Tests / Co-authored-by 必須）
- **不確実箇所**: ユーザーに `AskUserQuestion` で選択を仰ぐ
- **報告形式**: 自然言語。YAML 生出力は内部表現のみ

## Prompt Templates

- `./analyzer-prompt.md` — Ph.1-2 Commit Analysis & Grouping サブエージェント
- `./message-drafter-prompt.md` — Ph.3 Message Drafting サブエージェント
- `./metrics-schema.md` — Ph.5 内部メトリクス YAML スキーマ
