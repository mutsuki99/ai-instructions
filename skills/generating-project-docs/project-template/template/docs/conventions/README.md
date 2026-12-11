# 規約（conventions）

開発・ドキュメント運用の詳細規約をまとめています。各タスクで該当するものを参照してください。

| 規約 | 内容 | 削除可否（導入プロファイル別） |
| --- | --- | --- |
| [documentation.md](documentation.md) | ドキュメント 3 層分類・参照禁則・置き場・命名・更新・リリースノート | `minimal` でも残す |
| [communication.md](communication.md) | 言語・表記（技術用語の機械的直訳を避ける）と Markdown の視認性（列名で必要な情報を見つけやすい場合は表を優先） | `standard` 以上で推奨。`minimal` では本ファイルを削除し、要点のみ AGENTS.md §4 に残してよい |
| [git.md](git.md) | ブランチ運用・コミットメッセージ・参照系コマンド・リリースタグの採番 | `minimal` でも残す |
| [development.md](development.md) | 影響に応じた仕様記録・検証、期待結果に沿う確認とTDD等の手法例・品質優先度・コードコメント方針 | `minimal` でも残す。軽微な変更は軽量運用可 |
| [review.md](review.md) | 必要なレビュー観点の選択例・重大度尺度・人向け報告例 | `standard` 以上で推奨。`minimal` では任意 |
| [security.md](security.md) | サプライチェーンセキュリティの原則ハブ（承認・検疫・ハッシュ一致・調査手順） | `strict` では残す。依存追加が少ない小規模では任意 |
| [supply-chain/](supply-chain/README.md) | エコシステム別の具体手順（npm / Python / Ruby / GitHub Actions / Docker） | 使う言語・基盤のファイルのみ残す。他は削除可 |

> これらは汎用テンプレートの初期値です。`minimal` / `standard` / `strict` のどれで始めるかを決め、プロジェクトの実情に合わせて加筆・削除してください。
>
> **削除時の注意**: `security.md` と `supply-chain/` は一体です（`supply-chain/*` は `security.md` を参照）。
> どちらかを削除するなら両方削除してください。また規約を削除したら、その規約を指す索引・入口側のリンクも
> 同時に外し、リンク切れを残さないでください（[../README.md](../README.md) の層マップを含む）。
