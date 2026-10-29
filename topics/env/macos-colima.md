# macOSとColima

このガイダンスは、対象repo・projectの環境がmacOSとColimaを実際に使うと確認できた場合に適用する。問題の種類に応じて必要なColimaの版、利用profile、実際のsocket pathやmount設定を確認し、別の環境・版・projectの値を前提にしない。

権限、所有者、Docker socketまたはmount設定を変更する前に、問題、変更の必要性、対象範囲、副作用、操作の許可を確認する。権限と共有範囲は必要最小限とし、socketを共有する場合は利用主体と期間を限定する。一般の許可・安全境界は `topics/agent/safety.md` に従う。

Docker接続やsocketの問題では、対象版の[Colima公式FAQ](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)と実際の状態を確認する。FAQの版別情報と `colima status` を照合して実socket pathを確かめ、固定socket path、恒久symlink、固定 `DOCKER_HOST` を他の環境にも適用できる既定手順とみなさない。対象版に合う根拠が確認できない場合、その挙動に依存する変更を保留する。仕様確認の一般原則は `topics/agent/doc-lookup.md` に従う。

file watch、ファイル同期、timestampによる再ビルドの問題は、症状が確認された場合に影響経路を調べる。対象版・VM種別・mount方式に合う[Colimaの設定資料](https://github.com/abiosoft/colima/blob/main/embedded/defaults/colima.yaml)を確認して対処を選び、特定directoryの監視除外や `touch` による時刻変更を全projectの既定手順にしない。根拠が不明な設定変更は保留する。
