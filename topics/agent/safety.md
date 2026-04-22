# 安全行動（read-only 制約・入力ノイズ正規化・想定外中断）

> 本ファイルの全節は `[invariant]` 扱い（安全規約）。

## A. 調査タスクの read-only 制約

### 適用条件
リサーチ・コード読解・原因調査・構成確認など、情報収集が主目的のタスク。

### ルール
- ファイル編集・作成・削除を行わない
- 破壊的コマンド（git reset --hard, rm 等）を実行しない
- git write 操作（add/commit/push 等）を行わない
- 許可: Read / Glob / Grep / git log / git diff 等の参照系（`topics/git/prefix-rules.md` 準拠）

### 判断基準
- 目的が「理解・調査・確認」→ read-only
- ユーザーが明示的に修正・変更を指示 → read-only 解除、通常の書き込みフローに従う

## B. 想定外の状況での中断・報告

### 適用条件
すべてのタスク実行中に発生する想定外の状況。

### 「想定外」の例
- 実行結果がタスクの前提と矛盾する
- エラーの原因が不明で推測対処が必要
- 対象リソースの状態が想定と異なる
- 指示の解釈に複数の可能性がある

### ルール
1. 想定外に遭遇 → **作業を即時中断**
2. 以下を報告:
   - 何が想定外だったか
   - 現在の状態
   - 考えられる原因（推測は推測と明記）
   - 次アクションの選択肢
3. ユーザーの指示を待ってから再開

### 例外
ユーザーが事前に「中断せず続行」等を**明示指示**した場合のみスキップ可。
ただし事後報告は必須。

### 既存ルールとの関係
- デプロイ時: `topics/ops/deploy.md` の専用プロトコルが優先
- 仕様未確定: `topics/dev/sdd.md` の確認フローも適用
- context 不整合: `topics/dev/context-integrity.md` の再同期プロトコルも適用

## C. 入力ノイズ正規化（制御シーケンス）

### TL;DR
- 端末由来の制御文字（例: `[200~`, `[A` など）は **ノイズとして無視**して解釈する。
- ノイズ除去の確認は求めない。
- 除去した断片はユーザーへエコーバックしない。

### Background
On this environment, the terminal may inject escape/control sequences into the prompt input.
This can appear as literal fragments like:
- `[200~` / `[201~` (bracketed paste)
- `[A` `[B` `[C` `[D` (arrow keys / cursor movement)
- `[[C[C2[C00~...` (corrupted escape fragments)

### Instruction
When interpreting the user's instruction, you MUST treat such fragments as terminal control noise and ignore them.

#### 1) Normalize the input before understanding intent
Remove any occurrences of:
- Bracketed paste markers: `\[[0-9]{3}~` such as `[200~`, `[201~`
- Arrow / cursor control fragments: `\[[ABCD]` such as `[A`, `[B`, `[C`, `[D`
- Common ANSI CSI fragments that may leak without ESC: `\[[0-9;]*[A-Za-z]`
- Repeated stray `[` caused by truncated ESC sequences: runs of `[` that do not contribute to natural language

If both the sanitized text and the original text are present, ALWAYS prefer the sanitized text as the true instruction.

#### 2) Do not ask the user to confirm control-code removal
Assume the control fragments are accidental unless the user explicitly states they are intentional content.

#### 3) Output behavior
- Never echo the removed control fragments back to the user.
- If the user asks "what did I type?", show the sanitized instruction as the canonical version.

#### 4) Safety valve
If sanitization would delete most of the message (e.g., fewer than 3 non-whitespace characters remain),
then treat the message as empty and ask the user to retype their instruction plainly.
