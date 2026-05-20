# entrypoint / ツール非依存条項整理 設計

> **ステータス**: 採用（2026-05-20）。reviewing-global-rules スキル軸横断レビュー（2026-05-19）の compatibility-001/005/009 を反映した ADR。3 項目一括実装。実装は同日コミットで反映する。

## 背景

reviewing-global-rules スキル軸横断レビューで、ツール固有名がグローバル配布物に直接埋め込まれ、複数ツール対応の汎用性が損なわれる箇所が指摘された:

- compatibility-001: `AskUserQuestion` ツール使用規約が `entrypoints/claude-CLAUDE.md` にのみ存在し、Codex 側に同等ポリシーがない
- compatibility-005: Codex の `Co-authored-by` 正準アドレスが Codex App entrypoint にのみハードコードされており、commit-messages.md には正準が無い
- compatibility-009: Claude Code 固有の `@~/` import 構文の対応関係を説明する正本的な場所が無く、新規 entrypoint 追加時のパターンが暗黙知

## 目的

ツール非依存の「意図」をグローバル正本に置き、各 entrypoint はその意図を各ツールのツール固有実装にマッピングする構造に整理する。新規 entrypoint 追加時のパターンも明文化する。

## 提案

### 1. 「構造化質問 UI」のツール非依存条項を core.md または rule-scope.md に追加

**現状**: `entrypoints/claude-CLAUDE.md` L11 のみに「ユーザーに選択・判断を求める場合は `AskUserQuestion` ツールを使うこと」と記載。

**提案**:
- core.md Always-on rules に **追加しない**（常駐肥大対策の方針に反する）
- 代わりに `topics/agent/tool-exec-report.md` に新節「ユーザーへの選択・判断要求」を追加（ツール実行報告と近い責務）
- 内容: 「ユーザーに選択・判断を求める場合は、利用ツールが提供する構造化質問 UI を優先する」
- 各 entrypoint で具体ツール名を補足:
  - claude-CLAUDE.md: 既存の `AskUserQuestion` 言及を残す
  - codex-AGENTS.md: 「Codex CLI / Codex App では同等の選択肢提示機能があればそれを優先する」を追加

### 2. AI 帰属表記の正準アドレスを `topics/git/commit-messages.md` に集約

**現状**:
- `topics/git/commit-messages.md` L33: 「`Co-authored-by:` を残す」とのみ（正準アドレスなし）
- `entrypoints/codex-app-commit-instructions.md` L43: `Co-authored-by: Codex <codex@openai.com>` ハードコード
- `topics/ops/pr-issue.md` L96-97: PR 用の `🤖 Generated with [Claude Code]` / `🤖 Generated with Codex`

**提案**:
`topics/git/commit-messages.md` の「Conventional Commits 日本語運用」節に AI 帰属表記の正準表を追加:

```markdown
### AI エージェントの Co-authored-by 正準表記

| ツール | Co-authored-by 行 |
|---|---|
| Claude Code | `Co-authored-by: Claude <noreply@anthropic.com>` |
| Codex | `Co-authored-by: Codex <codex@openai.com>` |

具体アドレスはツール提供元の公式案内に従う。本表は記録時点の正準値。
```

`entrypoints/codex-app-commit-instructions.md` のひな形は「`Co-authored-by:` 行を残す（正準は commit-messages.md 参照）」へ簡略化、ただし Codex App は entrypoint 完結性が必要なため最小限のひな形維持。

### 3. 「新規 entrypoint 追加時のパターン」を AGENTS.md に明文化

**現状**: 各 entrypoint は core.md の参照方式が暗黙知（Claude Code は `@~/` import、Codex CLI は自然言語指示）。

**提案**:
`AGENTS.md` の「新規条項追加時の分類指針」節の隣に新節「新規 entrypoint 追加時の core.md 参照パターン」を追加:

```markdown
## 新規 entrypoint 追加時の core.md 参照パターン

新規ツール用の entrypoint を `entrypoints/` 配下に追加する場合、core.md の読み込み方式は各ツールの memory / import 仕様に従う。代表的な対応:

| ツール | 参照方式 |
|---|---|
| Claude Code | `@~/.ai-instructions/core.md` 構文 (memory import) |
| Codex CLI / Codex App | 自然言語指示で「最初のアクション前に `~/.ai-instructions/core.md` を読み込むこと」と明記 |
| その他（Gemini 等） | ツールの memory / import 仕様に従う |

entrypoint は「core.md 読込前でも遵守すべき安全ルール」のみを含め、core.md と差分が出た場合は core.md 側を優先することを明示する。
```

AGENTS.md は本リポジトリ用ドキュメントなので、グローバル配布物（core.md / topics / entrypoints）のスコープには入らない。プロジェクト固有事実（パス `~/.ai-instructions/` 等）を含めても OK。

## 影響範囲

### 変更ファイル
- `topics/agent/tool-exec-report.md`: 新節「ユーザーへの選択・判断要求」追加
- `topics/git/commit-messages.md`: 新節「AI エージェントの Co-authored-by 正準表記」追加
- `entrypoints/claude-CLAUDE.md`: 既存 AskUserQuestion 条項に正本参照を追加
- `entrypoints/codex-AGENTS.md`: 構造化質問 UI 条項を追加
- `entrypoints/codex-app-commit-instructions.md`: ひな形末尾の Co-authored-by を「正準は commit-messages.md 参照」スタイルに微調整（または現状維持）
- `AGENTS.md`: 新節「新規 entrypoint 追加時の core.md 参照パターン」追加

### 機械チェック影響
- check-consistency.py の `codex_app_sync.required_keywords` に `Co-authored-by` などが含まれる場合、書き方変更でマッチに影響する可能性あり（要 dry-run）
- forbidden_patterns の `~/.ai-instructions/` 系チェックに引っかからないか確認（AGENTS.md は除外対象のはず）

### リスク
1. **正準アドレスの陳腐化**: ベンダー側のアドレス変更時、commit-messages.md 1 箇所更新で済む構造になるが、変更検知の仕組みは別途必要
2. **entrypoint の最小完結性**: Codex App は短縮ルールの自己完結性が要件なので、`Co-authored-by` を「参照のみ」にすると Codex App ユーザーが正準値を解決できない。ひな形には引き続き具体値を残す前提

## 代替案

### E1. 構造化質問 UI 条項を core.md に追加

→ 否決理由: ADR-A の常駐肥大対策方針に反する。トリガー語のみ core.md に置き、詳細は topic に外出しすべき

### E2. 各個別所見（001/005/009）を別 ADR に分割

→ 否決理由: 3 つの所見は「ツール非依存」「entrypoint 整理」の共通テーマで、まとめて記録する方が議論しやすい

## 採用後の作業

1. `topics/agent/tool-exec-report.md` に新節追加
2. `topics/git/commit-messages.md` に新節追加
3. `entrypoints/claude-CLAUDE.md` / `entrypoints/codex-AGENTS.md` に該当条項追加
4. `AGENTS.md` に新節追加
5. `./scripts/check-all.sh` で ERROR/WARN 確認
6. 単一コミット（または論理単位で分割）

## 参照所見

- compatibility-001, compatibility-005, compatibility-009

詳細: `.superpowers/reviews/2026-05-19-192041-compatibility.md`
