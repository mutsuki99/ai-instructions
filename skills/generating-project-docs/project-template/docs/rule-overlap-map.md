# グローバル規約と template 規約の対応表

## 目的

`skills/generating-project-docs/project-template/template/` の規約と、モノリポジトリで管理するグローバル AI 規約の重複・差分を追跡する。
この表は正本を統合するものではなく、後続の重複整理で判断材料にする保守文書である。
対応ファイルの機械可読な正本と最新の判断記録は
`../../../../policy/checks.json` の `cross_scope_checks` に置く。
各 relationship の `contract` が平常時の意味境界、`review` が変更単位の判断記録である。

## スコープ境界

- グローバル規約は AI ツールへ配布する共通の作業規約。
- template 規約はコピー先プロジェクトが選択・調整して使う初期成果物。
- template 規約からグローバル規約への実行時依存を作らず、コピー後も自己完結させる。
- 両者の意味変更や自動生成は、本表とは別の意思決定と検証を経て行う。

## 変更時の確認

変更差分と比較基準を既存の Git 履歴・作業記録から辿り、関係する登録済みの契約と反対側の対象ファイルを確認する。
追加・移動・削除などにより未登録の関連対象が見つかった場合は、relationship と coverage の追加・変更・削除が必要か判断する。
全関係や全 template の再点検、反対側の一律編集は求めない。
`local/repo-maintenance.md` §「グローバル規約と template 規約の cross-scope 確認」に従い、
`synchronized` / `no_change_needed` / `intentional_difference` の判断と理由を記録し、確認後に最新 digest を更新する。
digest は変更検知用であり、意味確認の代替ではない。新しい台帳・記録欄は設けない。

## 対応関係

正確な対象パスと `shared_invariants` / scope 固有詳細 / 転記禁止事項は
`policy/checks.json` の同じ ID を正本とし、ここでは重複させない。

| ID | 領域 | 契約 mode | 現状の関係 |
|---|---|---|---|
| `quality-priority` | 品質優先度 | `semantic_parity` | 順位は同等。スコープごとに保持 |
| `communication` | 言語・表記と読みやすさ | `scoped_adaptation` | 自然な技術用語と、判断に必要な比較・関係を表や図で示す原則を共有。列名と列の配置で比較や一覧からの確認がしやすい場合は表を優先する。global は日本語標準、委譲成果物の確認、人向けの構成と掲載先に応じた表示、承認依頼時の要約を扱う。template は文書・コードコメント向けの短縮版を任意導入の言語・表記規約に置き、Markdown の基本も示す |
| `git-workflow` | Git ブランチ・コミット・参照系コマンド・リリースタグ | `scoped_adaptation` | 対象・許可・副作用の確認とConventional Commits・日本語本文を共有。globalは実際の変更・検証状態に応じる説明と上書き可能な書式既定を定義し、templateの該当時footer・Tests方針欄との差を維持する。固定prefix/複合分割はtemplateの任意例とし、branch削除は共有/依存状態と許可を確認する。タグの新規採番では CalVer 推奨と区分が明確な場合の SemVer の採用判断を共有し、template では選んだ書式をコピー先の Git 規約に記載する。global は、別指定がなく PR を利用できる場合に、既定ブランチへの統合で PR 経由を優先する。 |
| `local-project-instructions` | 非公開ローカル指示の探索・worktree 可用性 | `scoped_adaptation` | 読込・秘匿の原則を共有。globalは探索/競合手順、templateはCLAUDE.local.mdを.gitignoreと.worktreeincludeで管理する初期値を保持 |
| `pr-workflow` | PR 運用 | `scoped_adaptation` | PRで目的・範囲・影響・根拠・検証と未確認を伝える。templateは欄の初期チェック例を示す。branch削除の保護条件を共有する。globalは、別指定がない場合の通常マージの優先と、条件を満たすGitHub PRのマージ元ブランチ削除をエージェントの既定とする。説明や判断根拠を主に AI が起草した投稿では、その旨を明記する。 |
| `sdd-tdd` | SDD / TDD | `scoped_adaptation` | 期待結果に沿う検証、再現可能な不具合の回帰確認、未検証の明示、記録/検証の比例性を共有する。globalは作業範囲・許可・停止境界と固有プロトコルを扱い、templateはprofile別の初期慣例と安定ID・Red-Green-Refactor等の手法例を提供する。global は、互換性が未確認の場合に依存する設計の確定や適用・公開を保留する。 |
| `error-logging` | エラー処理と診断ログ | `scoped_adaptation` | ドライバーの標準診断情報・HTTPエラーBodyの原則保持、失敗の伝播・回復、認証ヘッダー等の項目単位の秘匿と記録可能な識別子の保持を共有。globalは計画・実装時のエージェント動作を定め、templateは開発ガードレールとして自己完結させる。文書への混入禁止と内部ログの記録可否は区別する |
| `doc-lifecycle` | 文書記録と配置 | `scoped_adaptation` | 現在状態と判断/一時記録の役割分離、目的・許可・必要性に沿う記録選別を共有する。リリースノートには利用者の判断に必要な変更・提供範囲・制約を載せる。後で必要な作業記録は既存の記録を活用し、追加時は内容と閲覧範囲を選ぶ。globalはプロジェクトのtmp優先・プロジェクト不在時のツール別tmp・OS一時領域の使用禁止を定め、templateは3層分類・配置・参照禁則と掲載判断の例を示す |
| `review` | レビュー | `scoped_adaptation` | 実影響・完了条件に応じた確認と人向け報告を共有。globalはロール・専門家への委譲、コントローラーの集約・GREEN判定・再レビューを扱い、templateは独立レビュー等の観点例、重大度尺度・summary例を維持する。内部委譲手順は転記しない。段階作業の中間状態を完成として公開せず、完了時に再照合する原則を共有する。global は利用者向け公開の条件を定め、template は Live 文書の as-built 確認に適用する。 |
| `safety` | 想定外時の安全行動 | `semantic_parity` | 状態変更停止と read-only 調査の境界を共有 |
| `sensitive-information` | 秘匿情報 | `semantic_parity` | コミット可能な成果物への混入禁止と抽象化を共有 |
| `deploy` | デプロイ対象確認 | `semantic_parity` | 期待環境と公式 read-only 実値の照合を共有。global は、影響が大きい配備や切り戻しが難しい変更での復旧条件の事前確認を定め、template は Runbook の記入枠を提供する。 |
| `security-deps` | 依存検疫・サプライチェーン | `scoped_adaptation` | 公開時刻ベース検疫と緊急例外を共有。global既定は72時間、templateは期間と実務手順を設定する |

## 意図的に同期しない領域

- `core.md` / entrypoint の読み込み経路、token budget、footprint baseline、`policy/` / `scripts/` の保守機構
- Claude Code hook、構造化質問 UI、ローカル指示ファイルの自動 discovery 実装などのツール・実行環境固有手順
- Canonical Context、構造化 Review Report、サブエージェント委譲などのエージェント内部プロトコル
- template からグローバル規約への実行時リンク、共通 Markdown の自動生成、規約本文の機械コピー
