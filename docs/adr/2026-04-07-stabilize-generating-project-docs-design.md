# generating-project-docs 品質安定化 設計書

## 背景

`skills/generating-project-docs/` で生成されるドキュメントの品質がエージェント・実行ごとにバラつく。
同一コードベース (example-project) に対し:

- Claude Code: docs/ = `deployment.md` 1 ファイルのみ。AGENTS.md 52 行で簡潔だが docs/ が薄い
- Codex: docs/ = `architecture.md` + `configuration.md` + `operations.md` の 3 ファイル。AGENTS.md 87 行でやや冗長

**根本原因**: designer-prompt.md が docs/ の構成を完全に自由裁量で決めるため、「何を書くか」のスコーピングが実行ごとにバラつく。

**品質目標**: Codex 出力 (作業文脈別に分割された docs/ 3 ファイル構成) が理想に近い水準。

## 採用アプローチ

**A. 候補リスト + investigator 提案方式**

あらかじめ定義した docs/ 候補カテゴリに対し、investigator がコードベースの実態を見て「該当/非該当」と理解コストを判定する。designer はこの判定結果を入力として構成を決定する。

不採用案:
- B. 最小必須ファイル固定方式: テンプレート化リスクが高く、プロジェクトに合わない構成が強制される
- C. スコアリング方式: LLM による数値計算は不安定でデバッグが困難

## 改善スコープ

docs/ の安定化に加え、AGENTS.md の品質も含めた全体的な改善。
Claude Code / Codex 両方での安定した出力を目指す。

README.md については今回の直接的な変更対象外とする。investigator の調査レポート品質が上がることで、writer が受け取る入力が改善され、README.md の品質も間接的に向上する見込み。

---

## 1. docs/ 候補カテゴリの定義

investigator に渡す 5 つの候補カテゴリを定義する。
各カテゴリは「何を書くか」ではなく「どの作業文脈に対応するか」で分類する。

| カテゴリ ID | 作業文脈 | 典型的なファイル名例 | 採用の判断基準 |
|---|---|---|---|
| `architecture` | ロジック変更・バグ調査 | `architecture.md`, `data-flow.md` | エントリポイントから処理完了まで 3+ モジュールを跨ぐ |
| `operations` | デプロイ・運用・障害対応 | `operations.md`, `deployment.md` | CI/CD, デプロイ設定, systemd/cron 等の運用構成がある |
| `configuration` | 設定変更・環境追加 | `configuration.md`, `env-variables.md` | 設定ファイルが 2+ 形式、または環境別パラメータが 10+ |
| `testing` | テスト追加・修正 | `testing.md`, `test-strategy.md` | テスト固有の前提条件 (fixture, mock, 特殊セットアップ) がコード直読みでは分かりにくい |
| `integration` | 外部連携の変更 | `api-integration.md`, `webhook-flow.md` | 外部 API / メッセージキュー等、プロジェクト外との境界が複雑 |

ルール:

- カテゴリは 5 つ固定。investigator は各カテゴリについて「該当/非該当」と根拠を判定する
- ファイル名はカテゴリ名に縛られない。designer がプロジェクト固有の具体的な名前を付ける
- 「非該当」の判断にもエビデンスが必要
- 候補リストにないトピックを designer が追加することは許可する (削除テスト + エビデンス要件は同じ)

## 2. 理解コスト判定の導入

### 問題

現在の削除テストは「コード規模 (ファイル数・行数)」のみで判定する。
しかし量 ≠ 理解コストであり、300 行でも分散・間接的・暗黙知が多ければドキュメント化の価値がある。

### 理解コストの 3 要因

| 要因 | 観察可能な指標 | 例 (example-project) |
|---|---|---|
| 分散度 | 理解に必要なファイルが 2+ ディレクトリに跨がるか | handler → model → config → ansible template |
| 間接性 | エントリポイントから実処理まで何段の委譲があるか | systemd → shell → handler → LogUploader → boto3 |
| 暗黙知 | コードに書かれていない前提知識が必要か | 「config.yml は Ansible が生成する」「CloudWatch Log Group は事前作成必須」 |

### 削除テストの拡張 (2 段階 → 3 段階)

変更前:

1. 消したらエージェントが失敗するか → Yes → ドキュメント化
2. No → コード規模で判定 → 中量以上 → ドキュメント化 / 少量 → コードポインタ

変更後:

1. 消したらエージェントが失敗するか → Yes → ドキュメント化
2. No → 理解コスト判定を参照 → 分散度/間接性/暗黙知のいずれか「高」→ ドキュメント化
3. すべて「低」→ コード規模で判定 → 中量以上 → ドキュメント化 / 少量 → コードポインタ

## 3. investigator-prompt.md の変更

### 出力フォーマットの追加セクション

調査レポートの末尾 (Complexity Assessment の後) に `Docs Candidate Assessment` セクションを追加する。

```markdown
## Docs Candidate Assessment

以下の候補カテゴリについて、調査結果に基づき判定する。

### architecture
- 該当: [yes / no]
- 理解コスト:
  - 分散度: [低/高] -- (根拠)
  - 間接性: [低/高] -- (根拠)
  - 暗黙知: [低/高] -- (根拠)
- 関連ファイル: (パス一覧)
- 推定規模: ~N files, ~M lines
- 判定理由: (1-2 文)

### operations
(同構造)

### configuration
(同構造)

### testing
(同構造)

### integration
(同構造)
```

- 理解コスト判定は「該当: yes」の場合のみ記載
- 「該当: no」の場合も判定理由は必須

### 既存セクションの統合・廃止

- `Complexity Assessment` 内の `Dedicated docs candidates` と `Source size hints` → `Docs Candidate Assessment` に統合して廃止
- `Complexity Assessment` の `Scope` と `Rationale` は維持

## 4. designer-prompt.md の変更

### 4-1. 候補カテゴリの参照ルール追加

設計ルールに以下を追加:

```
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

### 4-2. 削除テストの拡張

既存の 2 段階削除テストを、本設計書セクション 2 の 3 段階に置き換える。

## 5. writer-prompt.md の変更

### 5-1. AGENTS.md セクション別判定ガイドの追加

AGENTS.md 固有ルール内に、セクション別の「書く/書かない」判定ガイドを追加する。

```
### セクション別の判定ガイド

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

AGENTS.md の文章量判断は designer (行数予算の枠) + writer (判定ガイドによる密度制御) の 2 層で行い、reviewer が「書くべきでないもの」の混入を検証する。行数予算テーブルは残すが、判定ガイドが優先。

### 5-2. docs/*.md の読者の作業文脈

docs/*.md 共通ルールに以下を追加:

```
### 読者の作業文脈

各 docs/ ファイルは特定の作業文脈 (ロジック変更、デプロイ、設定変更 等) を想定して書く。
冒頭の目的文にはそのファイルが「どの作業をする人が読むか」を明示する。

OK: 「Ansible を使った example-project のデプロイ手順と環境別構成を記述する。」
NG: 「デプロイについて説明します。」
```

## 6. reviewer-prompt.md の変更

### 6-1. AGENTS.md 密度の検証項目追加

「5. トークン効率」セクションに追加:

```
- [ ] AGENTS.md の「ルール」セクションの各項目が
      「違反時に CI 失敗/レビュー差し戻し/本番障害のいずれかが起きる」レベルか
- [ ] AGENTS.md の「注意事項」セクションの各項目が
      コード内コメントでは説明されていない暗黙知か
```

### 6-2. 候補カテゴリとの整合性チェック追加

「3. 構造準拠」セクションに追加:

```
- [ ] investigator の Docs Candidate Assessment で「該当: yes」のカテゴリが
      docs/ としてカバーされているか (スキップされた場合は designer の判定理由が妥当か)
```

## 7. 変更しないファイル

- **SKILL.md**: オーケストレーションのフロー自体は変更不要。サブエージェントプロンプトの変更のみで実現する
- **候補カテゴリの定義場所**: 各プロンプトに直接埋め込む。別ファイルに分離する規模ではない

## 変更ファイル一覧

| ファイル | 変更内容 |
|---|---|
| `skills/generating-project-docs/investigator-prompt.md` | Docs Candidate Assessment セクション追加、Source size hints / Dedicated docs candidates 統合廃止 |
| `skills/generating-project-docs/designer-prompt.md` | 候補カテゴリ参照ルール追加、削除テスト 3 段階化 |
| `skills/generating-project-docs/writer-prompt.md` | AGENTS.md セクション別判定ガイド追加、docs/ 読者の作業文脈追加 |
| `skills/generating-project-docs/reviewer-prompt.md` | AGENTS.md 密度検証項目追加、候補カテゴリ整合性チェック追加 |

## テスト計画

`~/projects/<org>/example-project` の main ブランチからワークツリーを作成し、改善後のスキルで docs を生成して以下を確認:

1. investigator が 5 候補カテゴリの該当/非該当を判定し、理解コストを出力すること
2. designer が判定結果をベースに docs/ 構成を決定すること
3. docs/ が作業文脈別に分割された構成 (Codex 出力相当) になること
4. AGENTS.md に「書くべきでない情報」が混入していないこと
5. reviewer が新しいチェック項目を検証すること
