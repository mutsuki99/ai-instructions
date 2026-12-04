# ai-instructions

AI コーディングエージェント向けグローバル規約と、新規プロジェクト向け規約テンプレートを管理するモノリポジトリです。

> 本文は `ai-instructions` 自身の案内です。他プロジェクトから `~/.ai-instructions/` 経由で
> 見えても、そのプロジェクトの事実や規約として扱いません。グローバル配布対象は
> `core.md` / `topics/**/*.md` / `entrypoints/*` だけです。

## Quick Start

```sh
git clone https://github.com/mutsuki99/ai-instructions.git
ln -sf "$(pwd)/ai-instructions" ~/.ai-instructions
```

### Entrypoints

```sh
# Claude Code
mkdir -p ~/.claude
ln -sf ~/.ai-instructions/entrypoints/claude-CLAUDE.md ~/.claude/CLAUDE.md

# Codex CLI
mkdir -p ~/.codex
ln -sf ~/.ai-instructions/entrypoints/codex-AGENTS.md ~/.codex/AGENTS.md
```

`core.md` を読むグローバルエントリポイントは、`~/.ai-instructions/spot-rules.md` があれば追加で読み込みます。このファイルはリポジトリルートの Git 除外対象です。

Codex App には次の短縮指示を手動で設定します。

- `entrypoints/codex-app-commit-instructions.md`
- `entrypoints/codex-app-pr-instructions.md`

関連する Git / PR 規約を変えた場合は、同じ変更内で上記 2 ファイルも必ず同期更新します。

### Skills

汎用 skill と本リポジトリ専用 skill の配置方法は `local/skills-setup.md` を参照してください。

## 構成

| パス | 役割 |
|---|---|
| `core.md` | 常駐ルールとtopicへの入口 |
| `topics/` | オンデマンドで読む詳細規約の正本 |
| `entrypoints/` | ツール別の薄いアダプタ |
| `skills/generating-project-docs/project-template/` | プロジェクトテンプレート保守コンポーネント |
| `skills/generating-project-docs/project-template/template/` | 新規プロジェクトへコピーする成果物 |
| `skills/` | 汎用・リポジトリ専用skills |
| `local/` | このリポジトリ固有の運用 |
| `docs/` | ADRなど（索引: `docs/adr/README.md`） |
| `scripts/` / `policy/` | 検証実装と設定 |

## トピック一覧

| ディレクトリ | 内容 | ファイル |
|---|---|---|
| `topics/lang/` | 言語・表記 | communication, datetime |
| `topics/git/` | Git運用 | workflow, branching, write-operations, commit-messages |
| `topics/dev/` | 開発・レビュー | sdd, tdd, error-logging, context-integrity, review, doc-lifecycle |
| `topics/ops/` | プロセス | pr-issue, deploy, security-deps |
| `topics/agent/` | エージェント動作 | tool-exec-report, safety, rule-scope, local-project-instructions, monitoring-signal-precheck, doc-lookup, task-routing, role-review, session-closeout |
| `topics/env/` | 環境固有 | macos-colima |

## Project template

[`generating-project-docs`](skills/generating-project-docs/SKILL.md) は、テンプレートの推奨配置との比較、
選択導入、移行、一式の配備、再評価に使えます。手動で配備する場合は
[`template/` のコピー手順](skills/generating-project-docs/project-template/README.md) を参照してください。
リポジトリ直下の `project-template` は、従来の手動コピーパスを維持するための symlink です。

## リポジトリ運用

- 基本手順・同期・公開範囲: `local/repo-maintenance.md`
- footprint監視: `local/global-rule-monitoring.md`
- AIと人の責務境界: `local/ai-human-boundary.md`
- skill設定: `local/skills-setup.md`
- プロジェクト規約とスコープ境界: `AGENTS.md`

## ローカル検証

```sh
uv sync --dev
./scripts/check-all.sh
```

- 整合性チェック・回帰・hookテスト
- project-templateの構造・リンク・コピー境界
- サイズ/肥大化チェックとglobal footprint

## License

[MIT](LICENSE)。コピー後のプロジェクトには利用者が選択したライセンスを設定してください。
