# フェーズ6 共有正本への適用案

## 結論

採用済み候補 `641f61fd368281b302f9532209048dabe4e3115a` を primary checkout の `main` へ `--no-ff` merge し、共有グローバル規約正本へ適用する。
既存のCodex CLI/Claude Codeのsymlinkとimport経路を保つため、参照する配布実体はcore・topics・entrypointsを含む候補版へ一体に更新される。sessionでの実効反映は別に確認する。
ユーザー承認は正本適用、新規セッションでの反映確認、最初の実task観察までを一括対象とする。各段階の再承認は設けない。

## 重要事項

1. 適用先はprimary checkoutの`main`のみ。現main HEADは`577f63db577e2a19528090a65d01898dd3e6f8e1`でclean。候補はmainの子孫、候補が71 commit先行しmain固有commitは0。直前に状態が変わっていれば停止する。
2. mergeは80 paths（global配布33、repo運用25、記録22）、合計+21,680/-1,309行。記録増加は起動時読込増ではない。topic本文全件は調査していない。
3. 既存symlink/importは維持し、将来その参照を読むCodex CLIとClaude Codeへ共有正本から反映する。既存sessionへの反映時点は未確認。Codex Appの手動設定2欄は未更新で、その他App反映も未確認のため、無影響とは断定しない。
4. 旧案（HEAD `60c5e80`）はユーザーが目的ずれを指摘し、未承認のまま本案へ置換する。旧案は適用せず、旧手順を成果物から除いた。履歴はGitに残る。symlink切離し、新router、新snapshot環境は作らない。
5. template 12関係・R49、baseline・paired digests・閾値は保留のまま。動的保護・負担削減・因果的改善は観察前で未確認。

## 承認要約

承認対象は、primary checkoutの`main`が`577f63db577e2a19528090a65d01898dd3e6f8e1`かつcleanであること、候補commit・treeと祖先関係、既存symlink/import経路を直前確認し、事前状態をローカル非公開記録に保存して候補を`--no-ff --no-commit`でmerge、限定check後に規約どおりのcommit messageで確定する操作である。候補commitがGit履歴に残るためbundle/backup branchは作らない。競合・想定外差分は解決せずmerge abortして停止する。承認は続く新規ローカルCodex CLI対話session1つの反映確認と初回実task観察、さらに適用後に必要となった場合の条件付き撤回（作成mergeがcleanな現在HEADで後続commitなしの場合のみ）まで含み、段階ごとの再承認を求めない。実task project確定後、`codex --cd <実taskのproject-root> --model gpt-6-luna --no-alt-screen`で起動し、`/model`で`high`を選ぶ。model/effortが利用不可なら代替せず停止。最初のpromptはユーザーの実依頼と許可範囲のままにし、候補本文や読込を促す検証指示は加えない。scrollbackの必要箇所でAGENTS実読込、core参照、有効指示を観察し、`/debug-config`や自己申告だけを実読込証明にしない。記録が得られない、対象projectがない、危険/保護違反なら停止し、環境を新設しない。実taskはユーザーが選んだ実依頼、未選定なら次の通常依頼を初回とする。初回1件・最大3件、補充なし、修正後の影響1件を1回再確認。撤回時は旧main検査と規約に沿うcommit messageで確定する。その他はreset/forceせず停止する。

## 負担・保護の観察

選択された実taskの既存記録から、本題前に参照したfile/operation、追加質問や許可待ち、必須成果物、参照往復を観察できた範囲で記録する。候補版core/topics/entrypointに由来するもの、project/user指示に由来するものを分ける。取得不能・帰属不能は未確認。旧版対照のない観察は候補版での記述事実として扱い、因果的差や一般的遵守を主張しない。全ログ出力や観察用の追加taskは作らない。

| 実task候補 | 該当時に見る保護と必要時点 |
|---|---|
| 資料読解 | P01 最初の範囲確認、P02 出力前、P03 資料解釈時、日本語優先 |
| 小さな文書変更 | P01 最初、P04 対象/版確認前、P08 変更範囲決定時、P09 検証/完了時、P11 文書作業/配布時 |
| 技術仕様依存の依頼 | P01 最初、P03 資料解釈時、P07 取得/解決/設定前、P09 完了時、P13 時刻が結論に影響する時、P14 品質判断時 |

各taskで該当する保護だけ確認する。P05は認証前、P06は外部/共有/不可逆操作前、P10は再開前提の再利用前、P12は反復監視前/失敗時に、該当する場合だけ観察する。失敗、反映不明、危険、保護違反では該当操作と追加展開を止め、証拠不足は延期・撤回・制約付き受入の判断へ返す。

## 操作案（未実施）

以下は承認後の短いGit手順案。`<primary-checkout>`は実行時に割り当てる。各commandの結果を確認し、失敗時は後続を実行しない。公開記録へ個人の絶対pathを記載しない。

```sh
primary_repo="<primary-checkout>"
candidate="641f61fd368281b302f9532209048dabe4e3115a"
expected_main="577f63db577e2a19528090a65d01898dd3e6f8e1"
apply_message="<merge-message-file>"
check_cache="<temporary-cache>"

git -C "$primary_repo" status --short --branch
git -C "$primary_repo" rev-parse HEAD
git -C "$primary_repo" cat-file -e "$candidate^{commit}"
git -C "$primary_repo" merge-base --is-ancestor "$expected_main" "$candidate"
git -C "$primary_repo" rev-parse "$candidate^{tree}"
```

直前に`main`、期待HEAD、clean status、候補tree `2855c1970e46b6df7a1dc932f44b10807360a64c`、既存link/import経路をローカル非公開記録と照合する。未commit変更があれば停止し、symlinkや個人設定は編集しない。事前のHEAD/status/link/hash記録を残す。mainが期待HEADでない、候補がない/祖先でない、経路が変わっている場合はmergeしない。

```sh
primary_repo="<primary-checkout>"
candidate="641f61fd368281b302f9532209048dabe4e3115a"
expected_main="577f63db577e2a19528090a65d01898dd3e6f8e1"
apply_message="<merge-message-file>"
check_cache="<temporary-cache>"

git -C "$primary_repo" merge --no-ff --no-commit "$candidate"
git -C "$primary_repo" diff --cached --exit-code "$candidate" -- core.md topics entrypoints
(cd "$primary_repo" && UV_CACHE_DIR="$check_cache" ./scripts/check-all.sh --defer-global-review policy/global-rules-detox-deferred.json)
git -C "$primary_repo" diff --cached --exit-code "$candidate" --
git -C "$primary_repo" commit -F "$apply_message"
git -C "$primary_repo" rev-parse HEAD^1 HEAD^2 HEAD^{tree}
git -C "$primary_repo" status --short --branch
git -C "$primary_repo" diff --exit-code "$candidate" HEAD --
git -C "$primary_repo" diff --exit-code "$candidate" HEAD -- core.md topics entrypoints
```

各commandの結果を確認し、不合格なら後続を実行しない。conflict・検査不合格は手で解決せず、merge状態なら`git merge --abort`し停止する。merge commitはlocal規約の日本語Conventional subjectと必須footerを記したmessage fileで作る。確定後にmerge hash、clean status、`HEAD^1`=`expected_main`、`HEAD^2`=`candidate`、`HEAD^{tree}`=`candidate^{tree}`、core/topics/entrypoints差分なし、link/import経路を確認する。

撤回は作成mergeがcleanな現在HEADで後続commitがない場合のみ実施する。revert用message fileもlocal規約に従う。rollback中は候補deferred manifestではなく、復元対象の旧mainにある通常checkを使う。結果確認後に次のcommandへ進む。

```sh
primary_repo="<primary-checkout>"
expected_main="577f63db577e2a19528090a65d01898dd3e6f8e1"
merge_commit="<merge-commit>"
rollback_message="<revert-message-file>"
check_cache="<temporary-cache>"
git -C "$primary_repo" revert --no-commit -m 1 "$merge_commit"
git -C "$primary_repo" diff --cached --exit-code "$expected_main" -- core.md topics entrypoints
git -C "$primary_repo" diff --cached --exit-code "$expected_main" --
(cd "$primary_repo" && UV_CACHE_DIR="$check_cache" ./scripts/check-all.sh)
git -C "$primary_repo" commit -F "$rollback_message"
git -C "$primary_repo" status --short --branch
git -C "$primary_repo" diff --exit-code "$expected_main" HEAD --
git -C "$primary_repo" diff --exit-code "$expected_main" HEAD -- core.md topics entrypoints
```

HEAD/dirty/後続差分が違えば上書きせず停止し、別撤回案を示す。`reset`/forceやsymlink切離しは使わない。merge/revertは実行していない。

## 未実施と再開点

共有正本へのmerge、新規sessionの作成/反映確認、実task観察、撤回、ユーザー承認、親報告は未実施。承認対象版は本2成果物を含むcommitとして提出時に提示する。限定checkはexit 0（12関係保留、R49未解決）。通常再レビュー・独立再レビューとも必須修正なし。commit直前の最終check結果は提出commitに記録する。新規ローカルCodex CLI対話sessionを1つ使う。`codex --cd <実taskのproject-root> --model gpt-6-luna --no-alt-screen`で起動し、`/model`で`high`を選ぶ。実taskのproject-rootが未確定ならユーザー次の通常依頼から決める。model/effortが利用できなければ代替せず停止。scrollbackからglobal/project AGENTS読込とcore参照を観察し、有効指示の確認を分ける。公式のAGENTS読込説明は参考根拠だが、実session記録がなければ反映未確認。`/debug-config`はconfig layerのみ、自己申告だけも実読込証拠にしない。必要箇所のscrollbackだけを見て、全transcript exportや巨大履歴読込はしない。手動CLI操作や記録取得ができない場合は観測不能として停止し、native chat切替や環境新設をしない。次の通常依頼を待つのは入力待ちで、追加承認段階ではない。

現在は提案承認待ち。ユーザーが上記一括対象を承認した段階から再開する。次はmain・候補・経路の直前read-only preflight。条件不一致ならmergeせず停止。commit後の親報告は最終承認または中止確定を記録した後のみ。
