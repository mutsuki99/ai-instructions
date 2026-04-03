# designer-prompt.md 改善 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** designer-prompt.md を改修し、AIエージェントが作業文脈に応じて必要な docs/ ファイルだけを選択的に読み込める構造を生成させる。

**Architecture:** designer-prompt.md 内の 4 箇所（分割基準、Read Order 形式、見出しルール、anti-template）を編集する。他のサブエージェントプロンプトや SKILL.md は変更しない。

**Tech Stack:** Markdown（プロンプトテンプレート）

---

### Task 1: ファイル分割基準を作業文脈ベースに変更

**Files:**
- Modify: `skills/generating-project-docs/designer-prompt.md:71-79`

現行のマージルール（71-73行）と分割ルール（75-79行）を、作業文脈ベースの分割基準に置き換える。行数基準は補助ガードレールとして残す。

- [ ] **Step 1: マージルール・分割ルールのセクションを置き換え**

`skills/generating-project-docs/designer-prompt.md` の以下の部分:

```markdown
    ### マージルール

    2 つの独立 doc がそれぞれ 150 行未満の見込みなら、1 ファイルに統合する。
    統合後のファイル名は主要トピックから命名する。

    ### 分割ルール

    1 ファイルが 500 行を超える見込みなら、モジュール境界で分割する。
    例: `docs/deployment/` に `ansible.md` と `systemd.md`
```

を以下に置き換える:

```markdown
    ### ファイル分割基準

    主軸は **作業文脈**。「AI エージェントが別々の作業で読むか」で判断する。

    - 同じ作業中にセットで必要な情報 → 同一ファイル
    - 異なるタイミング・異なる目的で参照される情報 → 別ファイル

    例: デプロイ手順とモニタリング設定は別の作業文脈 → 別ファイル。

    補助ガードレール (量的基準):
    - 150 行未満の 2 ファイルが同一作業文脈なら統合を検討
    - 500 行超のファイルはモジュール境界で分割を検討
```

- [ ] **Step 2: 変更を確認**

Run: `grep -n '作業文脈' skills/generating-project-docs/designer-prompt.md`
Expected: 該当行が表示される

- [ ] **Step 3: check-all.sh を実行**

Run: `cd ~/.ai-instructions/.claude/worktrees/agitated-snyder && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/designer-prompt.md
git commit -m "refactor(docs-skill): ファイル分割基準を作業文脈ベースに変更"
```

---

### Task 2: AGENTS.md Read Order を作業シナリオマップ形式に変更

**Files:**
- Modify: `skills/generating-project-docs/designer-prompt.md:45-69`

用途ベース導線の説明を、具体的な「作業シナリオ → 読むファイル」テーブル形式に変更する。

- [ ] **Step 1: AGENTS.md インデックス方針の読み取り順序部分を更新**

`skills/generating-project-docs/designer-prompt.md` の以下の部分:

```markdown
    - 読み取り順序: ~5-10 行 (用途ベース導線。「何をするとき」+「どこを見る」の形式)
```

を以下に置き換える:

```markdown
    - 読み取り順序: ~5-10 行 (作業シナリオマップ。下記テーブル形式を使用)
```

- [ ] **Step 2: 用途ベース導線の例示を作業シナリオマップに変更**

同ファイル内の以下の部分:

```markdown
    用途ベース導線 vs 網羅的ファイルリスト:
    - OK: 「デプロイ手順の詳細は docs/deployment.md を参照」(用途 + 参照先)
    - NG: 「docs/deployment.md -- デプロイ手順」の羅列 (ファイル一覧 + 説明)
```

を以下に置き換える:

```markdown
    読み取り順序はテーブル形式で作業シナリオと参照先を対応付ける:

    ```
    | やりたいこと | 読むファイル |
    |---|---|
    | ロジックを変更したい | docs/architecture.md |
    | デプロイしたい | docs/deployment.md |
    ```

    NG: ファイルパスの羅列 (「docs/deployment.md -- デプロイ手順」)
```

- [ ] **Step 3: 出力フォーマットの読み取り順序備考も更新**

同ファイルの出力フォーマット内テーブル:

```markdown
    | 読み取り順序 | ~X 行 | 用途ベース導線 |
```

を以下に置き換える:

```markdown
    | 読み取り順序 | ~X 行 | 作業シナリオマップ (テーブル形式) |
```

- [ ] **Step 4: 変更を確認**

Run: `grep -n '作業シナリオマップ' skills/generating-project-docs/designer-prompt.md`
Expected: 3 箇所がヒット

- [ ] **Step 5: check-all.sh を実行**

Run: `cd ~/.ai-instructions/.claude/worktrees/agitated-snyder && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 6: コミット**

```bash
git add skills/generating-project-docs/designer-prompt.md
git commit -m "refactor(docs-skill): Read Order を作業シナリオマップ形式に変更"
```

---

### Task 3: 見出しルールを追加

**Files:**
- Modify: `skills/generating-project-docs/designer-prompt.md:82-86` 付近（名前の具体性セクションの前）

docs/*.md 内のセクション構造に最小限の見出しルールを追加する。

- [ ] **Step 1: 名前の具体性セクションの直前に見出しルールを挿入**

`skills/generating-project-docs/designer-prompt.md` の以下の行の直前:

```markdown
    ### 名前の具体性
```

に以下を挿入する:

```markdown
    ### 見出しルール (docs/*.md)

    パターンを強制しない。最小限の制約のみ:
    - H2 は 3-5 個以内 (適切にファイル分割されていれば自然に収まる)
    - H3 は必要時のみ。フラットな箇条書きで済むなら使わない

```

- [ ] **Step 2: 変更を確認**

Run: `grep -n '見出しルール' skills/generating-project-docs/designer-prompt.md`
Expected: 該当行が表示される

- [ ] **Step 3: check-all.sh を実行**

Run: `cd ~/.ai-instructions/.claude/worktrees/agitated-snyder && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/designer-prompt.md
git commit -m "feat(docs-skill): docs/*.md 向け見出しルールを追加"
```

---

### Task 4: Anti-template 原則に削除テストを追加

**Files:**
- Modify: `skills/generating-project-docs/designer-prompt.md:29-41` 付近（Anti-Template 原則セクション）

既存の anti-template 原則に「削除テスト」基準を追加する。

- [ ] **Step 1: Anti-Template 原則セクションの末尾に削除テストを追加**

`skills/generating-project-docs/designer-prompt.md` の以下の行:

```markdown
    この問いに答えられないトピックはドキュメント化しない。
```

の直後に以下を追加する:

```markdown

    **削除テスト**: 設計した各セクションについて
    「このセクションを消したら、エージェントは作業に失敗するか」を問う。
    答えが No なら、そのセクションは不要。
    「あると便利」ではなく「ないと作業できない」情報だけを残すこと。
```

- [ ] **Step 2: 変更を確認**

Run: `grep -n '削除テスト' skills/generating-project-docs/designer-prompt.md`
Expected: 該当行が表示される

- [ ] **Step 3: check-all.sh を実行**

Run: `cd ~/.ai-instructions/.claude/worktrees/agitated-snyder && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/designer-prompt.md
git commit -m "feat(docs-skill): anti-template 原則に削除テストを追加"
```

---

### Task 5: 最終確認

**Files:**
- Read: `skills/generating-project-docs/designer-prompt.md`（全体を通読）

- [ ] **Step 1: 全体を通読し整合性を確認**

`skills/generating-project-docs/designer-prompt.md` を全文読み、以下を確認:
- 作業文脈ベースの分割基準と作業シナリオマップが整合しているか
- 見出しルールが他のセクションと矛盾していないか
- 削除テストが既存の anti-template 原則と自然につながっているか
- 出力フォーマットのテンプレートが新ルールと矛盾していないか

- [ ] **Step 2: check-all.sh を最終実行**

Run: `cd ~/.ai-instructions/.claude/worktrees/agitated-snyder && bash scripts/check-all.sh`
Expected: エラーなし
