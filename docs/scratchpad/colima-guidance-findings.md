# macOS・Colimaガイダンス整理の具体案

**提案:** 共通の安全注意を `topics/env/macos-colima.md` に残し、診断の開始条件・一般規約との境界・公式資料への経路を明確にする。
**理由:** socket path と mount の挙動は版・構成で異なり、固定レシピや一律移管では誤適用を防げない。
**承認範囲:** 下記本文をこのTopicへ反映すること。現状維持・旧レシピ復活・他projectへの移管は含めない。

## 判断用要約

macOS＋Colimaを継続利用するため、権限・Docker socket・ファイル監視の注意は必要です。提案は現Topicをオンデマンドの共通入口として保ち、実際に環境を確認して問題がある場合だけ診断する形に整えます。権限・socketの変更前には対象・必要性・副作用・許可を確認し、Colima/Docker固有の仕様は対象版の公式資料で確認します。ColimaのFAQにはv0.3.4以前とv0.4.0以降でsocket pathの差があり、現行設定資料でもmount方式はVM種別に依存し、inotify伝播はexperimentalです。従って固定socket、UID/GID、`chown`、監視除外、`touch` の手順を共通既定にはしません。Topicは既存のcore indexから到達でき、管理主体はこの規約の保守者です。個別projectの設定文書・担当者・移管先は確認できていないため、移管完了とは扱いません。

| 内容・現状 | 提案する扱い／具体的な受皿 | 利用者への影響 |
|---|---|---|
| macOS＋Colima条件、権限・所有者・socketへの注意 | Topicを診断の共通入口として維持し、実採用・版・実構成を確かめてから適用 | 対象環境で問題が起きたときにだけ読む。値や変更を環境から推測しない |
| Colima/Docker版差・公式根拠 | `topics/agent/doc-lookup.md` の一般原則を参照し、Topic本文の公式FAQ・設定資料から対象版を確認 | 版・資料が対応しないときは、その挙動に依存する変更を保留 |
| 権限・socket変更の許可と影響 | TopicはColima診断へ限定。一般の許可・安全境界は `topics/agent/safety.md` に委ねる | socketを共有する場合も主体・範囲・期間を絞り、恒久公開を既定にしない |
| file watch・同期・timestamp問題 | 症状を確認した経路に限定して調べ、全project共通の除外directoryや `touch` を設けない | 広い除外や時刻変更を試す前に、対象のmount・監視挙動を確認する |
| project固有設定の置き場所 | 今回は移管先未確認。Topicが共通注意を保持し、個別project文書はそのprojectの所有者が別途決める | この提案だけでprojectの実設定・運用手順が新設または更新されることはない |

## 代替案

| 案 | 採用しない理由 |
|---|---|
| 現行4段落をそのまま維持 | 注意自体は有用だが、実症状から診断を始める条件、一般規約との分担、対象版の資料へ進む経路が明示されず、今回確認した具体案にならない |
| 全項目をproject固有文書へ移管 | 実在する配置先・保守担当・参照元が確認できていない。仮の文書を作るだけでは利用者共通の注意の受皿にならない |
| 旧版のUID/GID・固定socket・`chown`・監視除外・`touch` レシピを戻す | 固有値と対象版が未確認で、既定適用や権限拡大、別Docker環境への影響を生み得る |
| `safety.md`、`doc-lookup.md`、`deploy.md` のいずれかへ統合 | safetyは許可・安全境界、doc-lookupは版を含む仕様確認、deployは環境適用の一般手順が主題で、Colimaの症状起点の診断を単独で受ける場所ではない。重複より役割分担を明記する |

## 採用後の本文案

以下を `topics/env/macos-colima.md` の**全文置換案**として提示する。現行本文への包括承認は求めず、この具体文面の採否を判断対象とする。

```markdown
# macOSとColima

このガイダンスは、対象repo・projectの環境がmacOSとColimaを実際に使うと確認できた場合に適用する。問題の種類に応じて必要なColimaの版、利用profile、実際のsocket pathやmount設定を確認し、別の環境・版・projectの値を前提にしない。

権限、所有者、Docker socketまたはmount設定を変更する前に、問題、変更の必要性、対象範囲、副作用、操作の許可を確認する。権限と共有範囲は必要最小限とし、socketを共有する場合は利用主体と期間を限定する。一般の許可・安全境界は `topics/agent/safety.md` に従う。

Docker接続やsocketの問題では、対象版の[Colima公式FAQ](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)と実際の状態を確認する。FAQの版別情報と `colima status` を照合して実socket pathを確かめ、固定socket path、恒久symlink、固定 `DOCKER_HOST` を他の環境にも適用できる既定手順とみなさない。対象版に合う根拠が確認できない場合、その挙動に依存する変更を保留する。仕様確認の一般原則は `topics/agent/doc-lookup.md` に従う。

file watch、ファイル同期、timestampによる再ビルドの問題は、症状が確認された場合に影響経路を調べる。対象版・VM種別・mount方式に合う[Colimaの設定資料](https://github.com/abiosoft/colima/blob/main/embedded/defaults/colima.yaml)を確認して対処を選び、特定directoryの監視除外や `touch` による時刻変更を全projectの既定手順にしない。根拠が不明な設定変更は保留する。
```

本文案の参照先：

- Colima FAQ（socket pathの版差、`colima status`、固定symlinkの注意）: [abiosoft/colima FAQ](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)
- Colima既定設定（mount方式とVM種別、`mountInotify` のexperimental注記）: [colima.yaml](https://github.com/abiosoft/colima/blob/main/embedded/defaults/colima.yaml)
- Docker daemon socketの一般的なアクセス境界: [Protect the Docker daemon socket](https://docs.docker.com/engine/security/protect-access/)
- bind mountによるhost filesystemへの書込影響: [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/)

これらは公式資料への到達先であり、対象環境の設定値や対象版との適合を保証するものではない。Colimaリンクは更新される `main` 文書のため、実際の判断時には対象版に合う資料を選ぶ。

## 根拠と配置判断

- 必要性は確定している。旧版にはUID/GID、socket、権限変更、監視・timestamp対策の具体例があり、現行Topicはそれらの固定例を除いて権限・socket・版・症状の保護を4段落に整理している。提案はその保護を維持し、判断の入口と参照先を具体化する。
- フェーズ2の所見はR49を全項目移管としたが、フェーズ3では具体的移管先が未確認と記録されている。今回の再検討では「移管先不明」を「移管不要」と読み替えない。確認できた受皿は既存Topicであり、coreからの導線も既にある。
- Colima公式FAQの例ではsocket pathがv0.3.4以前とv0.4.0以降で異なり、実際の状態を `colima status` で得られる。さらに固定pathへのsymlinkは他Docker serverを壊し得ると案内されている。現在の既定設定資料はmount方式をVM種別に関連づけ、`mountInotify` をexperimentalと記している。これらは固定レシピを復元せず対象版・構成を確認する理由になる。
- Docker公式資料は、daemon socketがDockerへのアクセス経路であることと、bind mountがhost filesystemへ変更を及ぼし得ることを説明している。Topicでは一般的なsocket保護と仕様確認を再定義せず、既存の `safety.md` / `doc-lookup.md` を参照する。
- `policy/checks.json` の cross-scope relationship に本Topicの登録は見当たらない。今回の提案ではtemplate側への移送・同期は対象にしない。

## 未決・限界

- 実利用中のColima版・profile・mount構成は確認していない。提案本文は特定のsocket path・UID/GID・mount方式を指定しないため、一般案の判断に必須ではない。個別操作の採用判断では、その時点の版・構成を確認する。
- 他projectの環境文書、担当者、配置先は探索・確認していない。必要なら利用projectとその保守主体を別途特定し、移管は別の具体案・許可として扱う。
- 公式リンクは現時点で読める公式資料だが、Colimaリンクは `main` である。固定版文書ではなく、各作業時に対象版との一致を確認する。
- この提案は実環境の変更、起動確認、Colima/Dockerの設定適用、他projectへの書込を含まない。

## 承認後の対象・検証・撤回

この本文案が承認された場合の対象は `topics/env/macos-colima.md` の置換と、その参照・検査影響の同期に限る。core indexには既に本Topicの入口があるため、入口を変えない案では `core.md` と `README.md` の編集は提案しない。承認範囲内で必要となる参照先・policy・テストの同期は実装に含め、通常の `scripts/check-all.sh` と差分確認を行い、グローバルfootprint差分を報告する。baseline更新は今回の許可に含めない。提案した範囲を越える変更が必要になった場合は、その具体差分を示して追加確認する。該当するcross-scope relationshipは見当たらないため、template同期・digest更新は予定しない。

撤回する場合は、この変更単位だけを戻して現行Topicへ復帰する。作業中に他者差分が加わった場合は触れず、差分を分けて報告する。実環境適用、他project文書への移管、primaryへの適用、merge、pushはこの承認に含めない。

## 実施記録

- 起点は `bb4589e`。配布本文が `0e3fe7c` と一致することを確認して開始した。
- ガイダンスの必要性は確定済み。具体案は未承認であり、Topic本文・導線・policy・テストは未実装。
- 開始時と提案変更区切りの通常 `scripts/check-all.sh` はいずれも exit 0、WARNなし。
- commit前の通常検査も `scripts/check-all.sh` は exit 0、WARNなし。
- 通常レビュー所見を反映し、全症状への一律確認と読める箇所を問題別の必要確認に限定した。再確認で所見解消・追加指摘なし。
- 別Solによる独立レビューは、commit版 `f13bb55` と文書の同一性を確認し、修正後の追加所見なしとして承認判断へ提出可能と返却済み。
