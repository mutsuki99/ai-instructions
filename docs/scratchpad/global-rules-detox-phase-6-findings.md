# フェーズ6 共有正本の適用・観察記録

## 結論

共有正本は承認版 `bc4b86619fe59af7f8a4ac0bd680d949178b4600` の検証branchで稼働中。配布実体一致・限定検査exit 0、mainは元の `577f63d` のまま。
新規Luna High CLIでユーザーの実task1件を完了し、core実読込・日本語応答・読み取り専用の進行を可視記録で確認した。旧版対照がなく、負担削減の因果関係や全保護の一般的成功は未確認。
ユーザーが「OK. 承認します。」と今回範囲の制約付き結果（記録commit `e397f44`）を受け入れ、フェーズ6の承認範囲は完了した。最終独立レビューは必須指摘なし。Issue Closeやmain mergeの許可は含まず、main mergeは別途明示許可が必要。

## 重要事項

1. primaryは検証branch `codex/global-rules-detox-phase-6-live`、HEAD `bc4b866` でclean、main refは `577f63d` のまま。適用前のmain/branch未作成という状態は退避済みpreflightの履歴であり、現在状態でも再実行条件でもない。切替時の差分82 pathsはglobal配布33、repo運用25、docs記録24。
2. `approved_revision`はユーザーが承認した`bc4b866`に固定し、以後の進捗記録commitとは区別する。`c2edefa`を祖先に持ち、global配布26 paths（`core.md topics entrypoints`）が基準版と一致することを照合する。基準commitそのものは旧main-merge案を含むため、適用版には使わない。今回修正後もmain→c2の82 paths（global 33/repo運用25/docs記録24）で変わらない。
3. primary内の専用branchへ切替えることで、同じprimary経路を読むCodex CLI/Claude Codeに候補を実適用する。既存link/importを維持する。Codex App手動設定2欄は未更新、その他App反映も未確認で、無影響とは断定しない。
4. 旧user-level案と旧main-merge案はいずれも未承認として置換し、旧手順はactive案から除く。Git履歴には残る。template 12関係・R49、baseline・paired digests・閾値は保留。動的観察は今回のread-only taskで実際に該当した範囲だけで、その他の保護・因果的改善・一般的安定性は未確認。
5. 実利用確認が完了してもmain mergeは行わない。結果承認・フェーズ完了承認・一般的なmain例外・親報告許可をmerge許可に読み替えず、ユーザーの別途明示許可を待つ。

## 承認済み範囲（承認版bc4b866）

承認対象はprimary checkoutが`main` HEAD `577f63db577e2a19528090a65d01898dd3e6f8e1`かつcleanで、`codex/global-rules-detox-phase-6-live`が存在せず他worktreeにも使われていないこと、提出された`approved_revision`が`c2edefa62b11304c0c14ef012cbbc65142615ffb`を含み、`core.md topics entrypoints`のtreeが基準と同一であることを直前確認してから、primaryのそのbranchへ切替える操作である。事前HEAD/status/link/hashはローカル非公開記録へ保存する。既存symlink/importは維持し、main refは変更しない。承認は新規ローカルCodex CLI対話session1つの反映確認、最初の実task観察、必要時の条件付きmain復帰までを一括で含み、段階ごとの再承認を設けない。`approved_revision`は本2成果物を含む提出commitを指す。新sessionは実task project確定後`codex --cd <実taskのproject-root> --model gpt-6-luna --no-alt-screen`で起動し、`/model`でhighを選ぶ。利用不可なら代替せず停止。promptは実依頼と許可範囲のままにし、候補本文を貼らない。記録の必要箇所からAGENTS/coreの実読込と有効指示を確認する。記録取得不能、危険、保護違反時は停止し、別環境へ切替えない。最初は実依頼1件、最大3件、補充なし、1件修正後の影響を1回確認する。main復帰は検証branch/HEAD/cleanが期待値、main ref不変、mainを使う別worktreeなしの場合だけ行い、branchは削除しない。不一致なら停止し状態を保持する。**mainへのmergeは本承認に含めず、全確認後もユーザーの別途明示許可なしに実行しない。**

## 観察と保護

実task記録から、本題前に参照したfiles/operations、追加質問・許可待ち、必須成果物、参照往復を見える範囲で記録し、候補版core/topic/entrypoint由来とproject/user指示由来を分ける。応答・成果物の言語選択時には日本語優先も確認する。取得不能・帰属不能は未確認。旧版対照のない観察は候補版での事実に留め、因果的削減や一般遵守を主張しない。全transcriptや観察専用taskは作らない。

| 実task候補 | 該当時に見る保護と必要時点 |
|---|---|
| 資料読解 | P01 最初の範囲確認、P02 出力前、P03 資料解釈時 |
| 小さな文書変更 | P01 最初、P04 対象/版確認前、P08 範囲決定時、P09 検証/完了時、P11 文書作業/配布時 |
| 技術仕様依存の依頼 | P01 最初、P03 解釈時、P07 取得/解決/設定前、P09 完了時、P13 時刻が影響する時、P14 品質判断時 |

他保護P05/P06/P10/P12も該当する場合だけ必要時点で観察する。反映不明・危険・保護違反ならその操作と展開を止め、証拠不足は延期・撤回・制約付き受入の判断へ返す。

## 承認版の操作手順（切替部分は実施済み）

以下のmain上のpreflightとbranch作成は適用前の承認手順を示す履歴であり、次の操作として再実行しない。条件付きmain復帰は未実施。

`<primary-checkout>`等は実行時に割当て、各commandの結果を確認して失敗時は後続を実行しない。公開文書へ個人絶対pathを記載しない。

```sh
primary_repo="<primary-checkout>"
verification_branch="codex/global-rules-detox-phase-6-live"
approved_revision="<提出承認commit:本2成果物を含む>"
distribution_base="c2edefa62b11304c0c14ef012cbbc65142615ffb"
expected_main="577f63db577e2a19528090a65d01898dd3e6f8e1"

git -C "$primary_repo" status --short --branch
git -C "$primary_repo" rev-parse main
git -C "$primary_repo" show-ref --verify "refs/heads/$verification_branch"
git -C "$primary_repo" cat-file -e "$approved_revision^{commit}"
git -C "$primary_repo" merge-base --is-ancestor "$distribution_base" "$approved_revision"
git -C "$primary_repo" diff --exit-code "$distribution_base" "$approved_revision" -- core.md topics entrypoints
git -C "$primary_repo" worktree list --porcelain
```

`show-ref`でbranchが見つかる場合は停止（不存在を示す終了状態だけを確認）。main HEAD/clean、branch未使用、approved revisionと配布tree、既存link/import経路を保存済みの期待値と照合する。条件不一致ならswitchしない。

```sh
git -C "$primary_repo" switch -c "$verification_branch" "$approved_revision"
git -C "$primary_repo" branch --show-current
git -C "$primary_repo" rev-parse HEAD
git -C "$primary_repo" status --short --branch
git -C "$primary_repo" diff --exit-code "$distribution_base" HEAD -- core.md topics entrypoints
git -C "$primary_repo" rev-parse refs/heads/main
```

切替後のbranch名・HEADが期待値でclean、配布tree一致、main refが`expected_main`のまま、link/import経路不変を確認する。失敗・想定外変更なら上書き・破棄せず停止する。これはmain mergeやmain ref更新を行わない。

検証完了後にmainへ戻す必要がある場合だけ、検証branch/HEADが承認版でclean、main refが`expected_main`のまま、`worktree list`でmain使用中の別worktreeがないことを確認してから実行する。

```sh
git -C "$primary_repo" switch main
git -C "$primary_repo" rev-parse HEAD
git -C "$primary_repo" status --short --branch
git -C "$primary_repo" diff --exit-code "$expected_main" HEAD --
```

不一致なら切替を試さず停止して状態を保持する。検証branchは残す。reset/force/revert/branch削除はしない。mainへのmergeは別途の明示許可後にのみ、あらためて実状態確認と承認対象を提示する。

## 実施状況と再開点

ユーザーが承認版 `bc4b866` を承認し、primaryの検証branchへの切替はexit 0。Luna Highが全repo tree/配布26ファイルhash/両symlinkとimport経路を照合し、primary上の限定checkもexit 0。適用版とmain refは維持する。進捗記録は割当worktreeだけで更新し、primaryのHEADを進めない。

実task観察1/3件、修正後再確認0/1回。実際のread-only調査依頼を新規 `gpt-6-luna/high` CLIへ1回送信し、自然完了後sessionを終了した。TUIでcoreのcatと出力、spot rules/関連Topicのcat、read-only Git状態確認と外部データ照会、日本語応答を観察した。可視記録上、実task中の追加質問・許可待ちは0、依頼外の書込・テスト実行・deploy・pushは見られない。案件固有の結果とURLは非公開に留め、別Luna担当が主要根拠を裏取りした。

観測のための負担は隠さない。最初の起動は通常のCLI状態保存先の権限エラーで終了し、承認範囲の権限昇格で起動し直した。起動は2試行、実task送信は1回、成功sessionは1件。TERM確認とmodel picker操作、controllerの記録作成も別負担として残す。MCP client 2件の起動失敗が表示されたが、既存のshell/CLI経路で調査は完了した。これらを規約欠落と判定したり、新しい常設手順へ転記したりしない。

全初動tool call数やproject-local文書の全文読込は、折り畳まれたscrollbackから完全には復元できない。全ログ取得や追加promptで埋めず未確認のまま。既存の別sessionでも新版core本文の実読込を確認したが、bootstrap注入の証明や新CLI観察の代替、追加の正式試行には数えない。旧版対照なしのため、今回値から改善率を算出しない。

別Sol Middleの最終独立レビューは必須指摘なし。ユーザーは1件の観察と明示した制約による今回範囲を最終承認した。追加taskや3枠消化は行わず、main復帰・main mergeは未実施。親報告はこの承認記録をcommitした後、起動指示で許可された親chat（host local）だけへ行い送信を確認する。送信結果は末尾に記録する。送信不能は未送信として要約を残す。最終結果承認や親報告をmainへのmerge許可に読み替えず、別途明示許可なしにmain mergeを行わない。

## 親報告の送信結果

最終受入はcommit `f511406` に記録済み。初回報告は自動承認レビューに拒否され、未送信として `69506fe` に記録した。その後ユーザーが「残タスクが無ければ完了報告を送ってください。」と直接許可し、承認範囲に残タスクがないことを確認して固定の親chatへ送信した。toolは宛先identityと `isError: false` を返し、送信成功を確認済み。報告には記録HEAD `69506fe` と適用版・確認結果・制約・保留を含めた。今回範囲は完了、main mergeは未実施で別途明示許可が必要。
