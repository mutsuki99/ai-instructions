# ~/.ai-instructions

AI コーディングエージェント向けのグローバル指示を、短い常駐ルールと詳細トピックに分離して管理するリポジトリです。

## 目的
- ルールの正本を `core.md` と `topics/*.md` に集約し、重複を防ぐ。
- `entrypoints/*` から各ツール形式へ接続する。
- エージェントが必要な情報だけを段階的に読める構成にする。

## 主要ディレクトリ
- `core.md`: 常駐ルール + topics index（正本）
- `topics/`: 詳細ルール（正本）
- `entrypoints/`: 各ツール向けの入口（薄いアダプタ）
- `local/`: このリポジトリ専用の運用ルール
- `scripts/`: ローカル検証スクリプト
- `policy/`: 検証ルール定義と監視ベースライン

## エージェント利用フロー（最短）
1. 各ツールの既定ファイルを `entrypoints/*` へ symlink する。
2. ルール本文は `core.md` と `topics/*.md` を参照する。
3. ルール更新時はこのリポジトリを編集し、entrypoint には詳細を書き込まない。

### Codex CLI
```sh
mkdir -p ~/.codex
ln -sf ~/.ai-instructions/entrypoints/codex-AGENTS.md ~/.codex/AGENTS.md
```
Codex CLI は `@import` 非対応のため、`entrypoints/codex-AGENTS.md` は例外的に `core.md` の Always-on rules を転記しています。  
転記内容の同期は `policy/checks.json` の `must_include` チェックで検証します。

### Claude Code
```sh
mkdir -p ~/.claude
ln -sf ~/.ai-instructions/entrypoints/claude-CLAUDE.md ~/.claude/CLAUDE.md
```

### Codex App
- ローカルファイルを直接参照できないため、以下を手動で貼り付ける:
  - `entrypoints/codex-app-commit-instructions.md`
  - `entrypoints/codex-app-pr-instructions.md`
- `topics/git-workflow.md` / `topics/git-branching.md` / `topics/git-write-operations.md` / `topics/git-commit-messages.md` または `topics/pr.md` を更新した場合は、同じ変更内で上記 2 ファイルも必ず同期更新する。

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
- `topics/input-noise.md`: 入力ノイズ（制御シーケンス）正規化ルール

## ローカル運用ルール
- `local/repo-maintenance.md`: ローカル運用の詳細手順
- `local/global-rule-monitoring.md`: グローバルルール増減の継続監視ルール
- `local/ai-human-boundary.md`: AI 実行規約とヒューマンサイド運用の境界定義
- `core.md` / `topics/*.md` / `entrypoints/*` は配布用グローバル設定として扱い、
  ローカル専用の運用規約はここに直接埋め込まない。
- グローバル設定側（`core.md` / `topics/*.md` / `entrypoints/*`）から、
  `README.md` / `AGENTS.md` / `CLAUDE.md` などを参照・importしない。

## ローカル検証
```sh
./scripts/check-all.sh
```
- 検証内容:
  - ルール記述の整合性チェック（参照/同期/index）
  - サイズ/肥大化チェック（行数・token_count）
  - グローバルルール増減監視（baseline 比較）
- `hard` 閾値超過または整合性エラーは失敗として扱う。

## 開発環境セットアップ
```sh
uv sync --dev
./scripts/check-all.sh
```
