# Codex作業ブランチのクローズと保全準備

ユーザーが指定したCodex由来のクローズ可12ブランチを削除した。beta・main・本チャットの作業branchは維持。
保全対象2ブランチは削除せず、Git bundle作成・隔離復元・整合性検査まで完了し、クローズ承認待ち。
Claude由来のクローズ候補、`old_main`、残るworktree、チャット、remote refには変更していない。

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

## 保全・クローズ承認待ち

| ブランチ | 保持するHEAD | 未取り込み内容 | 準備状況 |
|---|---|---|---|
| `codex/template-detox-research` | `43baf597c6bf50e02420cf8bac730ba89e5a016d` | 調査・承認計画7コミット、4文書 | bundle・復元確認済み。branchは保持し、削除承認待ち |
| `claude/footprint-threshold-derivation` | `6905ce25a4c9eeb737ad00164f926716e773fd30` | 閾値導出案2コミット | bundle・復元確認済み。採否未確定のままbranchを保持し、削除承認待ち |

バックアップは本チャットworktreeのignore対象 `tmp/branch-close-preparation-20261029/` に保存。各branchの全到達履歴を含む自己完結bundleを作成し、`git bundle verify`、別bare repositoryへのfetch、HEAD一致、`git fsck --full --strict` が成功した。`manifest.json` にHEAD・SHA256・復元結果、`closed-branches.json` に今回の削除対象・旧HEAD・保護refを記録。bundleと復元試験用repositoryは公開commitに含めない。

実装担当からの引き継ぎ5ファイルは `tmp/template-sync-maintenance-handoff-20261029/` に存在し、ignore対象として維持。今回SHA256を記録し、変更していない。今後、本チャットworktree自体を閉じる前に、これらの保全先を引き継ぐ必要がある。

## 現在残るもの

ローカルブランチは19→7本。維持は `main`、`codex/global-rules-beta`、本チャットの `codex/template-beta-final-assessment`。承認待ちは上記2本。今回対象外で残すのは `claude/brew-quarantine-0eaa0b` と `old_main`。

worktreeは実行開始時点で4件だった。前の一覧にあった `d7d1` と `template-sync-maintenance` は既にGit登録・実ディレクトリとも存在せず、今回削除したものではない。残るのはprimary、本チャット7068、Claudeのdetached旧main、`old_main`。今回worktreeやチャットの削除・アーカイブは行っていない。

配布本文・policy・baseline・mainは変更しない。betaの内容は同じで、整理記録のみを追加する。保全対象の採用・mergeやブランチ削除は、ユーザーの次の明示承認まで実行しない。
