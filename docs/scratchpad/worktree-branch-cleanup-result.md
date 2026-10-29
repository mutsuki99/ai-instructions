# Codex作業ブランチのクローズと保全準備

ユーザーが指定したCodex由来のクローズ可12ブランチを削除した。beta・main・本チャットの作業branchは維持。
その後、ユーザー承認で閾値導出案と削除推奨3ブランチも削除した。現在残るのはmain・beta・本チャットの3本。
`old_main` の対応worktreeと不要になったbundle・保全準備領域も整理済み。引き継ぎ資料は維持。

## クローズした12本

| ブランチ | 履歴の保全先 |
|---|---|
| `codex/global-rules-detox-phase-4` | beta |
| `codex/global-rules-detox-phase-5` | beta |
| `codex/global-rules-detox-phase-6` | beta |
| `codex/global-rules-detox-phase-6-live` | beta |
| `codex/global-rules-detox` | beta。先にupstream参照元のphase-4を削除 |
| `codex/beta-release-preparation` | beta |
| `codex/colima-guidance-reorganization` | beta |
| `codex/restore-commit-message-rules` | beta |
| `codex/template-semantic-plan` | beta |
| `codex/template-semantic-reconciliation` | beta |
| `codex/template-sync-maintenance` | beta |
| `codex/template-detox-research-plan` | 保持する `codex/template-detox-research` に全履歴を包含 |

削除直前に各HEAD、祖先関係、worktree未使用を確認。最後の調査準備branchだけはbeta未取り込みのため、保持する調査branchへの包含とbundle保全を確認して削除した。他11本は通常のmerged確認付き削除を使用。削除前HEADと保全先は下記のローカル記録にも保存した。

## 価値再評価後に削除した4本

| ブランチ | 削除理由と処理 |
|---|---|
| `claude/footprint-threshold-derivation` | 旧規模に基づく上限・baselineは現在に適合せず、保全必須ではないと再評価。ユーザー承認でbranchと専用bundleを削除。新規ADRは作らない |
| `codex/template-detox-research` | 採択理由と実装結果は既存ADR・結果文書に保存済み。固有4文書は完了した調査・計画であり、ユーザー承認によりbranchと専用bundleを削除 |
| `claude/brew-quarantine-0eaa0b` | mainと同一commit・同一内容で固有情報なし。ユーザー承認により削除 |
| `old_main` | mainと同一commit・同一内容。trackedの変更・untracked・ignore対象がないことを確認後、対応worktreeを通常の `git worktree remove` で外してbranchを削除 |

調査branchの採択理由は `docs/adr/2026-10-28-template-sync-maintenance.md`、実装・検証は `docs/scratchpad/template-sync-maintenance-results.md` にある。調査過程のための新規ADRは追加しない。引き継ぎの `approved-plan.md` は削除前にGit上の承認計画とバイト一致を確認した。

保全準備時には両bundleを隔離復元してHEAD一致・fsck成功を確認していたが、ユーザーが保全不要と判断したため、最終的に `tmp/branch-close-preparation-20261029/` 全体を削除した。Gitのgcやremote操作は行わない。

## 現在維持する3ブランチ

| ブランチ | 維持理由 |
|---|---|
| `main` | 正式リリース基準。`577f63d` を維持 |
| `codex/global-rules-beta` | 現在の採用本文・監視基準の実適用先 |
| `codex/template-beta-final-assessment` | 本チャットの作業場所。記録はbetaへ同期し、独自成果を残さない |

実装担当からの引き継ぎ5ファイルは `tmp/template-sync-maintenance-handoff-20261029/` に存在し、ignore対象として維持。今回SHA256を記録し、変更していない。今後、本チャットworktree自体を閉じる前に、これらの保全先を引き継ぐ必要がある。

## 現在残るもの

ローカルブランチは当初19本から16本を整理し、3本。削除承認待ちは残っていない。

残るworktreeはprimary、本チャット7068、Claudeのdetached旧mainの3件。Claudeのdetached worktreeは今回の3ブランチ削除対象とは別のため維持した。過去の `d7d1` と `template-sync-maintenance` は今回の開始前に既に存在しなかった。

main・配布本文・policy・baselineは変更せず、整理記録のみbetaへ同期する。引き継ぎ資料のSHA256と保護refの不変を削除後にも確認した。チャットやremoteの削除・アーカイブは行っていない。
