# Worktree・ローカルブランチの整理候補

現在状態は[クローズ実績と保全準備](worktree-branch-cleanup-result.md)を参照。Codex由来12ブランチと閾値導出案をクローズ済み。残る6本は価値基準で再評価し、調査branch等3本を削除候補として承認待ち。以下は実行前の一覧であり、現存数ではない。

primaryと本チャットのworktreeを維持する。完了済み・betaへ取り込み済みの作業ブランチはクローズ候補。
未取り込みの調査・計画7コミットと別件の閾値導出2コミットは保全する。
今回は一覧化のみ。worktree削除・チャットのアーカイブ・ブランチ削除は行っていない。

## Worktree：6件

パスはprimaryを `~/.ai-instructions`、Codex管理領域を `Codex worktrees/` と略記する。「clean」はtrackedと非ignoreのuntrackedがないことを指し、ignore対象が空であることとは別。

| Worktree | ブランチ・基準版 | 判定 | 理由・閉じる条件 |
|---|---|---|---|
| primary | `codex/global-rules-beta` | 維持 | 実適用先。venv・非公開ローカル指示・作業領域等のignore対象も存在する |
| `Codex worktrees/7068`（本チャット） | `codex/template-beta-final-assessment` | 維持 | 総合管理と今回のbaseline・整理記録に使用中。作業完了後に別途整理可能 |
| `Codex worktrees/template-sync-maintenance` | `codex/template-sync-maintenance` / `a3f6afb` | 条件付きクローズ可 | 実装完了・beta取り込み済み・clean。担当チャットはidle。ignore対象の `tmp/` があるため必要ログの確認・退避後に閉じる |
| `Codex worktrees/d7d1` | `codex/template-detox-research` / `43baf59` | 条件付きクローズ可 | 調査・計画用checkoutはcleanで、担当チャットは実装checkoutへ移動済み。ただし未取り込み4文書・7コミットを持つbranchは保持。ignore対象 `tmp/` の要否も確認する |
| `primary/.claude/worktrees/coding-agent-english-responses-2fd9ff` | detached / `577f63d` | クローズ候補 | mainと同一commit、clean、検出したignore対象なし。独自commitはない。Claude側の利用終了確認後に閉じる |
| `primary/tmp/worktree-old_main` | `old_main` / `577f63d` | クローズ候補 | mainと同一commit、clean、検出したignore対象なし。旧版比較に不要なら閉じられる。main refは別途維持 |

所有チャットがある管理worktreeは管理元の終了・アーカイブ手順を使う。Codex側の自動保存対象にignoreファイルが含まれるとは限らないため、`tmp/` がある2件は「cleanだから全削除可」と判断しない。

## ローカルブランチ：19本

基準betaは調査時の `75138d6`。今回のbaseline・記録のみのcommitが加わっても、以下の取り込み関係と保全判断は変わらない。mainは `577f63d`。remote refの削除は対象にしない。

| ブランチ | 判定 | 理由・依存 |
|---|---|---|
| `main` | 維持 | 正式リリース基準。beta未リリースのため保持 |
| `codex/global-rules-beta` | 維持 | 現在の実適用先・統合先 |
| `codex/template-beta-final-assessment` | 維持 | 本チャットの作業branch。baseline・記録をbetaへ取り込んだ後も、本チャット利用中は保持 |
| `codex/template-detox-research` | 保全・削除保留 | beta未取り込み7コミット、差分は調査・計画4文書。実装が参照する承認計画もここにある |
| `claude/footprint-threshold-derivation` | 保全・削除保留 | 未取り込み2コミット。閾値導出ADR・監視運用・policy・旧baselineを含む別件。採否・保管先は未確認 |
| `codex/template-detox-research-plan` | クローズ可 | 未取り込み3コミットは上記research branchの祖先として全て保持される。researchの保全が条件 |
| `codex/template-sync-maintenance` | クローズ可 | 実装をbetaへ取り込み済み。対応worktreeを先に整理する |
| `codex/template-semantic-plan` | クローズ可 | betaへ取り込み済み・独自未取り込みcommitなし |
| `codex/template-semantic-reconciliation` | クローズ可 | 意味比較完了、betaへ取り込み済み |
| `codex/colima-guidance-reorganization` | クローズ可 | Colima整理完了、betaへ取り込み済み |
| `codex/beta-release-preparation` | クローズ可 | 準備成果をbetaへ取り込み済み |
| `codex/global-rules-detox` | クローズ可 | フェーズ成果をbetaへ取り込み済み。ただしphase-4 branchのupstream参照先。両者の整理順に注意 |
| `codex/global-rules-detox-phase-4` | クローズ可 | 完了・betaへ取り込み済み。upstreamは上記detox branch |
| `codex/global-rules-detox-phase-5` | クローズ可 | 完了・betaへ取り込み済み |
| `codex/global-rules-detox-phase-6` | クローズ可 | 完了・betaへ取り込み済み |
| `codex/global-rules-detox-phase-6-live` | クローズ可 | 旧実適用branch。現betaが後継で成果を含む |
| `codex/restore-commit-message-rules` | クローズ可 | Git規約改修をbetaへ取り込み済み |
| `claude/brew-quarantine-0eaa0b` | クローズ候補 | mainと同一commitで独自履歴なし。元タスクの継続意図は未確認 |
| `old_main` | クローズ可 | mainと同一commit。対応worktreeを先に整理し、mainを保持する |

まとめると、維持3本・削除保留2本・クローズ候補14本。ただしworktree・利用元・upstreamの条件を満たしてから実行する。betaへ取り込み済みはmainへ正式リリース済みを意味しない。

## 保全が必要な差分

- テンプレート調査・計画：`codex/template-detox-research` に4文書（調査計画、担当入口、調査結果、同期保守計画）、337行。実装branchには計画履歴を取り込まない方針だったため、未取り込みは実装漏れではない。branchを保持すればworktree自体は閉じられる。
- 閾値導出：`65acfa2` / `6905ce2`。今回のbaseline更新は現在本文の再計測であり、この別案を採用したものではない。無断merge・削除はしない。

確認方法はGitのworktree一覧、各checkoutのstatus（ignoreを含む）、betaに対する祖先関係・独自commit・実差分、upstream、直近50件とpinnedのアプリチャット一覧。確認できた稼働チャットは本チャット（active）と「テンプレート軽量化の反映可否調査：オーケストレーター」（idle）。一覧外・Claude管理の利用終了までは断定しない。Gitのcleanやアプリのidleだけを終了許可とみなさない。
