# AGENTS.md (project rules for ai-instructions)

> 本ファイルは `ai-instructions` 自身を編集するときだけ適用する。他プロジェクトから
> `~/.ai-instructions/` 経由で見えても適用せず、そのプロジェクトの規約を優先する。

## 起点

1. `README.md` で構成と導線を確認する。
2. リポジトリ運用は `local/repo-maintenance.md`、監視は `local/global-rule-monitoring.md` を読む。
3. 作業内容に応じて `local/ai-human-boundary.md` / `local/scope-contamination-review.md` /
   `local/doc-classification-hook.md` / `local/worktree-edit-guard.md` を読む。
4. Superpowers 運用は `local/superpowers-policy.md`、skills は `local/skills-setup.md` を参照する。
5. ルール本文を変える場合は正本（`core.md` / `topics/**/*.md` / `entrypoints/*`）を直接確認する。

## スコープと正本

| スコープ | パス | 用途 |
|---|---|---|
| グローバル AI 規約 | `core.md` / `topics/` / `entrypoints/` | 各 AI ツールへの配布用グローバル設定 |
| プロジェクトテンプレート | `skills/generating-project-docs/project-template/` | 保守文書とコピー成果物 |
| リポジトリ固有運用 | `AGENTS.md` / `README.md` / `local/` / `docs/` / `scripts/` / `policy/` | このリポジトリだけに適用 |

- グローバル規約の正本は `core.md` と `topics/**/*.md`。entrypoint は薄いアダプタに保つ。
- リポジトリ固有事実は `local/*.md` に置き、グローバル配布物から参照・import しない。
- `skills/generating-project-docs/project-template/template/` はコピー先向け成果物であり、グローバル規約ではない。
- `skills/generating-project-docs/project-template/template/AGENTS.md` 以下を編集するときは `skills/generating-project-docs/project-template/AGENTS.md` も適用する。
- テンプレートとの重複は `skills/generating-project-docs/project-template/docs/rule-overlap-map.md` で追跡し、登録規約の変更時は
  `local/repo-maintenance.md` §「グローバル規約と template 規約の cross-scope 確認」に従う。

## 新規条項追加時の分類指針

- グローバル条項は `topics/agent/rule-scope.md` に従い `[invariant] / [default] / [verify-first]` に分類する。
- プロジェクト固有の状態を断定せず、必要なら確認手順だけをグローバル側へ置く。
- 新規 entrypoint の core 読み込み方式はツール仕様に合わせる。詳細は `local/repo-maintenance.md` を参照する。
- entrypoint には core 読込前に必要な安全ルールだけを置き、core と差分があれば core を優先する。

## 変更時の必須ルール

- 同期・公開リポジトリ・マージ例外は `local/repo-maintenance.md` に従う。
- 変更の区切りごととコミット直前に `scripts/check-all.sh` を実行する。
