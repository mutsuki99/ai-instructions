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
```

Codex CLI は `~/.codex/skills/` 配下のスキルを自動認識する。

## プロジェクト専用スキルのセットアップ

`reviewing-global-rules` 等の「本プロジェクト専用」スキルは、グローバル配置すると
他プロジェクトで誤起動するリスクがあるため、本リポジトリ内のみで起動できるよう
プロジェクトレベル配置（symlink）のみを採用する。

### Claude Code 向け（symlink は git 管理済み）

本リポジトリでは `.gitignore` を例外指定（`!.claude/skills/`, `!.claude/skills/**`, `!.agents/`）し、
以下の symlink を git で追跡している：

- `.claude/skills/reviewing-global-rules → ../../skills/reviewing-global-rules`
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
```

## スキル一覧

| スキル名 | 呼び出し名 | 配置 | 説明 |
|---------|-----------|------|------|
| generating-project-docs | `generating-project-docs` | グローバル可 | ドキュメント未整備のプロジェクトに AGENTS.md + README.md + docs/ を生成・拡充 |
| reconstructing-commits | `reconstructing-commits` | グローバル可 | AI ツール起因の細切れコミットを目的単位へ再構成（前後の最終差分一致をハードガード） |
| reviewing-global-rules | `reviewing-global-rules` | **本プロジェクト専用** | グローバルルール（`core.md` / `topics/**/*.md` / `entrypoints/*.md`）を 7 軸で段階レビュー。他プロジェクトでの起動禁止。 |

## スキルの呼び出し方

### Claude Code

スキルは以下の方法で起動される:

1. Skill tool 経由: エージェントが description のトリガー条件に一致すると自動で読み込む
2. ユーザー指示: 「generating-project-docs スキルを使って」等の明示的な指示

### Codex CLI

AGENTS.md やユーザー指示でスキル名を参照し、エージェントがスキルファイルを読み込む。

## 新規スキル追加時の手順

1. `skills/{skill-name}/SKILL.md` を作成
   - frontmatter に `name` と `description` を記載
   - `description` は "Use when..." で始め、トリガー条件のみ記載 (ワークフロー要約は書かない)
2. 必要に応じてサブエージェントプロンプト等の補助ファイルを同ディレクトリに配置
3. シンボリックリンクを各ツールのスキルディレクトリに作成
4. `README.md` の「スキル一覧」テーブルを更新
5. この `local/skills-setup.md` の「スキル一覧」テーブルも更新
