# ルール適用範囲カテゴリ（エージェント実行規約）

> 本ファイルの全節は `[invariant]` 扱い（本制度自体の正本）。

## 目的
- グローバル配布物（`core.md` / `topics/**/*.md` / `entrypoints/*`）の規約の **適用範囲** を明示し、「常に適用する規約」と「プロジェクト側の事実確認後に適用する規約」の取り違えを防ぐ。

## カテゴリ定義

| タグ | 意味 | エージェントの扱い |
|------|------|-------------------|
| `[invariant]` | グローバル設定内で常時適用する | 上位のユーザー明示指示・プロジェクト規約がなければ常に適用する。 |
| `[default]` | デフォルト値。プロジェクト規約 / ユーザー指示で上書き可能 | プロジェクト側に反する規約があればそちらを優先。 |
| `[verify-first]` | 適用前にプロジェクト側の事実確認が必要 | 適用前に `.gitignore` / `git remote -v` / プロジェクト `AGENTS.md` 等を確認。確認結果により適用要否を判断。 |

## 表記方式
- 条項行の末尾に ` [invariant]` / ` [default]` / ` [verify-first]` を角括弧で付与する。
- 節（見出し）単位で一括適用したい場合、見出し直後に「本節は `[default]` 扱い」等を 1 行で宣言してよい。
- タグ未指定の条項は **`[invariant]` 扱い**（安全側デフォルト）。

## Index（トピック別詳細）
- `topics/lang/communication.md` … 言語・性格・表記方針
- `topics/lang/datetime.md` … 日時表記のタイムゾーン明示・既定 TZ
- `topics/git/workflow.md` … Git 運用の入口・責務インデックス（詳細は workflow.md 冒頭の参照図）
- `topics/git/branching.md` … ブランチ作成 / 分岐前同期 / push 前確認 / 作業完了後整理
- `topics/git/commit-messages.md` … Conventional Commits 日本語運用 / 必須メタ情報
- `topics/git/write-operations.md` … Git 書き込み操作のフロー
- `topics/git/prefix-rules.md` … `git` / `gh` / `aws` 等の read-only 正規形
- `topics/dev/sdd.md` / `topics/dev/tdd.md` / `topics/dev/context-integrity.md` … SDD / TDD / context 再同期
- `topics/dev/review.md` / `topics/dev/review-summary.md` / `topics/dev/review-report.md` … レビュー観点 / 人向け提示 / 構造化記録
- `topics/dev/doc-lifecycle.md` … 永続化レイヤー（永続化ドキュメント / 意思決定記録 / 一時記録）の分類と移送
- `topics/dev/scope-contamination-heuristics.md` … D-7 判定軸の自然言語チェック
- `topics/ops/pr-issue.md` … PR / Issue 作成・レビュー運用
- `topics/ops/deploy.md` … デプロイ運用
- `topics/ops/security-deps.md` … 依存追加の検疫・承認フロー
- `topics/ops/superpowers.md` … Superpowers (spec / plan) 運用（採用時のみ適用）
- `topics/agent/safety.md` … 安全行動（read-only / 認証フロー / 入力ノイズ / 想定外中断 / 秘匿情報）
- `topics/agent/tool-exec-report.md` … ツール実行の影響報告・選択質問
- `topics/agent/doc-lookup.md` … ドキュメント参照ツール（context7 / `ctx7` CLI 等）の選択と手順
- `topics/agent/monitoring-signal-precheck.md` … ポーリング/監視 arming 前のシグナル有効性チェック
- `topics/agent/rule-scope.md`（本ファイル） … ルール適用範囲タグの定義・指示階級
- `topics/agent/local-project-instructions.md` … ローカルプロジェクト指示の取り扱い
- `topics/env/macos-colima.md` … macOS / colima 環境固有の挙動

## Always-on rules のスタイルガイド
- `core.md` の Always-on rules は常駐ロード対象のため、各条項は **1 行で完結** させる。
- 詳細は対応する topic への参照のみ置き、例示・列挙・補足説明を条項内に書かない。
- どうしても例示が必要な場合は該当 topic へ移送し、常駐側はトリガー語 + 参照リンクのみとする。
- 同じ topic を 3 回以上参照する条項群が出現したら、まとめて 1 条項に統合できないかを検討する。

## 短縮形（予備）
- 容量制約が厳しい場合のみ、以下の短縮形を使用してよい:
  - `[inv]` = `[invariant]`
  - `[def]` = `[default]`
  - `[vf]` = `[verify-first]`
- 短縮形と正式形は同一ファイル内で混在させない。

## ルール適用の解決順位（指示階級）
1. ユーザーの明示指示
2. プロジェクト規約（`AGENTS.md` / `CLAUDE.md` / `.gitignore` 等の現行状態）
3. グローバル `[invariant]`
4. グローバル `[default]`（プロジェクト側で上書きされていなければ適用）

グローバル規約が `[verify-first]` である場合、または現在のプロジェクト固有事実（リポジトリ公開性 / `.gitignore` 内容 / ブランチ運用 等）に依存する内容の場合は、適用前に該当ファイルや `git` コマンドで現行状態を確認する。

## 判定ヒューリスティクス

### `[invariant]` に分類する典型
- 安全規約 / 不変の禁止事項（依存追加原則禁止、制御シーケンス正規化、`--no-verify` 禁止 等）
- 全環境共通の基本動作（調査タスクで read-only 等）
- グローバル PR / Issue 作成時の報告フォーマット

### `[default]` に分類する典型
- 上書き可能な言語・表記・推奨ツール
- 推奨テンプレ（PR テンプレ、コミットメッセージ形式）
- プロジェクト側で上書き可能と明記された慣例（`main` 直接マージ禁止の PR 推奨ポリシー 等）

### `[verify-first]` に分類する典型
- 特定リポジトリの状態に依存する記述（`.gitignore` 前提、公開性前提）
- 特定のブランチ構成（`main` / `master` 等）に依存する記述
- 特定の環境（OS / コンテナ / オーケストレータ）に依存する記述
- 任意のローカル指示ファイル（例: `CLAUDE.local.md`）の存在と適用可否

判定に迷う場合は、プロジェクト状態の確認で決まるなら `[verify-first]`、慣例なら `[default]`、
どのプロジェクトでも必須の行動だけを `[invariant]` とする。
