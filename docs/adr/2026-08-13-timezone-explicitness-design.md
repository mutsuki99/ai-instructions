# 日時のタイムゾーン明示の必須化

- **Status**: Accepted
- **Date**: 2026-08-13

## Context

エージェントが日時を扱う場面（作業ログ、完了報告、コミットメッセージ、ドキュメント、
締切や経過時間の計算）で、タイムゾーン（TZ）を書かずに「10:00」「昨日の 23:30」とだけ
提示すると、次の誤解が起きる。

- **読み手の誤解**: 応答を読むユーザーや、公開リポジトリのコミット履歴・ドキュメントを
  読む第三者は、その時刻がどの TZ 基準かを判別できない。TZ が異なる読み手は別の時刻として
  受け取る。
- **判断の誤り**: TZ 次第で結果が変わる判断（締切超過の有無、経過時間、日付境界をまたぐか、
  複数ソースのログ突合）を、TZ を確定せずに進めると、計算自体が正しくても結論が誤る。
- **前提の不可視化**: TZ 未指定の入力を暗黙にローカル TZ と解釈して進めた場合、その前提が
  出力に残らないため、後から誤りに気づけない。

実際にはローカル TZ が JST（Asia/Tokyo）であるため、未指定入力を JST と解釈すること自体は
妥当であり、毎回ユーザーへ確認するのは冗長である。問題は「解釈したこと」と「解釈した結果」が
出力に現れないことである。

## Decision

1. **新規トピックファイル** `topics/lang/datetime.md` を作成し、ファイル冒頭で
   **`[invariant]`** を一括宣言し、既定 TZ の節のみ `[default]` を明示する。
   - 分類理由: 「TZ を省略しない」は誤解と誤判断を防ぐ正しさの guardrail であり、どの
     プロジェクトでも必須の行動として `[invariant]` が妥当。一方「未指定なら JST」は
     ローカル環境に由来する既定値であり、プロジェクト規約やユーザー指示で上書きされうる
     ため `[default]`（`topics/agent/rule-scope.md` の判定ヒューリスティクス準拠）。
2. **適用範囲**: エージェントの**出力表記**と**入力解釈**に限定する。実装するコードの
   datetime 処理・cron・ログ出力の TZ 設計は本 ADR のスコープ外とする。
3. トピック本文に次を収録する。
   1. **出力の TZ 明記**: 絶対時刻を書くときは TZ を省略しない。原則は ISO 8601 + offset
      （`2026-08-13T10:00:00+09:00`）。散文では `2026-08-13 10:00 JST` のような TZ 略称
      併記も認める。
   2. **既定 TZ**: 入力に TZ 指定がなければローカル TZ = JST（`Asia/Tokyo`, `+09:00`）と
      解釈してよい。
   3. **前提の明示**: 既定 TZ を当てはめて解釈した場合、その前提を出力に明示する。黙って
      推測しない。
   4. **曖昧さの解消**: 結論が TZ 次第で変わる判断は、推測で進めず確認する。
   5. **例外**: 時刻を含まない日付のみの表記（ADR ファイル名の `YYYY-MM-DD` 等）と相対表現
      （「3 日前」）は TZ 明記を要さない。ただし日付境界が判断に影響する場合は明記する。
4. `core.md` の Always-on rules にトリガー語 + 参照リンクのみの 1 行を追加する
   （`topics/agent/rule-scope.md` スタイルガイド準拠）。
5. 追加分の常駐 footprint を相殺するため、`core.md` Personal defaults の
   macOS / colima 参照行を削除し、情報量の多い Always-on rules 側の `[verify-first]` 行へ
   一本化する。同一トピックへの同一導線が 2 行あり、削除しても参照経路は失われない。
6. `topics/agent/rule-scope.md` §Index、`README.md` のトピック表、`policy/checks.json` の
   `required_files` に新トピックを登録する。

## Alternatives Considered

### 既存 `topics/lang/communication.md` に節として追加

→ 不採用。communication.md は言語・訳語・性格・表記ゆれを扱うトピックであり、「出力の書き方」
には収まるが「入力の解釈と前提の明示」までは責務が広がる。また core.md からの導線が
Personal defaults の `[default]` 行しかなく、`[invariant]` として効かせられない。

### `topics/agent/safety.md` に追加

→ 不採用。TZ 曖昧は破壊的操作や秘匿情報のような安全事故ではなく、表記と解釈の正しさの問題で
ある。safety.md は既に §A〜§E と肥大しており、責務を広げない。

### 既定 TZ も `[invariant]` にする

→ 不採用。JST はこのローカル環境に由来する既定値であり、他 TZ のプロジェクトで作業する場合に
上書きできる必要がある。上書き不能にすると誤った既定を強制する。

### 形式を ISO 8601 + offset のみに限定する

→ 不採用。散文中の「2026-08-13 10:00 JST」は読み手に十分一意であり、これを禁じると自然な
日本語表現が書けなくなる。機械可読が要る場面で offset 形式を原則とすれば目的は達せられる。

### core.md へ追記せずトピックだけ置く

→ 不採用。常駐側にトリガー語がないと、日時を書く場面でトピックを読みに行く契機が生まれず、
ルールが実行時に効かない。

## Acceptance Criteria

1. `topics/lang/datetime.md` に上記 5 点の条項が存在し、既定 TZ の節だけが `[default]` と
   宣言されている。
2. `core.md` Always-on rules から新トピックへの参照が 1 行で張られている。
3. `core.md` Personal defaults から macOS / colima 参照行が削除され、Always-on rules 側の
   参照が残っている。
4. `topics/agent/rule-scope.md` §Index と `README.md` のトピック表に新トピックが登録されて
   いる。
5. 新トピック本文および本 ADR にプロジェクト固有事実が含まれない（D-7 / スコープ分離準拠）。
6. `docs/adr/README.md` の Decisions 索引に本 ADR の行が追加されている。
7. `./scripts/check-all.sh` が成功する。

## Consequences

- 日時を書くたびに TZ を添える手間が増えるが、読み手の誤解と TZ 依存の誤判断を防げる。
- 未指定入力を JST と解釈した事実が出力に残るため、前提の誤りを後から検出できる。
- 常駐 footprint は Always-on rules の 1 行増と macOS 重複行の削除で概ね相殺され、Bootstrap
  最大セットは実測 1759 → **1786 トークン**（soft 1800 内、残 14t）。「残マージン 5% 未満」の
  WARN は本変更前（残 41t）から出ており、本 ADR では解消しない。常駐予算そのものの見直しは
  別の意思決定として扱う。
- topics 合算は新トピック分（実測 1017 トークン。既存の `communication.md` 880 /
  `monitoring-signal-precheck.md` 1168 と同水準）で 23344 → **24386 トークン** となり、
  soft 25000 は超えないが「残マージン 5% 未満」（残 614t, 2.5%）の WARN が新たに出る。
  group 上限そのものへの抵触はなく、閾値の見直しは本 ADR のスコープ外とする。
- footprint baseline（`policy/global-footprint-baseline.json`）の反映はユーザー明示承認のうえ
  `scripts/update_global_footprint_baseline.py` で行う（AI 自動実行禁止）。
- `topics/ops/security-deps.md` の依存検疫 72 時間判定（UTC 基準）とは矛盾しない。本ルールは
  「基準 TZ を明記する」ことを要求するのみで、個別ルールが定める基準 TZ を変更しない。
- cross-scope の登録 relationship は増えない。実装コード側の TZ 設計や template 側への展開が
  必要かは、`reviewing-global-rules` の cross-scope 軸レビューで別途判断する（follow-up 候補）。

## Reflected In

> 本 ADR の決定は実装済み（`./scripts/check-all.sh` 成功を確認）。

- `topics/lang/datetime.md`（新規）
- `core.md`（Always-on rules に 1 行追加、Personal defaults の macOS 重複行を削除）
- `topics/agent/rule-scope.md`（§Index に 1 行）
- `README.md`（トピック表に `datetime` を追加。併せて未登録だった
  `monitoring-signal-precheck` の drift も修正）
- `docs/adr/README.md`（Decisions 索引に 1 行）
- `policy/checks.json`（新トピックを `required_files` に登録し、core.md 変更に伴う
  cross-scope relationship の digest / decision を再確認）
