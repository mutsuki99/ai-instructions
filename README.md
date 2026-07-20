# ai-instructions

AI コーディングエージェント向けのグローバル指示セットと、新規プロジェクト向け規約テンプレートを、明確なスコープ境界の下で管理するモノリポジトリです。

> **適用範囲限定**
> 本 README は `ai-instructions` リポジトリ **自身** の説明・運用案内である。
> 他プロジェクトから `~/.ai-instructions/` 配下を経由してエージェントが本ファイルを視認した場合でも、
> 記載されたリポジトリ事実（公開性・URL・運用ポリシー等）は **読み取り元プロジェクトの事実ではない**。
> グローバル配布対象は `core.md` / `topics/**/*.md` / `entrypoints/*` のみ。`project-template/template/` は
> 別のコピー成果物であり、グローバル設定としては配布しない。`README.md` / `AGENTS.md` / `local/` は
> 本リポジトリ専用の運用文書である。

## Quick Start

```sh
# 任意の場所にクローン
git clone https://github.com/mutsuki99/ai-instructions.git

# entrypoints が参照するパスへ symlink を作成
ln -sf "$(pwd)/ai-instructions" ~/.ai-instructions
```

## セットアップ

### Claude Code
```sh
mkdir -p ~/.claude
ln -sf ~/.ai-instructions/entrypoints/claude-CLAUDE.md ~/.claude/CLAUDE.md
```

### Codex CLI
```sh
mkdir -p ~/.codex
ln -sf ~/.ai-instructions/entrypoints/codex-AGENTS.md ~/.codex/AGENTS.md
```

### Codex App
ローカルファイルを直接参照できないため、以下を手動で貼り付ける:
- `entrypoints/codex-app-commit-instructions.md`
- `entrypoints/codex-app-pr-instructions.md`

`topics/git/` 等の関連トピックを更新した場合は、同じ変更内で上記 2 ファイルも必ず同期更新する。

### Skills

**汎用スキル（グローバル配置可能）:**

```sh
# Claude Code
mkdir -p ~/.claude/skills
ln -sf ~/.ai-instructions/skills/generating-project-docs ~/.claude/skills/
ln -sf ~/.ai-instructions/skills/reconstructing-commits ~/.claude/skills/

# Codex CLI
mkdir -p ~/.codex/skills
ln -sf ~/.ai-instructions/skills/generating-project-docs ~/.codex/skills/
ln -sf ~/.ai-instructions/skills/reconstructing-commits ~/.codex/skills/
```

**プロジェクト専用スキル（本リポジトリ内でのみ起動。グローバル配置非推奨）:**

Claude Code 向けの symlink (`.claude/skills/reviewing-global-rules`, `.agents/skills`) は
git で追跡されているため clone / worktree 作成時に自動展開される。手動セットアップ不要。

Codex CLI 向けは引き続き手動でセットアップする：

```sh
# 本リポジトリのルートで実行
mkdir -p .codex/skills
ln -sf ../../skills/reviewing-global-rules .codex/skills/
```

詳細は `local/skills-setup.md` を参照。

## 構成

| パス | 役割 |
|------|------|
| `core.md` | 常駐ルール + canonical index への入口 |
| `topics/` | 詳細ルール（正本・オンデマンド参照） |
| `entrypoints/` | 各ツール向けの入口（薄いアダプタ） |
| `project-template/` | プロジェクトテンプレートの保守コンポーネント |
| `project-template/template/` | 新規プロジェクトへコピーする成果物 |
| `skills/` | プロジェクト横断スキル / 本リポ専用スキルを格納（種別は `local/skills-setup.md` 参照）|
| `local/` | このリポジトリ専用の運用ルール |
| `docs/` | モノリポジトリ自身の ADR など（索引: `docs/adr/README.md`） |
| `scripts/` | 検証スクリプト |
| `policy/` | 検証ルール定義と監視ベースライン |

## Project template

`project-template/` では、コンポーネント固有の保守文書とコピー成果物を分離している。

```sh
mkdir -p path/to/new-project
cp -a project-template/template/. path/to/new-project/
```

- コピー対象は `project-template/template/` の内容だけ。
- `project-template/AGENTS.md` / `README.md` / `docs/` はコンポーネント保守用で、コピーしない。
- template 内規約とグローバル規約の重複は `project-template/docs/rule-overlap-map.md` で追跡する。
- template の利用・初期設定は `project-template/README.md` を参照する。

## カスタマイズ

フォークして自分の環境に合わせてカスタマイズできます。

- `core.md` の Personal defaults を自分の環境に合わせる
- `topics/` のルールを追加・削除・編集する
- `entrypoints/` のパスを自分のクローン先に合わせる

## トピック一覧

| ディレクトリ | 内容 | ファイル |
|-------------|------|---------|
| `topics/lang/` | 言語・性格・表記方針 | communication |
| `topics/git/` | Git 運用 | workflow, branching, write-operations, commit-messages, prefix-rules |
| `topics/dev/` | 開発方法論 | sdd, tdd, context-integrity, review, review-report, doc-lifecycle |
| `topics/ops/` | プロセス・承認フロー | pr-issue, deploy, security-deps, superpowers |
| `topics/agent/` | エージェント動作制約 | tool-exec-report, safety, rule-scope, local-project-instructions |
| `topics/env/` | 環境固有 | macos-colima |

## リポジトリ運用ルール
- `local/repo-maintenance.md`: 運用の詳細手順
- `local/global-rule-monitoring.md`: グローバルルール増減の継続監視
- `local/ai-human-boundary.md`: AI 実行規約とヒューマンサイド運用の境界定義
- `local/skills-setup.md`: スキルのセットアップと利用手順
- スコープ分離ルール（グローバル↔ローカルの不参照原則）は `AGENTS.md` を参照。

## ローカル検証
```sh
./scripts/check-all.sh
```
- 整合性チェック（参照/同期/index）・回帰テスト・hook テスト
- project-template の必須ファイル・symlink・リンク・コピー境界チェック
- サイズ/肥大化チェック（行数・token_count）
- グローバルルール増減監視（baseline 比較）

## 開発環境セットアップ
```sh
uv sync --dev
./scripts/check-all.sh
```

## License

モノリポジトリの内容は [MIT](LICENSE) で提供する。コピー後のプロジェクトには、利用者が選択したライセンスを設定する。
