# ai-instructions

AI コーディングエージェント向けのグローバル指示セット。短い常駐ルールと詳細トピックに分離し、必要な情報だけを段階的に読み込む構成です。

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

`topics/git-workflow.md` 等の関連トピックを更新した場合は、同じ変更内で上記 2 ファイルも必ず同期更新する。

### Skills
```sh
# Claude Code
mkdir -p ~/.claude/skills
ln -sf ~/.ai-instructions/skills/generating-project-docs ~/.claude/skills/

# Codex CLI
mkdir -p ~/.codex/skills
ln -sf ~/.ai-instructions/skills/generating-project-docs ~/.codex/skills/
```

## 構成

| パス | 役割 |
|------|------|
| `core.md` | 常駐ルール + topics index（正本） |
| `topics/` | 詳細ルール（正本・オンデマンド参照） |
| `entrypoints/` | 各ツール向けの入口（薄いアダプタ） |
| `skills/` | プロジェクト横断で使える汎用スキル |
| `local/` | このリポジトリ専用の運用ルール |
| `scripts/` | 検証スクリプト |
| `policy/` | 検証ルール定義と監視ベースライン |

## カスタマイズ

フォークして自分の環境に合わせてカスタマイズできます。

- `core.md` の Personal defaults を自分の環境に合わせる
- `topics/` のルールを追加・削除・編集する
- `entrypoints/` のパスを自分のクローン先に合わせる

## トピック一覧

- `topics/language.md`: 日本語優先・英語補助の表記方針
- `topics/personality.md`: 性格方針
- `topics/security-deps.md`: 依存追加時のセキュリティ要件と承認フロー
- `topics/git-workflow.md`: Git 運用ルールの総合入口
- `topics/prefix-rules.md`: 許可ルールの prefix 正規化（git/gh/aws read-only）
- `topics/git-branching.md`: ブランチ作成起点・分岐前同期・push 前同期
- `topics/git-write-operations.md`: git 書き込み操作の安全実行フロー
- `topics/git-commit-messages.md`: コミットメッセージとバッククォート事故防止
- `topics/sdd.md`: SDD（仕様駆動開発）運用ルール
- `topics/context-integrity.md`: Context Rot / Confusion / Poisoning 対策ルール
- `topics/pr.md`: PR 作成・レビュー運用
- `topics/tdd.md`: TDD 運用ルール
- `topics/deploy.md`: デプロイ運用ルール
- `topics/macos-colima.md`: macOS × Docker（colima）運用指針
- `topics/chinese-mix.md`: 中国語（簡体字/繁体字）混入防止ルール
- `topics/tool-exec-report.md`: ツール実行時の影響報告
- `topics/input-noise.md`: 入力ノイズ（制御シーケンス）正規化ルール
- `topics/safe-behavior.md`: 調査時の read-only 制約・想定外時の中断報告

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
- 整合性チェック（参照/同期/index）
- サイズ/肥大化チェック（行数・token_count）
- グローバルルール増減監視（baseline 比較）

## 開発環境セットアップ
```sh
uv sync --dev
./scripts/check-all.sh
```

## License

[MIT](LICENSE)
