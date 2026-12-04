# スキルのセットアップと利用

## 概要

`skills/` にはプロジェクト横断で使える汎用スキル、および本リポジトリ専用のスキルを格納する。スキルごとの種別は §「スキル一覧」の **配置** 列を参照。

- グローバル配布ルール (`core.md` / `topics/`) とは独立したスコープ
- 各スキルは `skills/{skill-name}/SKILL.md` を正本とする
- SKILL.md の YAML frontmatter (`name` + `description`) がスキル発見に使われる

## Claude Code でのセットアップ

### 方法 A: ユーザーレベル (推奨)

全プロジェクトからスキルを利用可能にする。

```sh
mkdir -p ~/.claude/skills
ln -sf ~/.ai-instructions/skills/generating-project-docs ~/.claude/skills/
ln -sf ~/.ai-instructions/skills/reconstructing-commits ~/.claude/skills/
ln -sf ~/.ai-instructions/skills/pr-review-loop ~/.claude/skills/
ln -sf ~/.ai-instructions/skills/reviewing-changes ~/.claude/skills/
ln -sf ~/.ai-instructions/skills/orchestrate ~/.claude/skills/
```

Claude Code は `~/.claude/skills/` 配下の各ディレクトリの `SKILL.md` を自動発見する。
frontmatter の `name` フィールドが Skill tool からの呼び出し名になる。

### 方法 B: プロジェクトレベル

特定プロジェクトでのみスキルを利用可能にする。

```sh
cd /path/to/project
mkdir -p .claude/skills
ln -sf ~/.ai-instructions/skills/generating-project-docs .claude/skills/
```

## Codex CLI でのセットアップ

```sh
mkdir -p ~/.codex/skills
ln -sf ~/.ai-instructions/skills/generating-project-docs ~/.codex/skills/
ln -sf ~/.ai-instructions/skills/reconstructing-commits ~/.codex/skills/
ln -sf ~/.ai-instructions/skills/pr-review-loop ~/.codex/skills/
ln -sf ~/.ai-instructions/skills/reviewing-changes ~/.codex/skills/
ln -sf ~/.ai-instructions/skills/orchestrate ~/.codex/skills/
```

`pr-review-loop` は 2 つのエージェントが役割を分担して使うため、Claude Code と Codex CLI の
**両方**へ配置する。

Codex CLI は `~/.codex/skills/` 配下のスキルを自動認識する。

## プロジェクト専用スキルのセットアップ

`reviewing-global-rules` 等の「本プロジェクト専用」スキルは、グローバル配置すると
他プロジェクトで誤起動するリスクがあるため、本リポジトリ内のみで起動できるよう
プロジェクトレベル配置（symlink）のみを採用する。

### Claude Code 向け（symlink は git 管理済み）

本リポジトリでは `.gitignore` を例外指定（`!.claude/skills/`, `!.claude/skills/**`, `!.agents/`）し、
以下の symlink を git で追跡している：

- `.claude/skills/reviewing-global-rules → ../../skills/reviewing-global-rules`
- `.claude/skills/check-public-push → ../../skills/check-public-push`
- `.agents/skills → ../.claude/skills`

そのため **clone / worktree 作成時にも自動展開される**。手動セットアップは不要。

新規 worktree でリンクが欠落している場合は、`git checkout HEAD -- .claude/skills/ .agents/skills`
で復元できる。

### Codex CLI 向け（symlink は未追跡）

`.codex/` は引き続き `.gitignore` 全体対象のため、clone / worktree 直後はユーザー自身で
以下を実行する：

```sh
# 本リポジトリのルートで実行
mkdir -p .codex/skills
ln -sf ../../skills/reviewing-global-rules .codex/skills/
ln -sf ../../skills/check-public-push .codex/skills/
```

## スキル一覧

| スキル名 | 呼び出し名 | 配置 | 説明 |
|---------|-----------|------|------|
| generating-project-docs | `generating-project-docs` | グローバル可 | 同梱テンプレートによる文書の推奨配置、差分評価・移行・選択導入・一式配備・再評価。文書・規約の生成と Business 要件の整理にも対応 |
| reconstructing-commits | `reconstructing-commits` | グローバル可 | AI ツール起因の細切れコミットを目的単位へ再構成（前後の最終差分一致をハードガード） |
| pr-review-loop | `pr-review-loop` | グローバル可 | 2 つの AI エージェントが PR 上でレビューと対応を往復し、reviewer 役が Green と判定するまで自走。役割はツール非固定 |
| reviewing-changes | `reviewing-changes` | グローバル可 | commit・PR 作成・merge 前のコード/文書を専任担当で最終評価。承認後の自動再起動を抑止し、GREEN / RED / UNKNOWN を会話報告 |
| orchestrate | `orchestrate` | グローバル可 | 明確な単体作業は低消費モデルの高推論設定、要件・設計は事実確認と高能力の判断に分割して委譲する |
| reviewing-global-rules | `reviewing-global-rules` | **本プロジェクト専用** | グローバルルール（`core.md` / `topics/**/*.md` / `entrypoints/*.md`）を 7 軸で段階レビュー。他プロジェクトでの起動禁止。 |
| check-public-push | `check-public-push` | **本プロジェクト専用** | 公開 GitHub へ `main` を push する前に、公開されるコミット履歴の漏洩を点検する |

## スキルの呼び出し方

### Claude Code

スキルは以下の方法で起動される:

1. Skill tool 経由: エージェントが description のトリガー条件に一致すると自動で読み込む
2. ユーザー指示: 「generating-project-docs スキルを使って」等の明示的な指示

### Codex CLI

AGENTS.md やユーザー指示でスキル名を参照し、エージェントがスキルファイルを読み込む。

### orchestrate の利用

Codex では `$orchestrate <依頼内容>`、Claude Code では `/orchestrate <依頼内容>` で使う。
スキル名またはオーケストレータ役の明示指定を適用条件とし、通常の実装・調査依頼には適用しない。
共通本文は標準 frontmatter のみを使い、ツール固有の自動起動制御や fork 設定には依存しない。

本リポジトリでの確認用に `.claude/skills/orchestrate → ../../skills/orchestrate` を追跡し、
既存の `.agents/skills` 経由でも同じ正本を読める。全プロジェクトで使う配置は上記の
ユーザーレベルの手順で別途行う。worktree の変更は、そのリンク先へ反映するまで全体には適用されない。

## 新規スキル追加時の手順

1. `skills/{skill-name}/SKILL.md` を作成
   - frontmatter に `name` と `description` を記載
   - `description` は "Use when..." で始め、トリガー条件のみ記載 (ワークフロー要約は書かない)
2. 必要に応じてサブエージェントプロンプト等の補助ファイルを同ディレクトリに配置
3. シンボリックリンクを各ツールのスキルディレクトリに作成
4. この `local/skills-setup.md` の「スキル一覧」テーブルと配置コマンドを更新
   （`README.md` §Skills は本ファイルへ委譲しているため、個別スキルの追記は不要）
