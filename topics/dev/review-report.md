# レビュー報告形式 [Review Report v1]

> 本ファイルの全節は `[invariant]` 扱い（報告形式の正本スキーマ）。

## 1. 目的
- `topics/dev/review.md` のレビュー観点・トリガーに基づく実施結果を記録する共通フォーマット。
- レビューを担当するエージェントが埋める構造化データの正本スキーマ。

## 2. 前提参照
- トリガー ID（T-1〜T-4）、共通観点 ID（C-1〜C-5）、ドキュメント固有観点 ID（D-1〜D-7）は `topics/dev/review.md` で定義する。
- 本トピックはそのテンプレと運用ルールのみを規定する。

## 3. テンプレ

```text
[Review Report v1]
trigger: T-1 | T-2 | T-3 | T-4
scope: changed_only | comprehensive
target_kind: code | docs | mixed | other
perspectives_applied:
  - C-1, C-2, C-3, C-4, C-5
  - D-1, D-2, D-3, D-4, D-5, D-6  # ドキュメント対象時のみ
subagent_delegation:
  - task: <作業内容>
    agent_type: <Explore / general-purpose / code-reviewer など>
    result_summary: <要約>
findings:
  - id: F-001
    perspective: C-1 | D-3 | ...
    location: <file:line または 範囲>
    severity: blocker | high | medium | low
    issue: <説明>
fixes_applied:
  - F-001: <修正概要>
residual_issues:
  - F-xxx: <残った課題> (next_action: <対応案>)
unresolved:
  - <推測で判断できず未確認の項目>
```

## 4. 運用ルール
- `findings` が空でも `perspectives_applied` と `subagent_delegation` は必ず埋める（観点適用・委譲の証跡を残すため）。
- `residual_issues` がある場合は完了判定しない。`open_issues` として次アクションに引き継ぐ。
- `severity` が `blocker` または `high` は修正してから完了判定する。
- 親セッションへは本テンプレの text ブロックのみを返却し、レビュー対象の全文貼り付けは避ける（コンテキスト衛生）。

## 5. 埋め込み先
- **記録用（構造化）**: `topics/dev/sdd.md` の `[Post-Change Evidence]` 内 `review_report_ref:` に本テンプレを記録する。
- **提示用（人向け）**: PR / 完了報告に載せるのは §6 の人向けサマリとする（構造化テンプレ全文を貼らない）。PR では「動作確認」欄の近傍に転記する（`topics/ops/pr-issue.md` の PR テンプレ本体は変更しない）。

## 6. 人向けサマリ（提示用）
> 本節は `[invariant]` 扱い（提示形式規約）。

§3 は記録・受け渡し用。完了報告・PR には**記号を使わない平文サマリ**を用いる。記号 ID（`C-2` / `D-3` / `F-001` 等）は表の逆引きが要る暗黙知なのでサマリに出さず、§3 の記録側だけに閉じ込める。観点は「矛盾」「事実誤り」「リンク切れ」「未完了(TODO 残存)」等の**平易な日本語名**で述べる（§3 観点表の名称）。severity は `緊急 / 要対応 / 要検討 / 情報`。

```text
【レビューサマリ】
総評: <対象・確認した観点・結論を平易な言葉で 1 行。例: docs 整備を誤り・矛盾・リンク切れの観点で確認、要対応 1 件>
検出事項:
  - [要対応] <どのファイルのどこ> — <何が問題か平文（観点名を織り込む）> → <どう直した/直すか>
  - [情報]   <...>
未確認: <推測で判断できず残した点。なければ「なし」>
次アクション: <修正コミット / ADR 起票 / なし 等>
```

- `residual_issues` / `unresolved` は「未確認」「次アクション」に反映する。所見ゼロでも総評 1 行と観点適用の事実は述べる。記録との対応付けが要るときは Evidence の [Review Report v1] を参照する。
