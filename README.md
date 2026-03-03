# ~/.ai-instructions

AI コーディングエージェント向けのグローバル指示を、短い常駐ルールと詳細トピックに分離して管理するリポジトリです。

## 目的
- ルールの正本を `core.md` と `topics/*.md` に集約し、重複を防ぐ。
- `entrypoints/*` から各ツール形式へ接続する。
- エージェントが必要な情報だけを段階的に読める構成にする。
- Codex CLI / Claude Code / etc 向けのグローバル設定整備を優先し、`AGENTS.md` など単一ツールのローカル規約に依存しすぎない。

## ディレクトリ構成
```text
~/.ai-instructions/
├── AGENTS.md                       # このリポジトリ編集時のプロジェクトルール
├── core.md                         # 常駐ルール + topics index（正本）
├── topics/                         # 詳細ルール（正本）
│   ├── language.md
│   ├── personality.md
│   ├── security-deps.md
│   ├── git-workflow.md
│   ├── pr.md
│   ├── tdd.md
│   ├── macos-colima.md
│   ├── chinese-mix.md
│   └── input-noise.md
├── entrypoints/
│   ├── codex-AGENTS.md             # Codex CLI 用グローバル入口
│   ├── codex-app-commit-instructions.md # Codex App の Commit Instructions 用
│   ├── codex-app-pr-instructions.md     # Codex App の PR Instructions 用
│   └── claude-CLAUDE.md            # Claude Code 用グローバル入口
├── policy/
│   └── checks.json                 # ローカル検証ルール定義
├── scripts/
│   ├── check-consistency.py        # 整合性チェック
│   ├── check-size.py               # サイズ/肥大化チェック
│   └── check-all.sh                # ローカル検証一括実行
└── CLAUDE.md                       # このリポジトリ専用の Claude 入口
```

## エージェント利用フロー
1. 通常利用では、各ツールの既定ファイルを `entrypoints/*` へ symlink する。
2. 実際のルール本文は `core.md` と `topics/*.md` を参照する。
3. ルールを更新する場合は、このリポジトリを編集し、エントリポイントには詳細を書き込まない。

### Codex CLI
```sh
mkdir -p ~/.codex
ln -sf ~/.ai-instructions/entrypoints/codex-AGENTS.md ~/.codex/AGENTS.md
```

### Claude Code
```sh
mkdir -p ~/.claude
ln -sf ~/.ai-instructions/entrypoints/claude-CLAUDE.md ~/.claude/CLAUDE.md
```

### Codex App
- Codex App ではローカルファイルを直接参照できないため、以下を手動で貼り付けて使う:
  - `entrypoints/codex-app-commit-instructions.md`
  - `entrypoints/codex-app-pr-instructions.md`
- `topics/git-workflow.md` または `topics/pr.md` を更新した場合は、同じ変更内で上記 2 ファイルも必ず同期更新する。

## 想定環境
- OS: macOS
- シェル: zsh（bash でも可）
- 必須ツール: `git`, `uv`（依存管理と実行に使用）
- Python は `uv` が管理する `.venv` を使用する（手動インストール前提にしない）。

## 開発環境セットアップ（`check-all.sh` 実行まで）
```sh
git clone <repo-url> ~/.ai-instructions
cd ~/.ai-instructions
uv sync --dev
./scripts/check-all.sh
```

## ローカル検証
- このリポジトリでは、GitHub への push を前提にしないため、検証はローカル実行を正とする。
- 検証コマンド:
```sh
./scripts/check-all.sh
```
- 検証内容:
  - ルール記述の整合性チェック（参照/同期/index）
  - ファイル肥大化チェック（行数・token_count）
- チェック指標:
  - `lines`（行数）: 可読性/レビュー容易性の維持
  - `token_count`（`gpt-5` ベース）: AI トークン増加リスクの抑制
- 推奨タイミングは「変更の区切りごと」と「コミット直前」の 2 回。
- 結果表示は日本語で行い、`soft` 閾値超過は warning として整理/分割提案を表示する。
- `hard` 閾値超過または整合性エラーは失敗として扱う。

## トピック一覧
- `topics/language.md`: 日本語優先・英語補助の表記方針
- `topics/personality.md`: 性格方針（プロフェッショナル寄り、丁寧、親しみやすさと厳しさの中庸）
- `topics/security-deps.md`: 依存追加時のセキュリティ要件と承認フロー
- `topics/git-workflow.md`: Git 運用ルール（事故防止、コミット、push/rebase）
- `topics/pr.md`: PR 作成・レビュー運用（サイズ基準、テンプレ）
- `topics/tdd.md`: TDD 運用ルール（Red-Green-Refactor、完了条件、例外）
- `topics/macos-colima.md`: macOS × Docker（colima）運用指針
- `topics/chinese-mix.md`: 中国語（簡体字/繁体字）混入防止ルール
- `topics/input-noise.md`: 入力ノイズ（制御シーケンス）正規化ルール

## このリポジトリを編集する場合
- プロジェクトルールは `AGENTS.md` を参照する。
- ファイル編集前に `git branch --show-current` で現在ブランチを確認し、`main` / `master` または今回タスクと不一致のブランチなら作業ブランチを作成/切り替える（例外指示がある場合を除く）。
- `core.md` / `topics/*.md` / `entrypoints/*` は配布用グローバル設定として扱い、このリポジトリ専用ルールは `AGENTS.md` / `README.md` に分離して記載する。
- グローバル設定側（`core.md` / `topics/*.md` / `entrypoints/*`）から、`README.md` / `AGENTS.md` / `CLAUDE.md` のようなプロジェクト専用ドキュメントを参照・importしない。
- ルール本文の正本は `core.md` と `topics/*.md`。同一規定を他ファイルへ再定義しない。
- `topics` を追加・削除・改名した場合は、同じ変更で `README.md` と `core.md` の index を更新する。
- 常駐ルールを変更した場合は、`entrypoints/codex-AGENTS.md` と `entrypoints/claude-CLAUDE.md` の影響を確認する。
- このリポジトリでは `git push` を行わず、変更はローカルコミットで管理する（リモート反映は明示指示時のみ）。
