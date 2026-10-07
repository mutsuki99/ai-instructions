# グローバル規約と template 規約の対応表

## 目的

`project-template/template/` の規約と、モノリポジトリで管理するグローバル AI 規約の重複・差分を追跡する。
この表は正本を統合するものではなく、後続の重複整理で判断材料にする保守文書である。
対応ファイルの機械可読な正本と最新の判断記録は
`../../policy/checks.json` の `cross_scope_checks` に置く。
各 relationship の `contract` が平常時の意味境界、`review` が変更単位の判断記録である。

## スコープ境界

- グローバル規約は AI ツールへ配布する共通の作業規約。
- template 規約はコピー先プロジェクトが選択・調整して使う初期成果物。
- template 規約からグローバル規約への実行時依存を作らず、コピー後も自己完結させる。
- 両者の意味変更や自動生成は、本表とは別の意思決定と検証を経て行う。

## 変更時の確認

下表に登録された片側の規約を変更するときは、同じ ID の反対側と本表を確認し、
`local/repo-maintenance.md` §「グローバル規約と template 規約の cross-scope 確認」に従って
`synchronized` / `no_change_needed` / `intentional_difference` の判断、理由、最新 digest を
`policy/checks.json` に記録する。

## 対応関係

正確な対象パスと `shared_invariants` / scope 固有詳細 / 転記禁止事項は
`policy/checks.json` の同じ ID を正本とし、ここでは重複させない。

| ID | 領域 | 契約 mode | 現状の関係 |
|---|---|---|---|
| `quality-priority` | 品質優先度 | `semantic_parity` | 順位は同等。スコープごとに保持 |
| `communication` | 技術用語の直訳回避 | `scoped_adaptation` | template は文書・コメント向け短縮版 |
| `git-workflow` | Git ブランチ・コミット・参照系コマンド | `scoped_adaptation` | 安全境界を共有し、template は導入用に簡略化 |
| `local-project-instructions` | 非公開ローカル指示の探索・worktree 可用性 | `scoped_adaptation` | 読込原則を共有し、global は探索詳細、template は最小許可リストを保持 |
| `pr-workflow` | PR 運用 | `scoped_adaptation` | 目的単位・説明責任・検証・ブランチ整理を共有 |
| `sdd-tdd` | SDD / TDD | `scoped_adaptation` | 追跡の核を共有し、global は Tier 明示・成果物・承認・仕様外実装抑止、template はプロファイル別に軽量化 |
| `doc-lifecycle` | 3 層ドキュメント分類 | `scoped_adaptation` | Liveドキュメントの内容境界と層の意味を共有し、template の下位分類まで追跡 |
| `review` | レビュー | `scoped_adaptation` | 人向け報告、配置と真偽の二段階判定、as-built の証拠と変更単位を共有 |
| `safety` | 想定外時の安全行動 | `semantic_parity` | 状態変更停止と read-only 調査の境界を共有 |
| `sensitive-information` | 秘匿情報 | `semantic_parity` | コミット可能な成果物への混入禁止と抽象化を共有 |
| `deploy` | デプロイ対象確認 | `semantic_parity` | 期待環境と公式 read-only 実値の照合を共有 |
| `security-deps` | 依存検疫・サプライチェーン | `scoped_adaptation` | 72時間基準を共有し、template は具体手順を保持 |

## 意図的に同期しない領域

- `core.md` / entrypoint の読み込み経路、token budget、footprint baseline、`policy/` / `scripts/` の保守機構
- Claude Code hook、構造化質問 UI、ローカル指示ファイルの自動 discovery 実装などのツール・実行環境固有手順
- Canonical Context、構造化 Review Report、サブエージェント委譲などのエージェント内部プロトコル
- template からグローバル規約への実行時リンク、共通 Markdown の自動生成、規約本文の機械コピー
