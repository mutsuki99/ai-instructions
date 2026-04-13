# 削除テストへのコード規模チェック統合 設計

## 背景

先行改善で designer-prompt に「削除テスト」と「コードポインタ」を追加した。
しかし現行フローでは、コードポインタで指される対象が大規模（数百行・複数ファイル）な場合、
ポインタだけでは不十分で「ドキュメントを書いた方がエージェントの作業効率が高い」ケースをカバーできない。

## 目的

削除テストにコード規模チェックを統合し、「ドキュメント化 / コードポインタ / 完全省略」を 1 回の判定で確定させる。

## 変更対象

- `skills/generating-project-docs/investigator-prompt.md` — Source size hints の追加
- `skills/generating-project-docs/designer-prompt.md` — 削除テスト + コードポインタの統合判定

## 設計

### 1. investigator-prompt.md: Source size hints の追加

Complexity Assessment セクションに、トピックごとの関連ファイル数と概算行数を追加する。

現行:
```markdown
## Complexity Assessment
- Scope: small / medium / large
- Rationale: (判定根拠)
- Dedicated docs candidates: (独立ドキュメントが必要そうなトピックと根拠)
```

変更後:
```markdown
## Complexity Assessment
- Scope: small / medium / large
- Rationale: (判定根拠)
- Dedicated docs candidates: (独立ドキュメントが必要そうなトピックと根拠)
- Source size hints:
  - (トピック名): ~N files, ~M lines total
  - ...
```

investigator はファイルを読む過程で行数を確認済みのため、追加コストはほぼゼロ。

### 2. designer-prompt.md: 統合判定フロー

現行の「削除テスト」と「コードポインタ」の 2 ブロックを、以下の統合判定に置き換える。

```
**削除テスト**: 設計した各セクションについて以下を順に問う:

1.「このセクションを消したら、エージェントは作業に失敗するか」
   → Yes → ドキュメント化 (docs/ に配置)

2. No の場合、調査レポートの Source size hints を参照し対象コードの規模を確認:
   - 少量 (1-2 ファイル, 合計 ~300 行以下) → コードポインタのみ
     (AGENTS.md の読み取り順序にソースファイルへの直接ポインタを 1 行残す)
   - 中量以上 (3+ ファイル or 合計 ~300 行超) → ドキュメント化 (docs/ に配置)
     (コード直読みの探索コストがドキュメント作成コストを上回るため)
```

### 閾値の根拠

- **300 行**: AI エージェントが 1 ファイルとしてコンテキストに入れて即座に理解できる上限の目安
- **3 ファイル**: 探索のジャンプコスト（ファイル間移動・依存追跡）が発生する閾値

### 判定結果の 3 パターン

| 判定 | 条件 | 出力 |
|------|------|------|
| ドキュメント化 | 削除テスト Yes、または No + 中量以上 | docs/*.md を作成 |
| コードポインタ | 削除テスト No + 少量 | AGENTS.md Read Order に 1 行 |
| 完全省略 | 削除テスト No + 少量 + ファイル名から用途が自明 (例: `Makefile`, `Dockerfile`) | 何も残さない |

## 変更しないこと

- SKILL.md のフェーズ構成
- writer-prompt.md / reviewer-prompt.md
- 既存の「ファイル分割基準」「見出しルール」「エビデンス要件」等のルール
