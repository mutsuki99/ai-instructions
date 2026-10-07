# ドキュメント参照ツールの運用

> `[default]`（可用性依存）。禁止事項は `[invariant]`。Context7/ctx7等は例であり、同等の最新文書取得手段へ置換可。

## 1. 適用トリガー
ライブラリ/フレームワーク/SDK/API/CLI/クラウドの仕様（signature・設定/default・移行/破壊変更・固有挙動debug・setup/使い方）は最新文書を取得し、訓練データで断定しない。React/Next.js/Django等も例外でない。

リファクタリング・新規script・業務logic debug・コードレビュー・一般的プログラミング概念は対象外。

## 2. 取得手段の優先順位
利用可能な順に context7 MCP → 文書取得skill（find-docs等）→ ctx7 CLI → web検索を選ぶ。ライブラリ文書は1〜3をwebより優先する。

## 3. ctx7 CLI の手順
1. `npx ctx7@latest library <name> "<質問>"` でID解決。名前は公式表記（句読点含む。Next.js/Customer.io/Three.js等）。
2. 名前一致・説明関連・snippet数・信頼度（High/Medium優先）・benchmark（高い順）から最適ID `/org/project` を選ぶ。不適なら別名/質問の言換えで再試行。
3. `npx ctx7@latest docs <libraryId> "<質問>"` で取得し根拠に回答。

- ユーザーが `/org/project` 形式のIDを直接提示した場合以外はlibraryを先に呼ぶ。
- 具体的詳細な質問にし1query1概念（概念間相互作用は一つとして可）。複数概念はdocsを分ける。
- 1質問は3コマンドまで。version指定はlibrary出力の `/org/project/version` を使う。

## 4. 禁止事項 `[invariant]`
queryにAPIキー/password/credential等を含めない。quota等の取得失敗で訓練データへ黙ってfallbackせず、失敗を伝え `npx ctx7@latest login` または `CONTEXT7_API_KEY` 設定を案内する。

## 5. ツール固有の注意
Codex CLI/Appのctx7はサンドボックス外で実行。ENOTFOUND/名前解決/fetch failed等は内側で再試行を繰り返さず外で再実行する。未接続/未対応ツールに依存する手順は省略（`core.md`）。秘匿情報は `topics/agent/safety.md` に従う。
