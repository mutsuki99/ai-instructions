# グローバルルールのデトックスと限定評価

- **Status**: Accepted
- **Date**: 2026-10-29

## Context

グローバル規約の常駐量と、固定的な手順・成果物・事前読込が累積していた。目標は文章を短くすることだけではなく、必要な保護を保ち、タスクに不要な読込と一律義務を減らすことだった。旧設計にあった完全Snapshot、Tier・成果物別の段階的な読込、固定形式の運用は、保護結果を得る唯一の手段ではないため、現行配置・ユーザー指示・影響に応じて再検討した。

## Decision

1. **保護する結果と、そのための固定手段を分ける。** 範囲と許可、秘密情報、入力・参照先・操作対象、必要な検証、文脈・状態の復元、監視開始時のシグナル確認、日時の扱いなどの保護を維持する。日本語優先も維持する。一方、全ターンの完全Snapshot、全Topicの先読み、固定Tier・成果物形式、変更ごとの一律承認や記録は要求せず、適用範囲と影響に応じて必要な確認を行う。
2. **常駐と必要時参照を分ける。** `core.md` は最初に必要な保護と導線を担い、詳細手順は該当するTopicを必要時に読む。条項を短くするために保護を参照先へ隠すことはせず、entrypointは各ツールの読込能力に合わせる。
3. **Colimaの案内は既存の共有Topicに保つ。** 症状、OS、ツールの版、profile、mount構成で適切な確認が変わるため、固定socket path・UID/GID・mount設定のレシピを共通の既定値にしない。環境固有の適用は対象projectの管理範囲とする。
4. **templateとの共有境界は既存の同期保守ADRを適用する。** 共有する原則とtemplate固有の初期値を区別し、採択理由や契約・digestの詳細を本ADRへ複製しない。

### 採らなかった案

- 完全Snapshotや段階別成果物を一律に復活させる案は、必要な作業状態まで固定形式へ寄せるため採らない。再開に必要な具体記録は目的・許可・必要性に沿って保持する。
- 全Topicの先読みや、静的な文量だけを成果とする案は採らない。必要な情報への到達性と不要な読込の回避を意図し、動的な効果が未確認であることを別に記録する。
- Colimaの固定レシピ集や、今回のための専用Topic分割は採らない。現在の共有Topicと必要時の公式仕様確認を利用する。

## 旧ADRとの関係

本ADRは次の設計判断を**部分的に置換**する。旧本文は当時の提案記録として保持し、その他の採択事項は引き続き有効とする。

- `2026-07-20-global-rules-refactoring-design.md`: 完全SnapshotとTier・成果物別Topicを前提とする読込設計の一部を置換する。
- `2026-05-19-review-doc-lifecycle-ssot-design.md`: D-7判定軸を専用scope判定Topicへ分割する旧提案など、現在の配置と合わない部分を置換する。
- `2026-05-19-core-md-footprint-reduction-design.md`: 常駐分類や旧詳細導線を固定する提案のうち、現行の常駐・必要時参照境界と合わない部分を置換する。

`2026-10-28-template-sync-maintenance.md` はtemplate同期の共有原則と初期値の境界を記録している。本ADRはその判断を再記述せず、今回の適用範囲だけを参照する。

## 検証

### 静的な本文量

以下はそれぞれ比較対象の異なる静的本文量である。tokenizerは `gpt-5` / `o200k_base`（tiktoken 0.12.0）、各本文をファイル単位で計数して加算した。

| 対象 | 比較版 | 本文量 | 計数範囲 |
|---|---|---:|---|
| グローバル配布物 | main `577f63db577e2a19528090a65d01898dd3e6f8e1` → beta `0b1f1424ed194c4d051ab4d00cca961ca89f95e1` | 25,306 → 11,666 tokens（−53.9%） | `core.md`, `topics/**/*.md`, `entrypoints/*.md`。各集合の相対pathを一度ずつ加算 |
| core（Phase 1→5） | `0c15aa80fcaaf988d3a70bec386b0da5457e2d2d` → `4ccc55a5ce36d84caaa9345caf05036d4cdd97bf` | 1,170 → 1,040 tokens | `core.md` |
| template全体 | `0f0cf4562e5b64244d56d4dcde5d8e6435d14450` → `201ec26b367b203f79a93af3ac73dc0aef821459` | 20,636 → 21,500 tokens（+4.2%） | 通常Markdown 24ファイル、symlink除外 |

旧Phase 1基準commit `0c15aa80fcaaf988d3a70bec386b0da5457e2d2d` のglobal値は初期計測の根拠であり、最終比較元main版の代わりにはしない。これらは実セッションの読込量・作業時間・遵守率を測った値ではない。template側の採択理由は前記の2026-10-28 ADRを参照する。

### 有限な動的評価と限界

- Phase 4では、範囲外root readの試行があり、参照範囲不適合（不遵守）として失敗し、外部本文は得ていない。fixture不足などで実施できないケースもあり、計画した全系列の評価は不能だった。失敗を成功として数えず、未消化の試行を将来の必須作業にはしない。
- Phase 5の動的応答は0件、再試行も0件で、動的評価は行えていない。成功・失敗どちらの証拠もない。
- Phase 6では実ユーザー作業を1件観察したが、旧版との対照がない。因果的な負担削減、全保護の到達、全ツールでの安定動作は未確認である。

## 適用範囲

確認時点では変更はbeta `0b1f1424ed194c4d051ab4d00cca961ca89f95e1` へ適用済み、mainは `577f63db577e2a19528090a65d01898dd3e6f8e1` のままで未リリースである。検証・結果の承認はmainへのmerge、pushまたは公開を意味しない。

## Consequences

採択理由と最終的な限界をこのADRへ要約し、39件のscratch記録と関連ignore資料の非cache 349 entries（通常ファイル343件とsymlink 6件）は整理対象とする。cache・OS metadata 9件は保持する。Git blobと一致しない中間snapshotを含む旧ignore資料を除くと、その完全再現性は失われる。固定commitと当時のpathは選別した根拠を示すが、旧実験を全て再生成できることは意味しない。今回の判断に不要な全ログ、試行台帳、モデル割当、再開手順は正本へ複製しない。

## Reflected in

- `core.md`, `topics/`, `entrypoints/` — 常駐境界、必要時参照、保護と各Topicへの導線
- `policy/checks.json`, `policy/global-footprint-baseline.json` — 対象・集合・静的監視
- `local/global-rule-monitoring.md` — aggregate setの説明
- `docs/adr/README.md` — 索引と旧ADRの部分置換状態

## 根拠資料

歴史的な比較・判断の根拠は、承認済み記録を含む固定commit `1683762e4a7e3d4283c927c4fafaf7d6b7a32171` の当時のpathで特定する。これらは履歴資料であり、現行仕様への必須参照ではない。

- `docs/scratchpad/global-rules-detox-phase-1-baseline.json` — 比較基準・計数方式
- `docs/scratchpad/global-rules-detox-phase-3-comparison.json` — 初期の全体比較
- `docs/scratchpad/global-rules-detox-phase-4-findings.md`, `docs/scratchpad/global-rules-detox-phase-5-findings.md`, `docs/scratchpad/global-rules-detox-phase-6-findings.md` — 動的評価の失敗・限界
- `docs/scratchpad/template-beta-merge-status.md` — beta適用範囲とbaseline更新値
- `policy/global-footprint-baseline.json` — beta `0b1f1424ed194c4d051ab4d00cca961ca89f95e1` の最終比較値
- `docs/scratchpad/template-beta-final-assessment.md` — template本文量の評価
- `docs/scratchpad/colima-guidance-findings.md` — Colimaの共有Topic判断
