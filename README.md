# ~/.ai-instructions セットアップ

この zip は、アップロードされた AGENTS.md を「短い常駐(core) + トピック別詳細(topics) + ツール別エントリポイント(entrypoints)」へ分割したものです。

## ファイル一覧
- core.md
- topics/
  - language.md
  - security-deps.md
  - git-workflow.md
  - pr.md
  - macos-colima.md
  - chinese-mix.md
  - input-noise.md
- entrypoints/
  - codex-AGENTS.md
  - claude-CLAUDE.md

## 配置（推奨）
1) 展開して `~/.ai-instructions/` に置く
2) エントリポイントを各ツールの既定パスへ symlink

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

## 運用のコツ（最小）
- core.md は肥大化させない（憲法 + index 程度）
- 詳細は topics に追い出す（必要時に読む）
- Codex は import がない前提なので、AGENTS.md は短く保つ
- Claude は import / オンデマンド読み込みができるので、重い章はコメントアウト運用も可能
