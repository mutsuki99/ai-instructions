# グローバル配布物のルール適用範囲 監査結果（2026-04-22）

> 注記 (2026-04-23): 本文中の見出し「競合時の優先順位」は監査当時の表記。現在 core.md では「品質優先度（実装時の品質軸）」に改名済み。また「ルール適用の解決順位」は core.md / topics/agent/rule-scope.md 共に「（指示階級）」を付与する表記に改名済み。本監査ログは履歴整合性のため旧名のまま保持する。

## 目的
`topics/agent/rule-scope.md` のカテゴリ制度に基づき、`core.md` / `topics/**/*.md` / `entrypoints/*.md` の全条項を `[invariant] / [default] / [verify-first]` に分類する。本メモを根拠に Task 5〜Task 9 でタグ付与を行う。

## 分類方針（再掲）
- `[invariant]`: 安全規約 / 全環境共通の基本動作 / 不変の禁止事項
- `[default]`: デフォルト値・推奨・上書き可能な慣例
- `[verify-first]`: 特定リポジトリ / 環境 / ブランチ構成に依存する記述
- 迷ったら `[invariant]`（安全側）

---

## core.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| Personal defaults（節全体） | `[default]` | ユーザー / プロジェクトで上書き可（日本語応答・macOS 前提 等） |
| 推奨 MCP（節全体） | `[default]` | ツール可用性に依存 |
| 競合時の優先順位 1〜4 | `[invariant]` | 価値判断の不変順位 |
| Always-on: 依存追加は原則禁止 | `[invariant]` | セキュリティ安全規約 |
| Always-on: 編集前に `git branch --show-current` | `[invariant]` | 実行手順は不変 |
| Always-on: Git 書き込み操作 | `[invariant]` | 安全規約 |
| Always-on: git commit 実行前 | `[invariant]` | 手順規約 |
| Always-on: git / gh / aws read-only | `[invariant]` | コマンド形式規約 |
| Always-on: 実装変更は SDD→TDD | `[invariant]` | 開発手順 |
| Always-on: コード変更時 review T-1 | `[invariant]` | レビュー手順 |
| Always-on: 作業完了報告前 T-3 | `[invariant]` | 完了判定手順 |
| Always-on: ロングセッション context-integrity | `[invariant]` | 品質手順 |
| Always-on: PR/Issue 作成 | `[invariant]` | 手順規約 |
| Always-on: 作業完了時 git branch --merged | `[invariant]` | ブランチ整理手順 |
| Always-on: macOS × Docker (colima) | `[verify-first]` | OS/コンテナ環境に依存 |
| Always-on: ツール実行の許可を求めるとき | `[invariant]` | 報告形式規約 |
| Always-on: 制御シーケンス疑い時の正規化 | `[invariant]` | 入力処理の安全規約 |
| Always-on: 調査・探索タスクで read-only | `[invariant]` | 安全規約 |
| Always-on: 想定外の状況で中断 | `[invariant]` | 安全規約 |

**タグ付与戦略**:
- Personal defaults / 推奨 MCP は **節見出し直後の 1 行宣言** 方式（節内条項すべてに個別タグを付けず一括）。
- 競合時の優先順位も同上で `[invariant]` を節宣言。
- Always-on rules は各条項の **行末角括弧** でタグ付け。

---

## entrypoints/claude-CLAUDE.md

※ Superpowers 節は Task 2 で既にタグ付与済み。

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| `@~/.ai-instructions/core.md` | `[invariant]` | ブート指示 |
| ユーザーに判断を求める際のルール（AskUserQuestion） | `[invariant]` | ツール使用規約 |

---

## entrypoints/codex-AGENTS.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| core.md 読み込み指示 | `[invariant]` | ブート規約 |
| 応答は日本語を優先 | `[default]` | 上書き可能 |
| 編集前に `git branch --show-current` | `[invariant]` | 安全規約 |
| 依存追加は原則禁止 | `[invariant]` | 安全規約 |
| AWS CLI 書式 | `[invariant]` | コマンド規約 |

---

## entrypoints/codex-app-commit-instructions.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| 基本方針（節全体） | `[invariant]` | Git 安全手順 |
| メッセージ規約 | `[default]` | Conventional Commits 推奨 |
| バッククォート事故防止 | `[invariant]` | シェル安全 |
| ひな形 | `[default]` | テンプレ |

**付与方式**: 節見出し直後の 1 行宣言でまとめる。

---

## entrypoints/codex-app-pr-instructions.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| 基本方針（節全体） | `[invariant]` | Git 安全手順 / PR サイズ原則 |
| 本文の必須構成 | `[default]` | テンプレ順序 |
| `gh pr create` 実行時の安全ルール | `[invariant]` | 安全規約 |
| ひな形 | `[default]` | テンプレ |

---

## topics/agent/safety.md

節ごとに `[invariant]` を宣言（全節が安全規約）。

---

## topics/agent/tool-exec-report.md

節ごとに `[invariant]` を宣言（報告形式規約）。

---

## topics/agent/rule-scope.md

※ Task 1 で新設済み。全節 `[invariant]`（本制度自体が invariant）。冒頭で宣言しておけば追加のタグ付与は不要。

---

## topics/lang/communication.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| 日本語優先・英語補助 | `[default]` | ユーザー環境で上書き可 |
| 性格（プロフェッショナル等） | `[default]` | プロジェクトで調整可 |
| 中国語混入防止 | `[invariant]` | 品質チェック観点 |

---

## topics/env/macos-colima.md

ファイル冒頭で `[verify-first]` を宣言（OS / コンテナに依存する全節）。

---

## topics/git/workflow.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| 最低限の必須ルール（`main/master` 上で直接作業しない 等） | `[invariant]` | 安全規約 |
| main/master へのマージは PR 経由を推奨 | `[default]` | プロジェクトで上書き可（AGENTS.md で明示） |
| 作業ブランチの起点ルール（main / master / リリース） | `[verify-first]` | 実在するブランチ名の確認が必要 |
| 詳細トピック（参照） | `[invariant]` | 参照構造 |
| 運用メモ（ユーザー明示指示で例外継続） | `[invariant]` | 例外運用規約 |

---

## topics/git/branching.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| Git リモート取り扱い（upstream / origin 判定） | `[verify-first]` | 実在 remote の確認が必要 |
| 作業ブランチ作成時の起点ルール | `[verify-first]` | 起点ブランチ名の確認が必要 |
| 分岐前のリモート最新化手順 | `[invariant]` | 手順規約 |
| `git push` 前の上流更新チェック | `[invariant]` | 安全規約 |
| 作業完了後のブランチ整理 | `[invariant]` | 安全規約（`-D` の明示指示ルール含む） |

---

## topics/git/commit-messages.md

節ごとに `[invariant]`（バッククォート事故防止）または `[default]`（Conventional Commits 日本語運用）を宣言。

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| CLI 入力時のバッククォート事故防止 | `[invariant]` | シェル安全 |
| Conventional Commits 日本語運用 | `[default]` | プロジェクトで上書き可 |
| 必須メタ情報（Breaking / Tests） | `[default]` | プロジェクトで簡略化可 |

---

## topics/git/prefix-rules.md

節ごとに `[invariant]` を宣言（コマンド形式規約）。

---

## topics/git/write-operations.md

節ごとに `[invariant]` を宣言（Git 安全規約）。

---

## topics/ops/pr-issue.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| サイズ基準 | `[default]` | 数値はプロジェクトで上書き可 |
| PR の基本方針 | `[invariant]` | 原則規約 |
| PR テンプレ | `[default]` | テンプレ |
| AI 作成の明記 | `[invariant]` | 誠実性規約 |
| 完了報告 | `[invariant]` | 報告規約 |

---

## topics/ops/deploy.md

全節 `[invariant]` を冒頭で宣言（安全規約）。

---

## topics/ops/security-deps.md

全節 `[invariant]` を冒頭で宣言（セキュリティ規約）。

---

## topics/dev/sdd.md

全節 `[invariant]` を冒頭で宣言（開発手順）。

---

## topics/dev/tdd.md

全節 `[invariant]` を冒頭で宣言（開発手順）。

---

## topics/dev/context-integrity.md

全節 `[invariant]` を冒頭で宣言（品質手順）。

---

## topics/dev/review.md

| 節 / 条項 | 分類 | 理由 |
|-----------|------|------|
| 目的とスコープ | `[invariant]` | 規約定義 |
| 基本原則 | `[invariant]` | レビュー原則 |
| 共通観点 C-1〜5 | `[invariant]` | 観点定義 |
| ドキュメント固有観点 D-1〜6 | `[invariant]` | 観点定義 |
| トリガー T-1〜4 | `[default]` | プロジェクトで上書き可と明記 |
| 報告形式 | `[invariant]` | 形式規約 |
| 既存ルールとの関係 | `[invariant]` | 参照関係 |

---

## topics/dev/review-report.md

全節 `[invariant]`（報告形式の正本スキーマ）。

---

## 残課題 / 未解決
- なし（すべての条項を分類済み）。

## 備考
- タグ付与方式の混在: 「節見出し直後の 1 行宣言」と「行末角括弧」を併用する（`topics/agent/rule-scope.md` で両方式を許容済み）。
- 付与時にサイズ上限超過が起きた場合の対処は Task 5〜9 の手順内に記載。
