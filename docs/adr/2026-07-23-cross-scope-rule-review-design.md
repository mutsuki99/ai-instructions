# cross-scope 規約レビューの意味契約

- **Status**: Accepted
- **Date**: 2026-07-23
- **Extends**: `2026-07-20-project-template-monorepo-import.md`

## Context

project-template 取り込み後、global 規約と template 規約の登録済み対応関係は
digest と一部の安定不変条件で検査できるようになった。一方、digest は反対側を
再確認した事実しか示さず、共有すべき意味、scope 固有詳細、転記禁止事項の妥当性は
自然言語レビューに残る。

既存 `reviewing-global-rules` は global 配布物だけを7軸で評価し、
project-template と `cross_scope_checks` の構造を対象外としていた。このままでは、
未登録の意味重複、意図的差分の陳腐化、scope 固有手順の逆流を定期レビューできない。

## Decision

1. `reviewing-global-rules` に8番目の `cross-scope` 軸を追加する。
2. 既存7軸は global 専用のまま維持し、template 単体の全面品質レビューへ拡張しない。
3. `cross-scope` 軸だけが global 配布物、`project-template/template/`、対応関係の
   契約メタデータを評価対象とする。
4. 各 relationship に永続的な `contract` を置き、次を明示する。
   - `mode`: 意味同等または scope 適応
   - `shared_invariants`: 両側で維持する意味
   - `global_only`: global だけが持つ詳細
   - `template_only`: template だけが持つ詳細
   - `forbidden_transfer`: 他方へ転記しない内容
5. 既存 `review.decision` / `rationale` / `digests` は変更単位の判断記録として維持し、
   平常時の意味契約と分離する。
6. checker は契約スキーマ、glob の scope 境界、安定不変条件と relationship の接続を
   検査し、relationship snapshot を JSON で提供する。
7. 通常チェックでは未レビュー digest を引き続き失敗とする。自然言語レビューでは
   明示オプションにより review pending だけを警告へ降格し、他の検証を継続できる。
8. cross-scope 所見は複数の対象箇所、relationship ID、転記アクションを持つ。

## Alternatives Considered

### template を既存7軸すべてへ追加する

template の具体的配置や ecosystem 手順を global footprint・ツール互換性と同じ基準で
評価する誤りと、全ファイルを軸数分読む負荷が生じるため不採用とした。

### global と template の共通本文を自動生成する

template の自己完結性と scope ごとの表現自由度を損ない、ツール固有詳細や具体的配置が
逆流しやすくなるため不採用とした。

### digest と marker 検査だけを維持する

未登録重複や意味の弱体化を検出できず、今回の定期レビュー要件を満たさないため不採用とした。

## Acceptance Criteria

- 引数なしの定期レビューが global 7軸と `cross-scope` 軸を選択する。
- `global` プリセットで既存7軸だけを選択できる。
- 各 relationship が意味契約と変更単位の review 記録を分離して持つ。
- checker が不正契約、空 glob、scope 外 glob、未登録 relationship 参照を失敗させる。
- checker が JSON snapshot と review-pending 継続モードを提供する。
- cross-scope レポートが複数対象と転記アクションを表現できる。
- template は global footprint の対象へ入らない。
- `./scripts/check-all.sh` が成功する。

## Consequences

- relationship 追加時に意味境界を文章で定義する負担が増える。
- digest 更新だけではレビュー完了にならず、契約に対する判断理由が必要になる。
- template 単体の明瞭性・鮮度・効率を全面評価する場合は、別スキルまたは別レビューを使う。
- `cross-scope` 軸は未登録重複を探すため、登録済みファイル以外の一覧も一度確認する。

## Reflected In

- `skills/reviewing-global-rules/`
- `policy/checks.json`
- `scripts/check-project-template.py`
- `scripts/test_project_template_checks.py`
- `scripts/check-all.sh`
- `local/repo-maintenance.md`
- `local/global-rule-monitoring.md`
- `project-template/docs/rule-overlap-map.md`
- `docs/adr/README.md`
