# generating-project-docs 品質安定化 実装プラン

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** docs/ 構成の安定化と AGENTS.md の密度制御により、generating-project-docs スキルの出力品質を安定させる

**Architecture:** 4 つのサブエージェントプロンプト (investigator / designer / writer / reviewer) を改修する。SKILL.md (オーケストレーション) は変更しない。investigator に候補カテゴリ判定を追加し、designer がその結果をベースに設計する流れにすることで、実行ごとのバラつきを抑える。

**Tech Stack:** Markdown prompt templates (コード変更なし)

**Spec:** `docs/superpowers/specs/2026-04-07-stabilize-generating-project-docs-design.md`

---

### Task 1: investigator-prompt.md — Docs Candidate Assessment セクション追加

**Files:**
- Modify: `skills/generating-project-docs/investigator-prompt.md:103-108`

- [ ] **Step 1: Complexity Assessment セクションの書き換え**

`Complexity Assessment` セクション内の `Dedicated docs candidates` と `Source size hints` を削除し、代わりに独立した `Docs Candidate Assessment` セクションを追加する。`Scope` と `Rationale` は維持する。

現在の内容 (L103-108):

```markdown
    ## Complexity Assessment
    - Scope: small / medium / large
    - Rationale: (判定根拠)
    - Dedicated docs candidates: (独立ドキュメントが必要そうなトピックと根拠)
    - Source size hints: (docs candidate ごとの関連ファイル数と概算合計行数)
      - (トピック名): ~N files, ~M lines total
```

以下に置き換える:

```markdown
    ## Complexity Assessment
    - Scope: small / medium / large
    - Rationale: (判定根拠)

    ## Docs Candidate Assessment

    以下の 5 候補カテゴリについて、調査結果に基づき該当/非該当を判定する。
    各カテゴリは「何を書くか」ではなく「どの作業文脈に対応するか」で定義されている。

    | カテゴリ ID | 作業文脈 | 採用の判断基準 |
    |---|---|---|
    | architecture | ロジック変更・バグ調査 | エントリポイントから処理完了まで 3+ モジュールを跨ぐ |
    | operations | デプロイ・運用・障害対応 | CI/CD, デプロイ設定, systemd/cron 等の運用構成がある |
    | configuration | 設定変更・環境追加 | 設定ファイルが 2+ 形式、または環境別パラメータが 10+ |
    | testing | テスト追加・修正 | テスト固有の前提条件がコード直読みでは分かりにくい |
    | integration | 外部連携の変更 | 外部 API / メッセージキュー等、プロジェクト外との境界が複雑 |

    各カテゴリを以下のフォーマットで出力する。

    ### architecture
    - 該当: [yes / no]
    - 理解コスト (該当 yes の場合のみ):
      - 分散度: [低/高] -- (理解に必要なファイルが 2+ ディレクトリに跨がるか)
      - 間接性: [低/高] -- (エントリポイントから実処理まで何段の委譲があるか)
      - 暗黙知: [低/高] -- (コードに書かれていない前提知識が必要か)
    - 関連ファイル: (パス一覧)
    - 推定規模: ~N files, ~M lines
    - 判定理由: (1-2 文。非該当の場合も必須)

    ### operations
    (同構造)

    ### configuration
    (同構造)

    ### testing
    (同構造)

    ### integration
    (同構造)
```

- [ ] **Step 2: 差分を目視確認**

Run: `git diff skills/generating-project-docs/investigator-prompt.md`

確認ポイント:
- `Scope` と `Rationale` が維持されていること
- `Dedicated docs candidates` と `Source size hints` が削除されていること
- `Docs Candidate Assessment` が 5 カテゴリ分あること
- 理解コストの 3 要因 (分散度/間接性/暗黙知) が含まれていること

- [ ] **Step 3: コミット**

```bash
git add skills/generating-project-docs/investigator-prompt.md
git commit -m "feat(docs-skill): investigator に Docs Candidate Assessment を追加

5 候補カテゴリ (architecture/operations/configuration/testing/integration) の
該当判定と理解コスト判定 (分散度/間接性/暗黙知) を出力フォーマットに追加。
Source size hints / Dedicated docs candidates は統合して廃止。"
```

---

### Task 2: designer-prompt.md — 削除テスト 3 段階化 + 候補カテゴリ参照ルール

**Files:**
- Modify: `skills/generating-project-docs/designer-prompt.md:37-51` (削除テスト)
- Modify: `skills/generating-project-docs/designer-prompt.md:53-57` (エビデンス要件の後に追加)

- [ ] **Step 1: 削除テストを 3 段階に拡張**

現在の内容 (L37-51):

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

以下に置き換える:

```markdown
    **削除テスト**: 設計した各セクションについて以下を順に問う:

    1.「このセクションを消したら、エージェントは作業に失敗するか」
       → Yes → ドキュメント化 (docs/ に配置)

    2. No の場合、調査レポートの Docs Candidate Assessment の理解コスト判定を参照:
       - 分散度/間接性/暗黙知のいずれかが「高」→ ドキュメント化 (docs/ に配置)
         (コード直読みの理解コストが高いため、ドキュメントが効率的な理解ゲートとして機能する)

    3. すべて「低」の場合、対象コードの規模を確認:
       - 少量 (1-2 ファイル, 合計 ~300 行以下) → コードポインタのみ
         (AGENTS.md の読み取り順序にソースファイルへの直接ポインタを 1 行残す)
       - 中量以上 (3+ ファイル or 合計 ~300 行超) → ドキュメント化 (docs/ に配置)
         (コード直読みの探索コストがドキュメント作成コストを上回るため)

    判定結果は 3 パターン:
    - ドキュメント化: ステップ 1 Yes、ステップ 2 理解コスト高、またはステップ 3 中量以上
    - コードポインタ: ステップ 3 少量
    - 完全省略: ステップ 3 少量 + ファイル名から用途が自明 (例: Makefile, Dockerfile)
```

- [ ] **Step 2: 候補カテゴリ参照ルールを追加**

エビデンス要件セクション (L53-57) の直前に、以下のセクションを挿入する:

```markdown
    ### Docs Candidate Assessment の活用

    investigator の Docs Candidate Assessment を設計の起点とする。

    - 「該当: yes」のカテゴリ → 原則ドキュメント化する。
      ただし削除テストを通過しなければスキップ可能 (理由を明記)
    - 「該当: no」のカテゴリ → 原則スキップ。
      ただし designer が別の根拠で必要と判断した場合は追加可能 (エビデンス要件は同じ)
    - 候補リストにないトピック → 従来通り designer の裁量で追加可能

    ファイル名は候補カテゴリ名に縛られない。
    プロジェクト固有の具体的な名前を付けること。
```

- [ ] **Step 3: 差分を目視確認**

Run: `git diff skills/generating-project-docs/designer-prompt.md`

確認ポイント:
- 削除テストが 3 段階 (エージェント失敗 → 理解コスト → コード規模) になっていること
- `Source size hints` への参照が `Docs Candidate Assessment` に変わっていること
- `Docs Candidate Assessment の活用` セクションがエビデンス要件の前にあること
- 既存の Anti-Template 原則、エビデンス要件、AGENTS.md インデックス方針等が変わっていないこと

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/designer-prompt.md
git commit -m "feat(docs-skill): designer に候補カテゴリ参照ルールと 3 段階削除テストを追加

Docs Candidate Assessment を設計の起点とする参照ルールを追加。
削除テストに理解コスト判定 (分散度/間接性/暗黙知) のステップを挿入し 3 段階化。"
```

---

### Task 3: writer-prompt.md — AGENTS.md 判定ガイド + docs/ 作業文脈

**Files:**
- Modify: `skills/generating-project-docs/writer-prompt.md:63-75` (AGENTS.md 固有ルール内)
- Modify: `skills/generating-project-docs/writer-prompt.md:119-126` (docs/*.md 共通ルール内)

- [ ] **Step 1: AGENTS.md セクション別判定ガイドを追加**

AGENTS.md 固有ルールの「制約:」行 (L63) の直前に以下を挿入する:

```markdown
    セクション別の判定ガイド (行数予算より優先):

    読み取り順序:
    - 書く: 作業シナリオ → 参照先 (docs/ or ソースファイル) の対応
    - 書かない: ファイル一覧の羅列、docs/ の網羅的インデックス

    目的:
    - 書く: プロジェクトが何であるかの最小限の説明 (1-2 文)
    - 書かない: 技術的詳細、アーキテクチャの説明

    ルール:
    - 書く: 違反すると CI 失敗・レビュー差し戻し・本番障害が起きる規約
    - 書かない: 「推奨」レベルのプラクティス、コードから読み取れるコーディングスタイル

    コマンド:
    - 書く: ビルド・テスト・リント・デプロイの実行コマンド
    - 書かない: 標準的な git コマンド、エディタの操作

    注意事項:
    - 書く: コードを読んでも気づきにくい落とし穴、暗黙の前提条件
    - 書かない: コードのコメントで既に説明されている注意点
```

- [ ] **Step 2: docs/*.md 共通ルールに読者の作業文脈を追加**

`### docs/*.md 共通ルール` セクション (L119) の冒頭項目「冒頭に目的を 1 文で書く」(L121) の直後に以下を挿入する:

```markdown
    - 冒頭の目的文にはそのファイルが「どの作業をする人が読むか」を明示する
      OK: 「Ansible を使った example-project のデプロイ手順と環境別構成を記述する。」
      NG: 「デプロイについて説明します。」
```

- [ ] **Step 3: 差分を目視確認**

Run: `git diff skills/generating-project-docs/writer-prompt.md`

確認ポイント:
- セクション別判定ガイドが AGENTS.md 構成テンプレートと「制約:」の間にあること
- 各セクション (読み取り順序/目的/ルール/コマンド/注意事項) に「書く/書かない」の対があること
- 読者の作業文脈が OK/NG 例付きで追加されていること
- 既存の CLAUDE.md / README.md / Extend モード等のルールが変わっていないこと

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/writer-prompt.md
git commit -m "feat(docs-skill): writer に AGENTS.md 判定ガイドと docs/ 作業文脈ルールを追加

AGENTS.md の各セクションに「書く/書かない」の判定ガイドを追加し密度を制御。
docs/*.md の冒頭目的文に読者の作業文脈の明示を求めるルールを追加。"
```

---

### Task 4: reviewer-prompt.md — 検証項目追加

**Files:**
- Modify: `skills/generating-project-docs/reviewer-prompt.md:40-45` (構造準拠)
- Modify: `skills/generating-project-docs/reviewer-prompt.md:54-68` (トークン効率)

- [ ] **Step 1: 構造準拠にカテゴリ整合性チェックを追加**

「3. 構造準拠」セクション (L40-45) の最後の項目の後に以下を追加する:

```markdown
    - [ ] investigator の Docs Candidate Assessment で「該当: yes」のカテゴリが
          docs/ としてカバーされているか (スキップされた場合は designer の判定理由が妥当か)
```

- [ ] **Step 2: トークン効率に AGENTS.md 密度検証を追加**

「5. トークン効率」セクション (L54-68) の最後の項目の後に以下を追加する:

```markdown
    - [ ] AGENTS.md の「ルール」セクションの各項目が
          「違反時に CI 失敗/レビュー差し戻し/本番障害のいずれかが起きる」レベルか
    - [ ] AGENTS.md の「注意事項」セクションの各項目が
          コード内コメントでは説明されていない暗黙知か
```

- [ ] **Step 3: 差分を目視確認**

Run: `git diff skills/generating-project-docs/reviewer-prompt.md`

確認ポイント:
- 構造準拠に 1 項目追加されていること
- トークン効率に 2 項目追加されていること
- 既存のチェック項目が変わっていないこと
- 判定基準セクションが変わっていないこと

- [ ] **Step 4: コミット**

```bash
git add skills/generating-project-docs/reviewer-prompt.md
git commit -m "feat(docs-skill): reviewer に候補カテゴリ整合性と AGENTS.md 密度の検証を追加

構造準拠チェックに Docs Candidate Assessment との整合性検証を追加。
トークン効率チェックに AGENTS.md ルール/注意事項セクションの密度検証を追加。"
```

---

### Task 5: 統合テスト — example-project で docs 生成

**Files:**
- テスト対象: `~/projects/<org>/example-project` (main ブランチからワークツリー作成)

- [ ] **Step 1: テスト用ワークツリーを作成**

```bash
cd ~/projects/<org>/example-project
git worktree add .claude/worktrees/test-docs-quality main
```

- [ ] **Step 2: generating-project-docs スキルを実行**

テスト用ワークツリーのルートに対し、generating-project-docs スキルを generate モードで実行する。

確認ポイント (5 項目):

1. **investigator 出力**: 5 候補カテゴリ (architecture/operations/configuration/testing/integration) の該当/非該当が判定され、理解コスト (分散度/間接性/暗黙知) が出力されること
2. **designer 出力**: investigator の判定結果をベースに docs/ 構成が決定されていること。少なくとも architecture と operations が「該当: yes」→ ドキュメント化されること
3. **docs/ 構成**: 作業文脈別に分割された複数ファイル (Codex 出力の 3 ファイル相当) が生成されること
4. **AGENTS.md 品質**: 「書くべきでない情報」(ファイル一覧、アーキテクチャ詳細、推奨レベルの規約等) が混入していないこと。120 行目安に収まること
5. **reviewer 出力**: 新しいチェック項目 (候補カテゴリ整合性、AGENTS.md 密度) が検証されていること

- [ ] **Step 3: テスト結果をもとに問題があれば修正**

問題があった場合は該当する prompt ファイルを修正してリトライする。

- [ ] **Step 4: テスト用ワークツリーを削除**

```bash
cd ~/projects/<org>/example-project
git worktree remove .claude/worktrees/test-docs-quality
```
