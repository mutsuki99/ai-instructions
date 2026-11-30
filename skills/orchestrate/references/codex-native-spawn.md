# Codex の内蔵委譲で説明欄にないモデルを指定する

Codex の `spawn_agent` に `model` と `reasoning_effort` がある場合、説明欄の「Available model overrides」と引数の許容値を区別する。
Codex 0.169.1 の説明欄は表示対象の先頭5件だけで、`model` は文字列引数。実際の起動では現行カタログ全体から完全一致のIDを照合し、
委譲方式と推論設定の対応を検証してから担当を作る。同じ仕様の環境では次の手順で判断する。

1. 同じ環境のモデルカタログを使う。利用できる場合は App Server の `model/list` を参照する。
   デスクトップでは同じ環境の最新キャッシュ（例 `~/.codex/models_cache.codex_work_desktop.json`）も読み取りで確認できる。
   候補のID（キャッシュでは `slug`）、対応する推論設定（`supported_reasoning_levels[].effort`）、委譲対応（`multi_agent_version`）を確認する。
   0.169.1 では `v2` の候補は V2 の内蔵委譲に対応する。キャッシュを別クライアントや別アカウントの利用可否の証拠にしない。
2. 内蔵ツールがカタログのIDを文字列で受け付ける場合、カタログで委譲と推論設定への対応を確認でき、許容値や利用制限に反しない候補は直接指定の対象になる。
   上記仕様の環境ではこの確認を起動経路の根拠にする。先に別のモデルへ切り替えたり、既定値を設定したりせず、選定したモデルIDと推論設定を
   `spawn_agent` の `model` と `reasoning_effort` に入れ、依頼された実作業を1回起動する。確認用の担当は増やさない。
3. 実際の起動でモデルが拒否された場合は未起動を確認し、その組み合わせを今回の経路から外す。
   スキル本文の代替規則に従い、同じ失敗は反復しない。引数が存在しない場合、許容値が限定される場合、または同じ仕様と確認できない場合は、
   環境側の制限を優先して設定済みの別経路を確認する。

一次資料: [モデル一覧](https://learn.chatgpt.com/docs/app-server#list-models-modellist)、
[0.169.1 の引数定義](https://github.com/openai/codex/blob/rust-v0.169.1/codex-rs/core/src/tools/handlers/multi_agents_spec.rs#L665-L681)、
[説明欄の生成](https://github.com/openai/codex/blob/rust-v0.169.1/codex-rs/core/src/tools/handlers/multi_agents_spec.rs#L822-L831)、
[表示上限と委譲対応](https://github.com/openai/codex/blob/rust-v0.169.1/codex-rs/core/src/agent/child_config.rs#L23-L31)、
[起動時のモデル照合と推論設定の検証](https://github.com/openai/codex/blob/rust-v0.169.1/codex-rs/core/src/agent/child_config.rs#L346-L390)。
