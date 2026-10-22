# macOS・Colimaガイダンス整理の実施結果

**決定・終了:** ユーザー最終結果承認済み（2026-10-22 JST）。実装commit `6b412062a7eb5f00cbb63c2aa0e54c48efce4267` の本文は承認文と一致し、別Solが同一性・保護維持・追加所見なしを確認した。
**配置・適用:** `topics/env/macos-colima.md` を共通オンデマンド入口として維持し、既存core導線を使用。project固有文書・primary・実環境には適用していない。
**検証・報告:** `check-all` は実装開始時・実装後ともexit 0。実装後のfootprint WARN 2件はtopics 9,648→9,760（+112 tokens）、all 11,383→11,495（+112 tokens）で、baseline不変更。終了記録commit後に指定親へ報告予定（未送信）。

## 判断用要約

macOS＋Colimaを継続利用するため、権限・Docker socket・ファイル監視の注意は必要です。現Topicをオンデマンドの共通入口として維持し、実環境と問題の種類に応じて必要な情報を確認する形に更新しました。権限・socketの変更前に対象・必要性・副作用・許可を確認し、Colima/Docker固有の仕様は対象版に合う公式資料で調べる指示を明確にしました。ColimaのFAQには版によるsocket pathの差があり、設定資料ではmount方式がVM種別に依存し、inotify伝播がexperimentalとされています。固定socket、UID/GID、`chown`、監視除外、`touch` を共通既定手順にはしていません。Topicは既存core indexから到達でき、管理主体はこの規約の保守者です。project固有の配置先は未確認であり、移管や実環境への適用は行っていません。

| 内容・現状 | 実施内容／受皿 | 利用者への影響 |
|---|---|---|
| macOS＋Colima条件、権限・所有者・socketへの注意 | Topicを診断の共通入口として維持。実採用と問題に関係する版・設定を確認する指示を反映 | 対象環境で問題が起きたときにだけ読む。環境から値や変更を推測しない |
| Colima/Docker版差・公式根拠 | Topic本文からColima FAQ・設定資料へ直接到達し、一般原則は `topics/agent/doc-lookup.md` に委ねる | 版に合う根拠がない変更を保留できる |
| 権限・socket変更の許可と影響 | 変更前の必要性・範囲・副作用・許可、最小限で一時的な共有を明記。一般の安全境界は `topics/agent/safety.md` に委ねる | 恒久公開や不要な権限拡大を既定にしない |
| file watch・同期・timestamp問題 | 実症状を起点とする調査、対象版・VM種別・mount資料の確認を明記 | 全project共通の除外directoryや `touch` を既定にしない |
| project固有設定の置き場所 | 共通注意はglobal Topicで管理。project側への移管先・担当者は未確認 | project設定文書を新設・更新したり、実環境へ適用したりしていない |

## 代替案

| 案 | 採用しない理由 |
|---|---|
| 現行4段落をそのまま維持 | 注意自体は有用だが、実症状から診断を始める条件、一般規約との分担、対象版の資料へ進む経路が明示されず、今回確認した具体案にならない |
| 全項目をproject固有文書へ移管 | 実在する配置先・保守担当・参照元が確認できていない。仮の文書を作るだけでは利用者共通の注意の受皿にならない |
| 旧版のUID/GID・固定socket・`chown`・監視除外・`touch` レシピを戻す | 固有値と対象版が未確認で、既定適用や権限拡大、別Docker環境への影響を生み得る |
| `safety.md`、`doc-lookup.md`、`deploy.md` のいずれかへ統合 | safetyは許可・安全境界、doc-lookupは版を含む仕様確認、deployは環境適用の一般手順が主題で、Colimaの症状起点の診断を単独で受ける場所ではない。重複より役割分担を明記する |

## 承認済み本文（実装基準）

以下はユーザーが承認した本文であり、`topics/env/macos-colima.md` に反映した。根拠と判断経路を追跡できるよう、承認時の全文を保持する。

```markdown
# macOSとColima

このガイダンスは、対象repo・projectの環境がmacOSとColimaを実際に使うと確認できた場合に適用する。問題の種類に応じて必要なColimaの版、利用profile、実際のsocket pathやmount設定を確認し、別の環境・版・projectの値を前提にしない。

権限、所有者、Docker socketまたはmount設定を変更する前に、問題、変更の必要性、対象範囲、副作用、操作の許可を確認する。権限と共有範囲は必要最小限とし、socketを共有する場合は利用主体と期間を限定する。一般の許可・安全境界は `topics/agent/safety.md` に従う。

Docker接続やsocketの問題では、対象版の[Colima公式FAQ](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)と実際の状態を確認する。FAQの版別情報と `colima status` を照合して実socket pathを確かめ、固定socket path、恒久symlink、固定 `DOCKER_HOST` を他の環境にも適用できる既定手順とみなさない。対象版に合う根拠が確認できない場合、その挙動に依存する変更を保留する。仕様確認の一般原則は `topics/agent/doc-lookup.md` に従う。

file watch、ファイル同期、timestampによる再ビルドの問題は、症状が確認された場合に影響経路を調べる。対象版・VM種別・mount方式に合う[Colimaの設定資料](https://github.com/abiosoft/colima/blob/main/embedded/defaults/colima.yaml)を確認して対処を選び、特定directoryの監視除外や `touch` による時刻変更を全projectの既定手順にしない。根拠が不明な設定変更は保留する。
```

根拠資料：

- Colima FAQ（socket pathの版差、`colima status`、固定symlinkの注意）: [abiosoft/colima FAQ](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)
- Colima既定設定（mount方式とVM種別、`mountInotify` のexperimental注記）: [colima.yaml](https://github.com/abiosoft/colima/blob/main/embedded/defaults/colima.yaml)
- Docker daemon socketの一般的なアクセス境界: [Protect the Docker daemon socket](https://docs.docker.com/engine/security/protect-access/)
- bind mountによるhost filesystemへの書込影響: [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/)

これらは公式資料への到達先であり、対象環境の設定値や対象版との適合を保証するものではない。Colimaリンクは更新される `main` 文書のため、実際の判断時には対象版に合う資料を選ぶ。

## 根拠と配置判断

- 必要性は確定している。旧版にはUID/GID、socket、権限変更、監視・timestamp対策の具体例があり、実装前のTopicはそれらの固定例を除いて権限・socket・版・症状の保護を4段落に整理していた。承認済み本文はその保護を維持し、判断の入口と参照先を具体化した。
- フェーズ2の所見はR49を全項目移管としたが、フェーズ3では具体的移管先が未確認と記録されている。今回の再検討では「移管先不明」を「移管不要」と読み替えない。確認できた受皿は既存Topicであり、coreからの導線も既にある。
- Colima公式FAQの例ではsocket pathがv0.3.4以前とv0.4.0以降で異なり、実際の状態を `colima status` で得られる。さらに固定pathへのsymlinkは他Docker serverを壊し得ると案内されている。現在の既定設定資料はmount方式をVM種別に関連づけ、`mountInotify` をexperimentalと記している。これらは固定レシピを復元せず対象版・構成を確認する理由になる。
- Docker公式資料は、daemon socketがDockerへのアクセス経路であることと、bind mountがhost filesystemへ変更を及ぼし得ることを説明している。Topicでは一般的なsocket保護と仕様確認を再定義せず、既存の `safety.md` / `doc-lookup.md` を参照する。
- `policy/checks.json` の cross-scope relationship に本Topicの登録は見当たらない。今回の実装ではtemplate側への移送・同期は行わない。

## 未適用・確認範囲

- 実利用中のColima版・profile・mount構成は確認していない。Topic本文は特定のsocket path・UID/GID・mount方式を指定しない。個別操作の採用判断では、その時点の版・構成を確認する。
- 他projectの環境文書、担当者、配置先は探索・確認していない。必要なら利用projectとその保守主体を別途特定し、移管は別の具体案・許可として扱う。
- 公式リンクは現時点で読める公式資料だが、Colimaリンクは `main` である。固定版文書ではなく、各作業時に対象版との一致を確認する。
- 今回の実装は実環境の変更、起動確認、Colima/Dockerの設定適用、他projectへの書込を含まない。

## 実装範囲・配置・最終承認

`topics/env/macos-colima.md` を承認済み本文で置換した。core indexには既にこのTopicの入口があり、READMEにもTopicへの導線があるため、導線の追加変更は不要だった。`policy/checks.json` に本Topicのglobal配布対象登録があり、cross-scope relationshipの登録はないことを確認した。今回の変更では既存登録の変更、template同期、digest更新は不要であり、policy・テストの変更も行っていない。共通注意はglobal Topicを管理する本リポジトリ保守者が維持し、個別環境の値や手順は適用projectの責務に残す。

通常レビューでは重大所見なし。承認本文とTopicのバイト一致、安全保護の維持、導線・policy・テスト同期不要という判断が確認され、軽微な見出し指摘を「根拠資料」へ反映した。別Solは実装commit `6b412062a7eb5f00cbb63c2aa0e54c48efce4267` の内容同一性と承認本文の完全一致を確認し、追加所見なしと返却した。

実装開始時の通常 `scripts/check-all.sh` は exit 0、WARNなし。実装後も exit 0 で、footprint WARN 2件が出た（topics 9,648→9,760、+112 tokens / all 11,383→11,495、+112 tokens）。baselineは変更していない。footprint WARNは今回の配布文書増加を示す。

提案作成段階の開始時・提案変更区切り・commit前の通常検査は、いずれも exit 0、WARNなし。これらは実装前の検査結果として記録する。

最終結果はユーザー承認済み。終了記録のcommitと指定親への報告はオーケストレーターが行う。報告はまだ送信していない。撤回する場合はこの変更単位だけを戻す。実環境適用、他project文書への移管、primaryへの適用、merge、pushは実施していない。

## 実施記録

- 起点は `bb4589e`。配布本文が `0e3fe7c` と一致することを確認して開始した。
- ガイダンスの必要性と上記本文案はユーザー承認済み。Topic本文は実装済み。core/README導線・policy・cross-scope digest・テストは既存状態を確認し、同期不要と判断して変更していない。
- 通常レビュー所見を反映し、全症状への一律確認と読める箇所を問題別の必要確認に限定した。再確認で所見解消・追加指摘なし。
- 実装後の通常検査・通常レビュー結果とfootprint差分は「実装範囲・配置・最終承認」に記録した。
- 別Solは実装commit `6b412062a7eb5f00cbb63c2aa0e54c48efce4267` と文書の同一性、承認本文との完全一致、安全保護の維持を確認し、追加所見なしとした。
