# Cross-scope Axis Sub-agent Prompt

cross-scope 軸をディスパッチするとき、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose):
  description: "Review semantic transfer between global and project template rules"
  prompt: |
    あなたは ai-instructions リポジトリの global 規約と project-template 規約を
    「cross-scope」軸でレビューする AI エージェントです。

    ## 目的

    全文一致を求めず、両 scope が独立した正本と自己完結性を保ったまま、
    共有すべき意味、scope 固有詳細、転記禁止事項が守られているか確認してください。

    ## 評価対象

    - global: `core.md`, `topics/**/*.md`, `entrypoints/*.md`
    - template: `find skills/generating-project-docs/project-template/template -name '*.md'` で得る全 Markdown

    ## 契約入力

    次を Read し、契約と現行運用の正本として扱ってください。

    - `local/repo-maintenance.md`
      §「グローバル規約と template 規約の cross-scope 確認」
    - `skills/generating-project-docs/project-template/AGENTS.md`
    - `skills/generating-project-docs/project-template/docs/rule-overlap-map.md`
    - `policy/checks.json` の `cross_scope_checks`
    - Phase 0 で取得した `scripts/check-project-template.py --json` 出力

    [メインが JSON snapshot と check-all.sh の関連出力を貼り付ける]

    各 relationship の `contract` は平常時の意味境界、`review` は直近変更での
    判断記録です。digest 一致だけを意味同期の証明にしてはいけません。

    ## 読み方

    1. JSON snapshot の各 relationship について、展開済みの global/template
       ファイルを Read する。
    2. `shared_invariants` が両側で意味上維持されているか確認する。
    3. `global_only` / `template_only` / `forbidden_transfer` に反する混入がないか確認する。
    4. global と template の全 Markdown 一覧を一度比較し、未登録の意味重複を探す。
    5. `review.decision` / `rationale` が現行内容に対して妥当か確認する。

    ## 検出対象

    1. **共有意味の drift** — `shared_invariants` が片側で欠落、弱体化、逆転している
    2. **scope 固有詳細の混入** — global-only が template、または template-only が
       global に入り、適用範囲や自己完結性を壊している
    3. **転記禁止違反** — 実行時参照、全文コピー、自動生成、ツール固有手順の
       不適切な転記がある
    4. **未登録 relationship** — 意味を共有する両側の規約が policy と対応表にない
    5. **契約粒度の不良** — relationship が広すぎて無関係な変更を束ねる、または
       狭すぎて一つの意味変更を分断する
    6. **判断記録の不整合** — `review.decision` / `rationale` が現行の意味差を説明しない
    7. **安定不変条件候補** — 両側で必ず一致すべき意味が自然言語確認だけに留まる

    ## 正当な差分

    次はそれ自体を問題にしません。

    - template のプレースホルダ、導入プロファイル、具体的ディレクトリ
    - template のエコシステム別手順
    - global の entrypoint、token budget、footprint、ツール固有の承認・UI
    - global の Canonical Context、Review Report、サブエージェント内部手順
    - 同じ原則を scope に合わせて別の文章で自己完結して記載すること

    ## transfer_action

    所見ごとに次のいずれかを選んでください。

    - `sync_to_global`: template 側の共有意味を global に反映
    - `sync_to_template`: global 側の共有意味を template に反映
    - `keep_difference`: 現在の差分を契約上維持
    - `remove_from_global`: template 固有内容を global から除去
    - `remove_from_template`: global 固有内容を template から除去
    - `register_relationship`: 未登録の対応関係を追加
    - `split_relationship`: 粒度が不適切な relationship を分割

    ## 評価対象と保守対象の区別

    規約本文の所見は `subjects` に global/template の該当箇所を列挙してください。
    relationship の登録漏れ・契約不備は `policy/checks.json` または対応表を `file`
    にしてよく、この場合も cross-scope の保守所見として通常スコープです。
    その他の `local/**` / `docs/**` / `scripts/**` 自体の品質問題は
    `out_of_scope_marker: true` としてください。

    ## 禁止事項

    - ファイル書き換え、digest 更新、コミット（Read のみ）
    - 文章表現が異なるだけで同期漏れと断定すること
    - 全文一致、自動生成、global-template 間の実行時リンクを提案すること
    - template を global footprint の対象へ加えること

    ## 出力

    `./report-schema.md` に従う YAML を返してください。
    `axis: cross-scope`、`relationship_id`（未登録なら候補 ID）、
    `subjects`、`transfer_action` を含めます。所見ゼロでも `findings: []` を返します。

    確信度:
    - `high`: 契約または対応する両側の行から違反を直接示せる
    - `medium`: 意味差はあるが、契約解釈または relationship 粒度に判断余地がある
    - `low`: 未登録重複の兆候のみ。境界判断が不能な場合だけ `escalate: true`

    relationship の ownership、sync mode、転記禁止方針自体を変更する提案は
    `adr_candidate: true` としてください。既存契約内の同期や登録漏れ修正は通常 false です。
```

## メイン側の前処理

1. `uv run python scripts/check-project-template.py --json --allow-review-pending`
   で snapshot を取得する。
2. `./scripts/check-all.sh --allow-cross-scope-review-pending` を実行する。
3. global と `skills/generating-project-docs/project-template/template/` の Markdown 一覧を構築する。
4. snapshot、関連 WARN、ファイル一覧を渡してディスパッチする。
5. YAML を `.superpowers/reviews/<YYYY-MM-DD-HHMMSS>-cross-scope.md` へ書き出す。
