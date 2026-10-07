# ルール適用範囲カテゴリ

> 全節 `[invariant]`（制度の正本）。global配布物の適用範囲を区別する。

## カテゴリ定義・表記
| タグ | 意味 / 扱い |
|---|---|
| `[invariant]` | 上位の明示指示/プロジェクト規約がなければ常時適用 |
| `[default]` | ユーザー/プロジェクトで上書き可。反するプロジェクト規約を優先 |
| `[verify-first]` | 現行git/ignore/AGENTS等の事実を先に確認し適用要否を判断 |

条項末尾にタグを付けるか見出し直後に節全体のカテゴリを宣言する。未指定は `[invariant]`。

## Index（トピック別詳細）
- `topics/lang/communication.md` … 言語・性格・表記方針
- `topics/lang/datetime.md` … 日時表記のタイムゾーン明示・既定 TZ
- `topics/git/workflow.md` … Git 運用の入口・責務インデックス（詳細は workflow.md 冒頭の参照図）
- `topics/git/branching.md` … ブランチ作成 / 分岐前同期 / push 前確認 / 作業完了後整理
- `topics/git/commit-messages.md` … Conventional Commits 日本語運用 / 必須メタ情報
- `topics/git/write-operations.md` … Git 書き込み操作のフロー
- `topics/git/prefix-rules.md` … `git` / `gh` / `aws` 等の read-only 正規形
- `topics/dev/sdd.md` / `topics/dev/sdd-tier.md` / `topics/dev/sdd-artifacts.md` … SDD / 対応難易度 Tier / 成果物と承認
- `topics/dev/tdd.md` / `topics/dev/context-integrity.md` … TDD / context 再同期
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
coreの条項は一行で完結し、トリガー＋topic参照にする。詳細/列挙/補足/必要な例はtopicへ。同topicを3回以上参照する群は統合を検討する。

## 短縮形（予備）
容量制約が厳しい場合だけ `[inv]`=`[invariant]`、`[def]`=`[default]`、`[vf]`=`[verify-first]` を使用可。同一ファイルで正式/短縮形を混在しない。

## ルール適用の解決順位（指示階級）
1. ユーザーの明示指示
2. 現行プロジェクト規約（AGENTS/CLAUDE/ignore等）
3. グローバル `[invariant]`
4. グローバル `[default]`（上書きされていない場合）

`[verify-first]` や公開性/ignore/branch運用等の固有事実依存は、該当ファイル/gitで現行確認してから適用。

## 判定ヒューリスティクス
- invariant: 安全・不変の禁止（依存追加、制御文字正規化、--no-verify禁止等）、共通動作（調査read-only）、globalのPR/Issue報告形式。
- default: 言語・口調・推奨ツール、PR/commitテンプレ、上書き可能な慣例（PR経由推奨等）。
- verify-first: 公開性/ignore/branch、OS/コンテナ等の環境、任意のローカル指示ファイル（CLAUDE.local.md）の存在/適用可否。

迷えば現状確認で決まるものはverify-first、慣例はdefault、全プロジェクトで必須の行動だけinvariant。
