# Metrics Schema (Phase 5 内部表現)

Phase 5（Verification & Metrics）でメインエージェントが生成する YAML スキーマの正本。
この YAML は **AI 消費用の内部表現**であり、ユーザーには直接提示しない。
メインはこの YAML を読み取って自然言語の報告を合成する。

## スキーマ

```yaml
meta:
  timestamp: "<ISO8601 with timezone>"      # 例: "2026-04-23T12:00:00+09:00"
  branch: "<current branch name>"
  base: "<resolved-base-sha>"                # Ph.0 で確定した base
  mode: plan_then_execute | propose_only
  outcome: success | failed_rolled_back | failed_manual_intervention

guardrails:
  G1_tree_equivalence: pass | fail           # ツリーハッシュ before/after 一致
  G2_history_health: pass | fail             # 線形履歴 / source_commits 包含
  G3_message_conformance:                    # 警告レベル（fail でも outcome には影響しない）
    total_commits: <N>
    conforming: <M>
    conformance_rate: <0.00-1.00>            # M / N
    violations:
      - commit: "<short-sha>"
        issues:
          - "<違反内容の日本語説明>"         # 例: "missing Breaking field"

quantitative:
  before:
    commit_count: <N>
    avg_diff_lines: <float>
    median_diff_lines: <number>
    max_diff_lines: <number>
  after:
    commit_count: <M>
    avg_diff_lines: <float>
    median_diff_lines: <number>
    max_diff_lines: <number>
  reduction_ratio: <0.00-1.00>               # (N - M) / N
  cc_conformance:
    before: <0.00-1.00>                      # 原コミットのうち CC 準拠していた割合
    after: <0.00-1.00>                       # 再構成後の CC 準拠率
  fixup_absorbed: <N>                        # fixup! / squash! / WIP として吸収された数

warnings:
  - "<Analyzer warnings / soft guardrail 警告の継承>"

backup_branch: "<backup branch name>"        # outcome=failed_rolled_back 時に必須
```

## 計算方法

- `reduction_ratio`: 小数点以下 3 桁で切り捨て
- `avg_diff_lines`: 追加 + 削除の合計行数（`git show --stat --format=""` から抽出）
- `cc_conformance.before/after`: `^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\(.+\))?: .+` にマッチするコミットの割合
- `fixup_absorbed`: 原コミットメッセージが `^(fixup|squash)!` または `WIP` で始まるコミットのうち、再構成後に新コミットへ吸収されたもの

## 自然言語報告の合成ルール（メインエージェント向け）

メインはこの YAML を読み取り、以下の順序で報告を組み立てる:

1. **冒頭**: G-1 の結果を最初に明記（例: 「ツリー等価性: pass」 or 「FAIL — バックアップから復旧しました」）
2. **圧縮率・分布変化**: before / after の commit_count と reduction_ratio を 1 文で
3. **規約準拠**: G-3 の conformance_rate と、違反があれば具体的な commit と修正提案
4. **次アクション**: mode と outcome に応じて
   - Plan-then-Execute + success → PR 作成への誘導
   - Propose-Only → 手動実行手順の再掲と確認依頼
   - failed_rolled_back → バックアップブランチ名の提示と原因説明
5. **警告**: warnings が空でなければ簡潔に列挙

YAML 原文はユーザーに見せない。

## ログ保存時のファイル形式

ユーザー明示指示時のみ `.superpowers/logs/commit-reconstruction/<yyyyMMdd-HHmmss>.md` に以下の形式で保存:

~~~markdown
# Commit Reconstruction Log

- 実行日時: <timestamp>
- ブランチ: <branch>

## Metrics

```yaml
<この schema に準拠した YAML 全文>
```

## Natural Language Report

<メインが合成した自然言語報告の全文>
~~~

保存前に `.gitignore` に `.superpowers/` が含まれるかを必ず確認する。
