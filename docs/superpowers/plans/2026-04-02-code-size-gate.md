# 削除テストへのコード規模チェック統合 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 削除テストにコード規模チェックを統合し、「ドキュメント化 / コードポインタ / 完全省略」を 1 回の判定で確定させる。

**Architecture:** investigator-prompt.md に Source size hints を追加し、designer-prompt.md の削除テスト + コードポインタを統合判定フローに置き換える。

**Tech Stack:** Markdown（プロンプトテンプレート）

---

### Task 1: investigator-prompt.md に Source size hints を追加

**Files:**
- Modify: `skills/generating-project-docs/investigator-prompt.md:103-106`

Complexity Assessment セクションにトピックごとの関連ファイル数と概算行数を追加する。

- [ ] **Step 1: Complexity Assessment セクションを更新**

`skills/generating-project-docs/investigator-prompt.md` の以下の部分:

```markdown
    ## Complexity Assessment
    - Scope: small / medium / large
    - Rationale: (判定根拠)
    - Dedicated docs candidates: (独立ドキュメントが必要そうなトピックと根拠)
```

を以下に置き換える:

```markdown
    ## Complexity Assessment
    - Scope: small / medium / large
    - Rationale: (判定根拠)
    - Dedicated docs candidates: (独立ドキュメントが必要そうなトピックと根拠)
    - Source size hints: (docs candidate ごとの関連ファイル数と概算合計行数)
      - (トピック名): ~N files, ~M lines total
```

- [ ] **Step 2: 変更を確認**

Run: `grep -n 'Source size hints' skills/generating-project-docs/investigator-prompt.md`
Expected: 該当行が表示される

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/investigator-prompt.md
git commit -m "feat(docs-skill): investigator に Source size hints を追加"
```

---

### Task 2: designer-prompt.md の削除テスト + コードポインタを統合判定に置き換え

**Files:**
- Modify: `skills/generating-project-docs/designer-prompt.md:37-45`

現行の「削除テスト」ブロック（37-40行）と「コードポインタ」ブロック（42-45行）を、統合判定フローに置き換える。

- [ ] **Step 1: 削除テスト + コードポインタを統合判定に置き換え**

`skills/generating-project-docs/designer-prompt.md` の以下の部分:

```markdown
    **削除テスト**: 設計した各セクションについて
    「このセクションを消したら、エージェントは作業に失敗するか」を問う。
    答えが No なら、そのセクションは不要。
    「あると便利」ではなく「ないと作業できない」情報だけを残すこと。

    **コードポインタ**: 削除テストで不採用にしたトピックでも、
    「どのファイルを読めばわかるか」が自明でない場合は、
    AGENTS.md の読み取り順序にソースファイルへの直接ポインタを 1 行残す。
    ドキュメントは書かないが、探索コストを下げるヒントは残す。
```

を以下に置き換える:

```markdown
    **削除テスト**: 設計した各セクションについて以下を順に問う:

    1.「このセクションを消したら、エージェントは作業に失敗するか」
       → Yes → ドキュメント化 (docs/ に配置)

    2. No の場合、調査レポートの Source size hints を参照し対象コードの規模を確認:
       - 少量 (1-2 ファイル, 合計 ~300 行以下) → コードポインタのみ
         (AGENTS.md の読み取り順序にソースファイルへの直接ポインタを 1 行残す)
       - 中量以上 (3+ ファイル or 合計 ~300 行超) → ドキュメント化 (docs/ に配置)
         (コード直読みの探索コストがドキュメント作成コストを上回るため)

    判定結果は 3 パターン:
    - ドキュメント化: 削除テスト Yes、または No + 中量以上
    - コードポインタ: 削除テスト No + 少量
    - 完全省略: 削除テスト No + 少量 + ファイル名から用途が自明 (例: Makefile, Dockerfile)
```

- [ ] **Step 2: 変更を確認**

Run: `grep -n 'Source size hints' skills/generating-project-docs/designer-prompt.md`
Expected: 該当行が表示される

Run: `grep -n 'コードポインタ' skills/generating-project-docs/designer-prompt.md`
Expected: ヒットしない（旧ブロックが完全に置き換わっている）

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/designer-prompt.md
git commit -m "feat(docs-skill): 削除テストにコード規模チェックを統合"
```

---

### Task 3: 最終確認

**Files:**
- Read: `skills/generating-project-docs/investigator-prompt.md`（Complexity Assessment 周辺）
- Read: `skills/generating-project-docs/designer-prompt.md`（Anti-Template 原則セクション全体）

- [ ] **Step 1: 整合性を確認**

両ファイルを読み、以下を確認:
- investigator の Source size hints が designer の統合判定フローから正しく参照されているか
- designer の統合判定フローに旧「コードポインタ」ブロックの残骸がないか
- 閾値（300行/3ファイル）が一貫しているか
- 「完全省略」の条件が明確か

- [ ] **Step 2: check-all.sh を実行（uv が利用可能な場合のみ）**

Run: `cd ~/.ai-instructions/.claude/worktrees/agitated-snyder && bash scripts/check-all.sh`
Expected: エラーなし（uv 未インストールの場合はスキップ）
