# 設計（design）

**どう作るか**を記述する永続化ドキュメント（下位分類: 設計）。
アーキテクチャ・モジュール設計・構成を置く。

## 方針

- **採用される現在の設計**を書く。設計に至った**理由・代替案は [`../adr/`](../adr/)** へ切り出す。
- 図やインタフェース仕様は、採用される構成と一致させて維持する。明示的な変更単位の評価は
  [`../conventions/documentation.md`](../conventions/documentation.md) と [`../conventions/review.md`](../conventions/review.md) に従う。
- `docs/scratch/` を参照しない（[../conventions/documentation.md](../conventions/documentation.md) §3）。

## 置くもの（例）

- 全体アーキテクチャ・コンポーネント境界
- データモデル・インタフェース契約
- 障害シナリオ・非機能設計（性能・セキュリティ等）

## 削除可否

小規模プロジェクトでは本ディレクトリを削除しても構いません。
ただし、設計境界・主要構成・モジュール責務を文書化するなら残してください。
