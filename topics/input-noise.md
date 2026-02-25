# Input Normalization / Control Sequence Workaround

## Input Normalization / Control Sequence Workaround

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

---
