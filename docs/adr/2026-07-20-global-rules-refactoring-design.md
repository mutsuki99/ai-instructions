# グローバルルール再設計

- **Status**: Accepted
- **Date**: 2026-07-20
- **Supersedes in part**:
  - `2026-05-19-core-md-footprint-reduction-design.md`
  - `2026-05-20-aggregate-limits-restructure-design.md`
  - `2026-05-20-core-md-token-budget-design.md`
  - `2026-05-20-superpowers-optional-design.md`
  - `2026-05-20-tool-neutral-conventions-design.md`

## Context

グローバル配布物は 27 ファイル、28,527 tokens まで増加した。機械チェックは成功する一方、
自然言語レビューではルール優先順位の自己矛盾、entrypoint の適用範囲タグ変質、配布境界の
汚染、参照先節番号のドリフトを検出した。コード監査では worktree edit guard の相対パス
traversal、topics 構造検証漏れ、tokenizer 不一致の未検出、hook テスト未統合も確認した。

リファクタリングで文量だけを減らすと、矛盾を温存したまま発見しづらくなる。このため、
先に意味上の優先順位・配置境界・検証責務を確定し、安全修正から段階的に反映する。

## Decision

### 1. 実効的な優先順位を一つにする

解決順位は「ユーザーの明示指示 > プロジェクト規約 > グローバル invariant >
グローバル default」とする。`invariant` はグローバル設定内で常時適用する分類であり、
上位のユーザー／プロジェクト指示まで無効化する意味にはしない。安全上さらに上位に置く
制約はグローバル文書内のタグではなく、実際の system / platform policy が担う。

### 2. 配布物と保守実装の境界を閉じる

`core.md` / `topics/` / `entrypoints/` は別プロジェクトでも字義どおり成立する AI 実行規約だけを
持つ。ai-instructions 固有のパス集合、`policy/`、`scripts/`、レビュー実装は `local/` へ置く。
任意ツールの固定出力先は global default にせず、プロジェクト内の採用証拠と設定を確認する。

### 3. entrypoint は適用範囲を変換しない

Codex App 用の貼り付け型 entrypoint は本文を持てるが、正本の `[invariant]` / `[default]` /
`[verify-first]` を保持する。同期検査は見出し名の部分一致ではなく、正本条項ごとの意味・タグを
表す policy marker を検査する。ツール操作は固有名ではなく能力ベースで記述し、機構がなければ
親エージェントによる逐次実行またはテキスト確認へ降格する。

### 4. セッション状態管理を一本化する

Canonical Context の正本は `context-integrity.md` とする。完全 Snapshot は作業開始、仕様変更、
コンテキスト圧縮後の再同期時だけ作成する。通常ターンは delta / unresolved の更新だけでよい。
`sdd.md` は実装ゲートと traceability の入口とし、Tier・成果物の詳細topicへ導く。完全状態の毎ターン再掲は要求しない。

### 5. 常駐量と条件付き読込量を別々に減らす

`core.md` はトリガー語、最小安全条件、参照だけを持つ。用途が異なるスキーマと人向けテンプレは
同時に読む必要がない形へ圧縮する。現行 soft/hard 閾値は、意味上の整理が完了するまで引き上げない。
baseline は全差分と意図を提示し、ユーザーの明示承認を得るまで更新しない。

読み込み経路と予算は次のとおりとする。合算監視は実際に同時参照する経路を表し、条件付き topic を
便宜的に常駐扱いしない。

| クラス | 内容 | 目標 |
|---|---|---|
| Bootstrap | tool entrypoint + `core.md` | 1,800 tokens 以下 |
| Standard implementation | Bootstrap + SDD（入口・Tier・成果物）+ TDD + review | 6,000 tokens 以下 |
| Code + docs | Standard implementation + doc lifecycle + review summary | 8,000 tokens 以下 |
| Conditional supplements | dependency / deploy / context resync / structured report | 発火時だけ追加 |

個別入口文書は既存 soft 上限（`AGENTS.md` 1,200 tokens、`README.md` 110 行）へ戻す。
topics 合算は soft 上限の 5% 以上を余白として確保する。

### 6. 機械チェックを設計境界と一致させる

- worktree edit guard は比較前に `.` / `..` と symlink を解決する。
- `topics/` の2段以上のネストと、policy に未登録の topic ファイルをエラーにする。
- baseline と current の tokenizer model 不一致をエラーまたは明示警告にする。
- `check-all.sh` から既存hookテストを実行する。
- `required_files` は AGENTS.md が必須導線とする local 文書・hook 実装を含める。
- 恒常的な false-positive WARN は成功扱いのノイズとして放置しない。

## Implementation order

1. worktree edit guard の回帰テストと修正。
2. 明白な参照・テンプレ・glob・登録漏れを修正。
3. 優先順位、配布境界、entrypoint タグを正本へ反映。
4. SDD / Context Integrity とレビュー報告を圧縮。
5. 検証スクリプトと policy を強化。
6. 全テスト、自然言語レビュー、footprint 再計測。
7. baseline 差分を提示し、別途承認後にのみ更新。

## Acceptance criteria

- 相対 traversal と worktree 内 symlink 経由の外部編集が deny される。
- 全グローバル条項が一意の優先順位で解決できる。
- Codex App entrypoint の適用範囲が正本と一致する。
- グローバル配布物が ai-instructions 固有の `policy/` / `scripts/` を実行時前提にしない。
- 未登録 topic、深すぎる topic、tokenizer 不一致を機械検出できる。
- `./scripts/check-all.sh` が全テストを通す。
- core とコード変更セッションの footprint が少なくとも soft 閾値以下へ戻るか、残超過を明示する。

## Consequences

- ルール追加時に適用範囲タグと配布境界を意識する必要が増える。
- Codex App entrypoint はタグ保持のため節が増える可能性があるが、重複本文の圧縮で相殺する。
- Superpowers の設定がないプロジェクトでは、固定パスを推測せず確認が必要になる。
- 検証強化により、従来通っていた未登録ファイルや深い topics 構造はエラーになる。

## Reflected in

- `core.md`, `topics/`, `entrypoints/`
- `AGENTS.md`, `README.md`, `local/`
- `policy/checks.json`（footprint baseline は別承認まで未更新）
- `scripts/`, `.githooks/`
- `docs/adr/README.md`
