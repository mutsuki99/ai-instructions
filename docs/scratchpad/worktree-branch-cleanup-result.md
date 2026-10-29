# Codex作業ブランチのクローズと保全準備

ユーザーが指定したCodex由来のクローズ可12ブランチを削除した。beta・main・本チャットの作業branchは維持。
その後の価値再評価とユーザー承認により、閾値導出branchと専用bundleを削除した。新規ADRは作成しない。
テンプレート調査branchも保全必須から削除候補へ見直したが、他の削除は未承認のためbranchとbundleを保持している。
閾値導出以外のClaude由来branch、`old_main`、残るworktree、チャット、remote refには変更していない。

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

## 閾値導出案の削除とバックアップ整理

`claude/footprint-threshold-derivation`（旧HEAD `6905ce25a4c9eeb737ad00164f926716e773fd30`）と専用bundleをユーザー承認により削除した。旧規模に基づく上限・baselineは現在に適合せず、review例外削除も現betaで実現済み。指標と更新方針の考え方だけのために旧ADRを採択・複製しない。

ignore対象 `tmp/branch-close-preparation-20261029/` には調査branch用の自己完結bundleと小さな記録だけを残す。準備時に両bundleのverify、隔離fetch、HEAD一致、fsck成功を確認済み。不要になった復元試験用bare repositoryは削除し、`manifest.json` とREADMEを現在状態へ更新した。元の配布本文・baseline・他のrefは不変。

## 残る6ブランチの価値再評価

未マージという事実だけでは保全必須にしない。現在の運用、採択理由の追跡、未完作業の再開に必要か、既存の正本と重複していないかで判断した。

| ブランチ | 価値・判定 | 状態・次の扱い |
|---|---|---|
| `main` | 高い。正式リリース基準 | 維持 |
| `codex/global-rules-beta` | 高い。現在の採用本文・監視基準の実適用先 | 維持 |
| `codex/template-beta-final-assessment` | ブランチ固有情報より、本チャットの作業場所として必要 | 使用中は維持。記録のbeta同期後に独自成果はないため、チャット終了時の整理候補 |
| `codex/template-detox-research` | 継続保全の必要性は低い。採択理由は既存ADR、実装と検証は結果文書に保存済み。独自4文書は完了した調査・計画 | branchと専用bundleの削除候補。今回は評価のみで、削除承認待ち |
| `claude/brew-quarantine-0eaa0b` | 固有情報なし。mainと同一HEAD・同一内容 | 削除候補。今回の削除許可には含めず保持 |
| `old_main` | 固有情報なし。mainと同一HEAD・同一内容 | 対応worktreeと合わせて削除候補。今回の削除許可には含めず保持 |

調査branchの判断根拠は、`docs/adr/2026-10-28-template-sync-maintenance.md` の採択理由と `docs/scratchpad/template-sync-maintenance-results.md` の実装・検証記録。調査時のすべての代替案・途中判断を再現する必要はなく、旧調査過程のための新規ADRは不要と判断する。引き継ぎの `approved-plan.md` はGit上の承認計画とバイト一致も確認した。

保持中の調査branchは `43baf597c6bf50e02420cf8bac730ba89e5a016d`、bundleは作成時のSHA256と一致。調査branchを破棄してよいというユーザー承認はまだない。未取り込み7コミットをbetaへ自動mergeせず、branchとbundleをそのまま残す。

実装担当からの引き継ぎ5ファイルは `tmp/template-sync-maintenance-handoff-20261029/` に存在し、ignore対象として維持。今回SHA256を記録し、変更していない。今後、本チャットworktree自体を閉じる前に、これらの保全先を引き継ぐ必要がある。

## 現在残るもの

ローカルブランチは当初19本からCodex作業branch12本、今回の閾値導出1本を整理し、6本。上表の維持3本・削除候補3本という判断で、今回の実削除は閾値導出だけ。

worktreeは実行開始時点で4件だった。前の一覧にあった `d7d1` と `template-sync-maintenance` は既にGit登録・実ディレクトリとも存在せず、今回削除したものではない。残るのはprimary、本チャット7068、Claudeのdetached旧main、`old_main`。今回worktreeやチャットの削除・アーカイブは行っていない。

配布本文・policy・baseline・mainは変更しない。betaの内容は同じで、整理記録のみを追加する。他の削除候補の採用・mergeやブランチ削除は、ユーザーの次の明示承認まで実行しない。
