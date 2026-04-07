# generating-project-docs スキル改修 実装計画

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Claude Code / Codex の出力比較評価で検出された 3 つの問題 (手書きルール消失・ルール粒度制御不足・行数基準不適合) を解消する

**Architecture:** generating-project-docs スキルの 5 ファイル (SKILL.md, investigator-prompt.md, designer-prompt.md, writer-prompt.md, reviewer-prompt.md) に対し、3 インクリメントで段階的に改修する。各インクリメントは独立して完結する。

**Tech Stack:** Markdown (スキル定義ファイル), shell (検証用 check-all.sh)

---

## Task 1: SKILL.md に破棄確認ゲートを追加

**Files:**
- Modify: `skills/generating-project-docs/SKILL.md:46-50`

- [ ] **Step 1: 破棄確認ゲートを挿入**

`SKILL.md` の 47 行目 `モード確定後、ユーザーに報告して承認を得てからフェーズ 1 に進む。` の直後に以下を追加する:

```markdown
**破棄確認ゲート (generate モード + 既存 AGENTS.md がある場合のみ)**:

モード確定で「破棄→再作成」が選択された場合、Phase 1 に進む前に以下を実行する。

1. 既存 AGENTS.md から「人間が書いたと推定されるルール・制約」を抽出して一覧表示する
   - 判定基準: コードベースの事実記述ではなく、開発プロセスや禁止事項を定めている記述
   - 例: 「実装変更時はテスト変更を最小限にする」「コミットメッセージは日本語」
2. ユーザーに提示:
   「以下のルールは新しい AGENTS.md には引き継がれません。
    引き継がずに破棄してよいですか？」
   - A: 破棄する (generate モード続行)
   - B: 引き継ぐ (extend モードに切り替え)
3. A の場合: リネーム後のバックアップファイル先頭に経緯コメントを挿入してから Phase 1 に進む
```

- [ ] **Step 2: バックアップ経緯記録の手順を追加**

同ファイルの `**破棄 (discard) → generate モード**:` セクション (49-50 行目) を以下に置き換える:

```markdown
**破棄 (discard) → generate モード**: 旧 AGENTS.md をリネーム後、generate モードで進行する。
旧ファイルの内容はサブエージェントに一切渡さない。コードベースのみを根拠とする。
リネーム後のバックアップファイル先頭には以下の経緯コメントを挿入する:

```html
<!-- このファイルは YYYY-MM-DD にユーザー指示により引き継がずバックアップされました。
     生成モード: generate (破棄→再作成)
     新しい AGENTS.md はコードベースのみを根拠に再作成されています。 -->
```
```

- [ ] **Step 3: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし (WARNING は許容)

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/SKILL.md
git commit -m "fix(skill): generate モードに破棄確認ゲートとバックアップ経緯記録を追加

手書きルールの意図せぬ消失を防ぐため、破棄前にユーザーへルール一覧を提示し
最終確認を取るゲートを挿入する。バックアップファイルには経緯コメントを残す。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 1a, 1b"
```

---

## Task 2: investigator-prompt.md に手書きルール抽出ステップを追加

**Files:**
- Modify: `skills/generating-project-docs/investigator-prompt.md:33` (調査手順)
- Modify: `skills/generating-project-docs/investigator-prompt.md:93-96` (出力フォーマット)

- [ ] **Step 1: 調査手順にステップ 8 を追加**

`investigator-prompt.md` の調査手順 (33 行目 `8. テスト構造を確認` の後) に以下を追加する:

```markdown
    9. 既存 AGENTS.md がある場合、「人間が書いたルール・制約」を特定する
       - 判定基準: コードベースの事実記述ではなく、開発プロセスや禁止事項を定めている記述
       - 例: 「実装変更時はテスト変更を最小限にする」「コミットメッセージは日本語」
       - generate モード (破棄→再作成) であっても、破棄確認ゲートに使用するため抽出する
```

- [ ] **Step 2: 出力フォーマットの Existing Documentation セクションを拡充**

`investigator-prompt.md` の `## Existing Documentation` セクション (93-96 行目) を以下に置き換える:

```markdown
    ## Existing Documentation
    - Files: (見つかったドキュメントファイル一覧)
    - Coverage: (何がカバーされていて、何が欠けているか)
    - Quality: (正確性、最新性、完全性の評価)
    - Hand-written rules (AGENTS.md): (人間が定めた開発プロセスルール・禁止事項の一覧。
      コードベースの事実記述ではなく、規約・制約として書かれているもののみ。なければ「なし」)
```

- [ ] **Step 3: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/investigator-prompt.md
git commit -m "fix(skill): investigator に手書きルール抽出ステップを追加

調査レポートに既存 AGENTS.md の手書きルール一覧を含めることで、
破棄確認ゲートでのユーザー提示と、reviewer での処遇検証を可能にする。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 1c"
```

---

## Task 3: reviewer-prompt.md に手書きルール処遇の検証項目を追加

**Files:**
- Modify: `skills/generating-project-docs/reviewer-prompt.md:74-76` (チェックリスト 1d の後)

- [ ] **Step 1: チェックリストに 1e を追加**

`reviewer-prompt.md` の `#### 1d. 残存マーカー` セクション (74-76 行目) の直後に以下を追加する:

```markdown

    #### 1e. 手書きルールの処遇
    - [ ] 調査レポートの Hand-written rules に項目がある場合、以下を確認:
      - generate モード: ユーザーが破棄を承認した旨が確認できるか
        (バックアップファイルに経緯コメントがあるか)
      - extend モード: 手書きルールが新 AGENTS.md にマージされているか
      - refresh モード: 手書きルールが維持されているか
```

- [ ] **Step 2: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/reviewer-prompt.md
git commit -m "fix(skill): reviewer に手書きルール処遇の検証項目を追加

generate/extend/refresh 各モードで手書きルールが適切に処理されたかを
レビューチェックリストで検証する。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 1d"
```

---

## Task 4: writer-prompt.md のルール判定ガイドを強化

**Files:**
- Modify: `skills/generating-project-docs/writer-prompt.md:73-75` (ルール判定ガイド)

- [ ] **Step 1: ルールセクションの判定ガイドを置き換え**

`writer-prompt.md` の 73-75 行目:

```
    ルール:
    - 書く: 違反すると CI 失敗・レビュー差し戻し・本番障害が起きる規約
    - 書かない: 「推奨」レベルのプラクティス、コードから読み取れるコーディングスタイル
```

を以下に置き換える:

```markdown
    ルール:
    - 書く:
      - 違反すると CI 失敗・レビュー差し戻し・本番障害・データ不整合が起きる規約
      - 複数ファイルの同時更新が必要な同期制約
        (例: 設定を変えるとき テンプレート・stg 変数・prd 変数 を同時に変更)
      - 人間が定めた開発プロセスルール (調査レポートの Hand-written rules を反映)
    - 書かない:
      - 特定関数の内部動作 (例: 「already_uploaded() は head_object と比較する」)
      - API/SDK の仕様 (例: 「ClientError の Code は文字列」)
      - コードのコメントで既に説明されている注意点
    - 判定テスト: 各項目の「関数名・変数名を全て消しても意味が通るか」
      YES → ルール向き (抽象的な制約)
      NO → 実装詳細 → 注意事項に 1 行サマリで留めるか docs/ に委譲
```

- [ ] **Step 2: 注意事項の判定ガイドを拡充**

`writer-prompt.md` の 81-83 行目:

```
    注意事項:
    - 書く: コードを読んでも気づきにくい落とし穴、暗黙の前提条件
    - 書かない: コードのコメントで既に説明されている注意点
```

を以下に置き換える:

```markdown
    注意事項:
    - 書く: コードを読んでも気づきにくい落とし穴、暗黙の前提条件
    - 書かない: コード内コメントで既に説明されている注意点
    - ルールから溢れた実装詳細のうち、ハマりやすいものは 1 行サマリで記載可
      (詳細は docs/ へリンク)
```

- [ ] **Step 3: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/writer-prompt.md
git commit -m "fix(skill): AGENTS.md ルール判定ガイドを強化

ルールに書くべき情報と書くべきでない情報の境界を明確化。
「関数名を消しても意味が通るか」テストを追加し、
実装詳細の混入とルール抽出放棄の両方を防ぐ。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 2a, 2b"
```

---

## Task 5: reviewer-prompt.md にルール粒度の検証項目を追加

**Files:**
- Modify: `skills/generating-project-docs/reviewer-prompt.md:115-118` (トークン効率セクション末尾)

- [ ] **Step 1: トークン効率チェックにルール粒度検証を追加**

`reviewer-prompt.md` の 118 行目 (`コード内コメントでは説明されていない暗黙知か`) の直後に以下を追加する:

```markdown
    - [ ] AGENTS.md の「ルール」セクションの各項目に対し
          「関数名・変数名を消しても意味が通るか」テストを適用したか
          NO の項目は「注意事項」への移動または docs/ への委譲を指示する
    - [ ] 調査レポートの Hand-written rules に項目がある場合、
          それらがルールセクションに反映されているか
          (generate モードで破棄承認済みの場合を除く)
```

- [ ] **Step 2: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/reviewer-prompt.md
git commit -m "fix(skill): reviewer にルール粒度と手書きルール反映の検証項目を追加

トークン効率チェックに「関数名テスト」と手書きルール反映確認を追加し、
実装詳細のルール混入およびルール抽出放棄を検出可能にする。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 2c"
```

---

## Task 6: designer-prompt.md の行数ガイドラインを変更

**Files:**
- Modify: `skills/generating-project-docs/designer-prompt.md:120-122` (補助ガードレール)

- [ ] **Step 1: 補助ガードレールの行数基準を変更**

`designer-prompt.md` の 120-122 行目:

```
    補助ガードレール (量的基準):
    - 150 行未満の 2 ファイルが同一作業文脈なら統合を検討
    - 500 行超のファイルはモジュール境界で分割を検討
```

を以下に置き換える:

```markdown
    補助ガードレール (量的基準):
    - 70 行未満の 2 ファイルが同一作業文脈なら統合を検討
    - 300 行超のファイルは作業文脈の異なるセクションで分割を検討
    - designer が推定行数を提案する際、根拠 (対象ソースの量、説明すべき概念数) を付記する
    - 日本語は英語より 1 行あたりの情報密度が高いため、
      英語ドキュメントの半分〜7割の行数で同等の情報量になることを考慮する
```

- [ ] **Step 2: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/designer-prompt.md
git commit -m "fix(skill): docs/ の行数ガードレールを 70-300 行に変更

日本語の情報密度を考慮し、200-500 から 70-300 に緩和。
designer に推定行数の根拠付記を義務付ける。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 3a"
```

---

## Task 7: writer-prompt.md の行数目安と CLAUDE.md テンプレートを変更

**Files:**
- Modify: `skills/generating-project-docs/writer-prompt.md:147` (docs/ 行数目安)
- Modify: `skills/generating-project-docs/writer-prompt.md:109` (CLAUDE.md テンプレート後)

- [ ] **Step 1: docs/ 行数目安を変更**

`writer-prompt.md` の 147 行目:

```
    - 200-500 行を目安とする
```

を以下に置き換える:

```markdown
    - 70-300 行を目安とする。designer の推定行数に従う
    - 70 行未満になる場合、他ファイルとの統合を検討する
    - 300 行を超える場合、作業文脈の異なるセクションでの分割を検討する
```

- [ ] **Step 2: CLAUDE.md テンプレートの出力ルールを明確化**

`writer-prompt.md` の 109 行目 `これ以外の内容は書かない。` を以下に置き換える:

```markdown
    上記 2 行 (ヘッダー行 + @import 行) のみを出力する。ヘッダー行は省略しない。
    これ以外の内容は書かない。
```

- [ ] **Step 3: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/writer-prompt.md
git commit -m "fix(skill): docs/ 行数目安を 70-300 行に変更し CLAUDE.md テンプレートを明確化

日本語の情報密度に合わせて行数範囲を緩和。
CLAUDE.md のヘッダー行省略禁止を明示。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 3b, 3c"
```

---

## Task 8: reviewer-prompt.md の行数判定基準を変更

**Files:**
- Modify: `skills/generating-project-docs/reviewer-prompt.md:87` (構造準拠チェック)

- [ ] **Step 1: docs/ 行数の構造準拠チェックを変更**

`reviewer-prompt.md` の 87 行目:

```
    - [ ] docs/ 内の各ファイルが 200-500 行の範囲内か
```

を以下に置き換える:

```markdown
    - [ ] docs/ 内の各ファイルが designer の推定行数 ±30% 以内か (目安 70-300 行)
```

- [ ] **Step 2: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/reviewer-prompt.md
git commit -m "fix(skill): reviewer の docs/ 行数判定基準を 70-300 行に変更

designer の推定行数 ±30% を基準とし、固定的な 200-500 行判定を廃止。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 3d"
```

---

## Task 9: SKILL.md の Output Conventions を整合

**Files:**
- Modify: `skills/generating-project-docs/SKILL.md:158` (Output Conventions)

- [ ] **Step 1: Output Conventions の docs/ 行数記述を更新**

`SKILL.md` の 158 行目:

```
- **docs/*.md**: 1 ファイル 200-500 行。冒頭に目的を 1 文。相互リンクは相対パス
```

を以下に置き換える:

```markdown
- **docs/*.md**: 1 ファイル 70-300 行目安。冒頭に目的を 1 文。相互リンクは相対パス
```

- [ ] **Step 2: scripts/check-all.sh を実行して構文チェック**

Run: `cd ~/.ai-instructions/.claude/worktrees/sad-einstein && bash scripts/check-all.sh`
Expected: エラーなし

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/SKILL.md
git commit -m "fix(skill): SKILL.md の Output Conventions を 70-300 行に整合

writer/designer/reviewer と同じ行数基準に統一。

refs: docs/2026-04-07-generating-project-docs-improvement-design.md Increment 3"
```
