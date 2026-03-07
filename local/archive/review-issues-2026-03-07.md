# レビュー指摘事項（2026-03-07）

構造レビューで検出した改善点を Issue 形式で管理する。
全 Issue 対応済み（2026-03-07 クローズ）。

---

## ISSUE-001: codex-AGENTS.md が「薄いアダプタ」ではなく二重記述

- **優先度:** 高
- **ステータス:** closed
- **対象:** `entrypoints/codex-AGENTS.md`, `core.md`, `AGENTS.md`

### 問題
- AGENTS.md で「entrypoints は薄いアダプタとして保つ」と宣言しているが、
  `codex-AGENTS.md`（27行・865トークン）は `core.md` の Always-on rules を
  異なる文面でほぼ丸ごとパラフレーズしている。
- 両者を別々に保守する必要があり、片方だけ更新し忘れるリスクがある。
- `checks.json` の `must_include` で同一パターンを両方でチェックしているのは、
  二重記述を前提にした「症状への対処」。

### 根本原因
Codex CLI は `@import` 構文をサポートしていないため、内容を直書きせざるを得ない。

### 対応案
- A) この制約をドキュメント（AGENTS.md / README.md）で明示する
- B) `core.md` → `codex-AGENTS.md` への転記を自動生成するスクリプトを追加する
- C) 少なくとも現状の `must_include` チェックが次善策であることを明文化する

---

## ISSUE-002: Codex App 向け entrypoints の手動コピペ同期に自動検出なし

- **優先度:** 高
- **ステータス:** closed
- **対象:** `entrypoints/codex-app-commit-instructions.md`, `entrypoints/codex-app-pr-instructions.md`

### 問題
- Codex App はローカルファイル参照不可のため、手動コピペ運用。
- 正本（`topics/git-*.md`, `topics/pr.md`）との同期が切れるリスクが最も高い。
- `checks.json` の `must_include` はキーフレーズの存在しか見ておらず、
  内容の意味的乖離は検出できない。

### 対応案
- A) 正本からの自動生成スクリプトを追加する
- B) 正本と entrypoint の diff ベース乖離検出を `check-consistency.py` に追加する
- C) 少なくとも同期リスクをドキュメントで明示する

---

## ISSUE-003: 常駐合算トークンバジェットの監視なし

- **優先度:** 中
- **ステータス:** closed
- **対象:** `scripts/check-size.py`, `policy/checks.json`

### 問題
- Claude Code 起動時、`claude-CLAUDE.md` が `@import` で 6 ファイルを常駐読み込みし、
  合計 ~5,800 トークンを消費する（preflight コメント等を含むと ~6,000〜7,000）。
- `check-size.py` は個別ファイルの肥大化しか監視しておらず、
  常駐合算のトークンバジェットは未監視。
- コメントアウトされた `@import` を有効化すると一気にバジェットが跳ね上がる。

### 対応案
- A) `check-size.py` に「entrypoint ごとの常駐合算トークン」チェックを追加する
- B) `checks.json` に合算バジェットの soft/hard 閾値を定義する

---

## ISSUE-004: `required_files` に漏れ＋自動検出なし

- **優先度:** 中
- **ステータス:** closed
- **対象:** `policy/checks.json`

### 問題
- `required_files` リストは手動更新のため、ファイル追加時に入れ忘れるケースを検出できない。
- 実際に以下のファイルが未登録:
  - `local/ai-human-boundary.md`
  - `topics/sdd.md`
  - `topics/prefix-rules.md`

### 対応案
- A) 漏れている 3 ファイルを即座に追加する（最小対応）
- B) `required_files` を glob パターン（例:「`topics/*.md` は全て必須」）で自動生成する
- C) `check-consistency.py` に「ディレクトリ内の .md が required_files に含まれるか」検出を追加する

---

## ISSUE-005: SDD / TDD / Context Integrity の循環参照

- **優先度:** 中
- **ステータス:** closed
- **対象:** `topics/sdd.md`, `topics/tdd.md`, `topics/context-integrity.md`

### 問題
- sdd.md は「テンプレート本文は context-integrity.md を正本とする」と参照。
- context-integrity.md は SDD 専用プロトコルを内包。
- sdd.md → tdd.md、tdd.md → sdd.md の相互参照もある。
- どちらが上位概念かが曖昧で、読者（エージェント含む）の混乱を招く。

### 対応案
- A) SDD プロトコルのテンプレートを sdd.md 側に移し、context-integrity.md は
  汎用的な再同期ルールに限定する（参照方向を一方向にする）
- B) 3 ファイルの関係図をドキュメントに追加し、依存方向を明示する

---

## ISSUE-006: context-integrity プロトコルの実効性

- **優先度:** 低
- **ステータス:** closed
- **対象:** `topics/context-integrity.md`

### 問題
- Snapshot / Implementation Gate / Evidence の固定テンプレートを
  エージェントが毎ターン正確に出力するかはモデル依存。
- 「5ターンごとに Snapshot Refresh」はターン数カウントの仕組みがなく実行されにくい。
- 本文が批判する「モデル固有の挙動に依存」の状態に陥っている。

### 対応案
- A) PR テンプレートに Evidence セクションを必須化し、外部で強制力を確保する
- B) CI で AC-xxx / TEST-xxx 対応チェックを入れる
- C) 会話中のテンプレート出力への依存を過度に期待しない旨をドキュメントに追記する

---

## ISSUE-007: index 抽出パターンの脆さ

- **優先度:** 低
- **ステータス:** closed
- **対象:** `scripts/check-consistency.py`

### 問題
- `_extract_readme_topics` は `` ^- `topics/(.+\.md)`: `` パターンで抽出。
- `_extract_core_topics` は `^- topics/(.+\.md)\s+…` パターンで抽出。
- フォーマットが少しでもずれると（例: 全角 `…` の代わりに `...`）検出漏れする。

### 対応案
- A) パターンをより寛容にする（例: 区切り文字のバリエーションを許容）
- B) README / core.md の index フォーマットを厳密に定義し、lint で強制する
