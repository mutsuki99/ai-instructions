# 運用（operation）

デプロイ・運用・障害対応の**採用される手順**を置く永続化ドキュメント（下位分類: 運用）。

## 方針

- **採用される現在の手順**を書く（廃止手順は残さない）。明示的な変更単位の評価は
  [`../conventions/documentation.md`](../conventions/documentation.md) と [`../conventions/review.md`](../conventions/review.md) に従い、
  deploy 済みや実測済みの主張は対応する証拠で判定する。
- 個別の手順は Runbook として分割し、本ページの索引から辿れるようにする。
- 新しい Runbook は [`runbook-template.md`](runbook-template.md) をコピーして作る。
- `docs/scratch/` を参照しない（[../conventions/documentation.md](../conventions/documentation.md) §3）。

## Runbook 索引

| Runbook | 用途 | トリガ |
| --- | --- | --- |
| — | （まだありません） | — |

## 常駐情報（例）

- デプロイの原則・前提
- 監視ポイント・SLO
- エスカレーション先

## 削除可否

運用・デプロイ・障害対応があるプロジェクトでは残してください。
不要なら本ディレクトリを削除しても構いません。
