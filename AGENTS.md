# AGENTS.md (project rules for ai-instructions)

> **適用範囲限定（重要）**
> 本ファイルは `ai-instructions` リポジトリ **自身** を編集するときのプロジェクト専用ルールである。
> 他プロジェクトから `~/.ai-instructions/` 配下を経由してエージェントが本ファイルを視認した場合でも、
> その記載内容は **読み取り元プロジェクトには適用されない**。読み取り元プロジェクトのルートにある
> `AGENTS.md` / `CLAUDE.md` / `.gitignore` 等を「現在のプロジェクト規約」として扱うこと。

このファイルは、このリポジトリ（`ai-instructions`）を編集するときの
プロジェクト専用ルールです。

## 前提
- 本リポジトリの公開性・コミット履歴の到達範囲などのリポジトリ事実は `local/repo-maintenance.md` を SSOT として参照する。
- 公開リポ前提に基づく運用注意も `local/repo-maintenance.md` を参照する。

## 読み取り順序（起点）
- まず `AGENTS.md` を起点として確認する。
- 次に `README.md` で現在の構成・導線を把握する。
- 詳細運用は `local/repo-maintenance.md` / `local/global-rule-monitoring.md` / `local/ai-human-boundary.md` / `local/scope-contamination-review.md` / `local/doc-classification-hook.md` / `local/worktree-edit-guard.md` を参照する。
- マージポリシーの例外は `local/repo-maintenance.md` を参照する。
- ルール本文を編集する場合は正本（`core.md`, `topics/**/*.md`, `entrypoints/*`）を直接確認する。
- `skills/` 配下にプロジェクト横断スキルがある。セットアップは `local/skills-setup.md` を参照。
- Superpowers（spec / plan）運用は `local/superpowers-policy.md` を参照する。

## 目的
- グローバル指示セットを短い常駐ルールと詳細トピックに分離して保守する。
- 新規プロジェクト向けの規約テンプレートを、グローバル指示セットとは別の成果物として保守する。
- ルール重複と参照漏れを防ぎ、各エージェント向け入口ファイルを同期する。
- ローカル運用ルールは `local/*.md` へ分離し、入口ファイルを短く保つ。

## モノリポジトリのスコープ

| スコープ | パス | 正本・用途 |
|---|---|---|
| グローバル AI 規約 | `core.md` / `topics/` / `entrypoints/` | 各 AI ツールへ配布する規約 |
| プロジェクトテンプレート | `project-template/` | コンポーネント保守文書と、`project-template/template/` のコピー成果物 |
| 本リポジトリ固有運用 | `AGENTS.md` / `README.md` / `local/` / `docs/` / `scripts/` / `policy/` | このモノリポジトリだけに適用する運用・検証 |

- `project-template/template/` 内の規約はコピー先プロジェクト向けであり、グローバル AI 規約の正本ではない。
- `project-template/template/AGENTS.md` は成果物であると同時に、探索仕様上は同ディレクトリ以下の入れ子指示として作用する。編集時はルート規約と `project-template/AGENTS.md` を併用し、成果物境界を維持する。
- グローバル配布物から `project-template/` 固有文書を参照・import しない。重複規約は `project-template/docs/rule-overlap-map.md` で対応関係を管理する。

## 正本の考え方
- ルールの正本は `core.md` と `topics/**/*.md`。同じ規定を複数ファイルに重複記載しない。
- `entrypoints/*` は各ツール形式への薄いアダプタとして保つ。
- `README.md` は導入・構成・最短導線の説明に限定する。

## スコープ分離（重要）
- `core.md` / `topics/**/*.md` / `entrypoints/*` は **配布用グローバル設定** として扱い、
  このリポジトリ専用の運用規約を直接書かない。
- このリポジトリ専用の運用規約は `AGENTS.md` / `README.md` / `local/*.md` に記載する。
- グローバル設定側から、本リポジトリ固有文書または project-template 固有文書を参照・import しない。

## 新規条項追加時の分類指針
- グローバル配布物に条項を追加する際は、`topics/agent/rule-scope.md` で定義される `[invariant] / [default] / [verify-first]` のいずれかに必ず分類する。
- プロジェクト固有事実（`.gitignore` 内容・公開リポジトリか否か・組織名・パス）は本リポジトリでも `local/*.md` に置く。グローバル配布物には「プロジェクト状態の確認手順」のみを置き、状態の断定は置かない。

## 新規 entrypoint 追加時の core.md 参照パターン

新規ツール用の entrypoint を `entrypoints/` 配下に追加する場合、core.md の読み込み方式は各ツールの memory / import 仕様に従う。代表的な対応:

| ツール | 参照方式 |
|---|---|
| Claude Code | `@~/.ai-instructions/core.md` 構文（memory import） |
| Codex CLI / Codex App | 自然言語指示で「最初のアクション前に `~/.ai-instructions/core.md` を読み込むこと」と明記 |
| その他（Gemini 等） | ツールの memory / import 仕様に従う |

entrypoint は「core.md 読込前でも遵守すべき安全ルール」のみを含め、core.md と差分が出た場合は core.md 側を優先することを明示する。

## 変更時の必須ルール
- 変更手順・同期ルールの詳細は `local/repo-maintenance.md` を参照する。
- グローバルルール増減の監視は `local/global-rule-monitoring.md` を参照する。
- `scripts/check-all.sh` を「変更の区切りごと」と「コミット直前」に実行する。
