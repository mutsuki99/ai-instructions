---
name: generating-project-docs
description: Use when setting up or reorganizing project documentation, generating or refreshing codebase docs and business requirements, or when comparing, adopting, deploying, or reassessing the bundled project-template.
---

# Generating Project Docs

同梱の project-template を使った文書配置・規約の整備と、コードベースを根拠とする文書生成・拡充を日本語で行う。

`new-project` は [new-project-mode.md](new-project-mode.md) の専用フローと同ファイルが参照する共通規則を使い、通常モード向けフェーズ・プロンプトは適用しない。
通常の `generate` / `extend` / `refresh` は 4 フェーズをサブエージェントで実行し、メインエージェントがオーケストレーションとユーザー承認ゲートを担う。

## 依頼に応じた進め方

対象プロジェクトのルートと依頼範囲を確認する。
テンプレートの比較・選択導入・配備・再評価が目的なら [template-workflow.md](template-workflow.md) を読む。
そのまま配備する場合は専用手順を使う。比較・再評価だけの依頼は読み取りで完了する。
選択導入・移行だけの依頼は対象のパス・条項に絞って評価し、許可された差分を反映・検証する。
これらの依頼では、無関係な文書生成や Business要件の聞き取りを追加しない。

新規の規約整備・コードに基づく文書生成が依頼範囲なら、次のモード判定を使う。

まず依頼の目的を確認し、「実装前の規約整備」「言語・環境に依存しない規約だけ」などの指定があれば
`new-project` を選び、専用フローへ進む。既存ファイルがあってもこの指定を優先する。
空のプロジェクトで目的が不明な場合は `new-project` を候補として提示する。
コードがないことだけを根拠に技術構成を補ったり、通常モードのコード調査を必須にしたりしない。
コードに基づく文書生成・更新の依頼には、以下の通常モード判定を使う。

| 対象ルートの状態 | 通常モード |
|---|---|
| AGENTS.md に手書き規約がある | 保持・破棄をユーザーに確認。保持なら `extend`（merge/import）、破棄なら下記の破棄確認ゲート後に `generate`（旧版をリネーム） |
| AGENTS.md が自動生成 | `refresh` を提案して確認 |
| AGENTS.md はなく README.md / docs/ がある | 既存ファイルを把握して `generate` |
| AGENTS.md / README.md / docs/ がない | `generate` |

通常モードを報告し、承認済みなら Phase 1 へ進む。ユーザーが明示したモードの選択は再確認しない。

## 文書の推奨配置

新設・整理する文書の用途から、コピー成果物内の対応パスを推奨配置にする。
既存文書がある場合は [配置の差分と移行](template-workflow.md#配置の差分と移行) に従い、
現行パス・推奨パス・維持や移行の根拠を比較する。通常モードでは Phase 1 で記載元と導線を調べ、
Phase 2 で配置と差分を提案する。文書規約そのものを整備する場合は
[文書規約の基本セット](documentation-placement.md) も使う。ファイル配置の比較は、
テンプレートの条項評価を選ばなくても行える。

## Business Requirements（規約整備・文書生成モード）

[business-requirements.md](business-requirements.md) に従い、通常モードは Phase 1 後、`new-project` は既存文書確認後に
メインエージェントが Business要件を確認し、不足を質問する。Brief の全文と作業範囲を designer / writer / reviewer に渡す。
`needs-input` の間は、要件から独立した文書規約とその導線だけを通常の承認・レビューを経て反映できる。
要件が未確定の間は全体を未完了とし、規約の整備結果と要件の残件を報告する。評価・提案のみでは書き込まない。

## テンプレートの規約評価

選択導入、条項差分の評価・再評価を求められた場合に行う。文書構成だけを扱う依頼では配置比較に絞る。
通常モードと組み合わせる場合は Phase 1 後、Phase 2 前に **Phase 1.5 Convention Assessment** を行う。
単独の `assessment-only` は指定範囲で必要な現行規約・実態を調べ、未承認の提案を返して終了する。
採否確認、Scratch 書き込み、文書生成は後続の実施依頼で扱う。

配布元と読み取り範囲は [template-workflow.md](template-workflow.md#配布元と利用方法) に従う。
条項評価では `AGENTS.md` の導入プロファイルと `docs/conventions/README.md` を入口にし、
該当する規約本文を参照する。`spec/`、`design/`、`operation/`、`adr/`、`scratch/` の雛形は
配置例・配備物として扱う。

### Phase 1.5 Convention Assessment

[評価プロンプト](convention-evaluator-prompt.md) を使い、調査結果とテンプレートの規約候補を比較する。
全体評価では主要規約と調査で確認した技術に該当する supply-chain の全見出しを、部分評価では
依頼範囲内の見出しを一覧にし、評価済みまたは根拠付き除外のいずれかを記録する。
候補はファイル単位ではなく **ファイルパス + 見出し**単位で識別し、次の状態に分類する。

| 状態 | 意味 | 後続処理 |
|---|---|---|
| `already-covered` | 既存規約が同等の意味を持つ | 同等内容を維持し、必要なら配置だけを検討する |
| `adopt` | そのまま意味を採用できる | プロジェクトの正本・用語・構成に合わせて導入候補にする |
| `adapt` | 意味は有効だが固有化が必要 | 適応内容を示して導入候補にする |
| `deferred-conflict` | 既存規約・コード・設定と矛盾する | 恒久ファイルを変更せず Scratch レポートへ送る |
| `not-applicable` | 技術・運用上該当しない | 提案から除外する |

- 単に規約が存在しないことは conflict とみなさない
- conflict は既存規約、コード、CI、設定等の具体的なエビデンスを必須とする
- template は候補であり、対象プロジェクトの既存規約を自動的に上書きする権威ではない
- `security.md` と該当する `supply-chain/` は原則と実務手順の依存関係を保つ

### Convention approval gate

評価結果をユーザーへ提示し、`adopt` / `adapt` 候補のうち採否が未確定のものを確認する。
既に選択された候補・許可された差分はその判断を引き継ぐ。

ユーザー判断後、各候補を次のいずれかへ確定する:

- **approved**: writer が導入してよい
- **deferred**: 導入希望はあるが conflict 解消まで保留
- **rejected**: 導入しない
- **already-covered**: 条項の追加は不要。配置移行の採否は別途扱う

承認済み結果を `Approved Convention Decisions` として Phase 2 以降へ全文で渡す。
`deferred` / `rejected` の条項は生成文書へ含めない。

### Uncommitted conflict report

`deferred-conflict` がある場合、メインエージェントが次の条件を満たすプロジェクトローカルの
Scratch に `template-convention-conflicts.md` を出力する。

1. プロジェクト規約が明示するコミット不可領域
2. 既存の `tmp/`、`.scratch/`、`.superpowers/` のうち Git 管理対象外かつ ignore 済みの領域

候補パスは `./scripts/check-scratch-path.sh <project-root> <report-path>` で検証する。
安全な領域が見つからない場合は `.gitignore` を無断変更せず、出力先についてユーザー確認を得る。
`docs/scratch/` はプロジェクト規約が明示的にコミット不可としていない限り使用しない。
書き込み後も checker を再実行し、`git status --short --untracked-files=all -- <report-path>` が
空であることを確認する。出力があれば恒久ファイルの変更へ進まず、ユーザーへ報告する。

レポートには候補 ID、template 出典、矛盾のエビデンス、現時点で導入しない理由、
推奨対応、代替案、影響ファイル、後続セッションの再開条件を含める。
永続化ドキュメント、ADR、README、AGENTS.md からこの Scratch を参照してはならない。
秘匿情報は記載せず、パスはプロジェクトルート相対で記載する。

## 破棄確認ゲート（generate モードで既存 AGENTS.md がある場合）

モード確定で「破棄→再作成」が選択された場合、Phase 1 に進む前に以下を実行する。

1. 既存 AGENTS.md から「人間が書いたと推定されるルール・制約」を抽出して一覧表示する
   - 判定基準: コードベースの事実記述ではなく、開発プロセスや禁止事項を定めている記述
   - 例: 「実装変更時はテスト変更を最小限にする」「コミットメッセージは日本語」
2. ユーザーに提示:
   「以下のルールは新しい AGENTS.md には引き継がれません。
    引き継がずに破棄してよいですか？」
   - A: 破棄する (generate モード続行)
   - B: 引き継ぐ (extend モードに切り替え)
3. A の場合: リネーム後のバックアップファイル先頭に経緯コメントを挿入してから Phase 1 に進む

**破棄 (discard) → generate モード**: 旧 AGENTS.md をリネーム後、generate モードで進行する。
旧ファイルの内容はサブエージェントに一切渡さない。コードベースと、旧ファイル以外から確認した Business要件を根拠とする。
リネーム後のバックアップファイル先頭には以下の経緯コメントを挿入する:

~~~html
<!-- このファイルは YYYY-MM-DD にユーザー指示により引き継がずバックアップされました。
     生成モード: generate (破棄→再作成)
     新しい AGENTS.md はコードベースと別途確認した Business要件を根拠に再作成されています。 -->
~~~

## Naming Conflict Resolution

既存ファイルとの衝突を検出した場合、ユーザーに選択肢を提示する。

**AGENTS.md が既存 (プロジェクト固有ルール等)**:
- A: 既存 AGENTS.md に新セクションをマージ → **extend モード維持**
- B: 既存を `AGENTS.original.md` にリネームし、新規 AGENTS.md から `@` import → **extend モード維持**
- C: AGENTS.md は触らず、docs/ 配下のみ生成 → **generate モード (AGENTS.md スキップ)**
- D: 既存を破棄 (リネーム) し、ゼロから再作成 → **generate モードにフォールバック**

**重要: 選択肢 D (破棄→再作成) の場合**:
- リネーム後のファイル (`AGENTS.original.md` 等) の内容をサブエージェントに渡さない
- モードを generate に切り替え、extend/refresh 固有の指示を適用しない
- investigator の「既存ドキュメント」欄には旧 AGENTS.md を含めない
- コードベースと、旧ファイル以外から確認した Business要件を根拠に新規作成する

**CLAUDE.md が既存 (`@AGENTS.md` 以外の内容あり)**:
- A: 既存内容を保持し `@./AGENTS.md` を先頭に追加 (テキストファイル維持)
- B: 既存を `CLAUDE.original.md` にリネームし、新規 CLAUDE.md を AGENTS.md へのシンボリックリンクとして作成

**新規作成 (CLAUDE.md 不在)**: AGENTS.md へのシンボリックリンクとして作成するのがデフォルト。
AGENTS.md を SSOT とし、CLAUDE.md は二重管理を避ける。

シンボリックリンク作成コマンド (プロジェクトルートで実行):
```bash
ln -s AGENTS.md CLAUDE.md
```

シンボリックリンクをフォールバックしてテキストファイルにするケース:
- ユーザーが明示的にシンボリックリンクを拒否した
- シンボリックリンクが扱えない環境 (Windows + 非 NTFS、symlink 非対応の VCS フック等) であることが判明している

フォールバック時の内容は `@./AGENTS.md` のみを含むテキストファイル (writer-prompt.md 参照)。

## Phase Flow

承認された単純移動はメインエージェントが元の本文を使って差分を用意し、
内容を追加・変更する文書を writer に渡す。移動と参照更新は一緒にレビューする。

```dot
digraph phases {
    rankdir=TB;

    subgraph cluster_ph1 {
        label="Ph.1 Investigation";
        "Dispatch investigator\n(./investigator-prompt.md)" [shape=box];
        "Business requirements check + Q&A\n(./business-requirements.md)" [shape=box];
    }

    subgraph cluster_ph2 {
        label="Ph.1.5 Assessment + Ph.2 Structure Design";
        "Convention assessment needed?" [shape=diamond];
        "Dispatch convention evaluator\n(./convention-evaluator-prompt.md)" [shape=box];
        "CONVENTION APPROVAL" [shape=diamond style=filled fillcolor=orange];
        "Write ignored conflict report\n(if needed)" [shape=box];
        "Dispatch designer\n(./designer-prompt.md)\nScope based on Brief status" [shape=box];
        "USER APPROVAL" [shape=diamond style=filled fillcolor=orange];
        "User feedback" [shape=box];
    }

    subgraph cluster_ph3 {
        label="Ph.3 Document Generation";
        "For each doc needing writing" [shape=box];
        "Dispatch writer\n(./writer-prompt.md)" [shape=box];
        "Collect generated doc" [shape=box];
        "More docs?" [shape=diamond];
    }

    subgraph cluster_ph4 {
        label="Ph.4 Review";
        "Dispatch reviewer\n(./reviewer-prompt.md)" [shape=box];
        "Review result" [shape=diamond];
        "Fix issues" [shape=box];
        "Iteration count < 3?" [shape=diamond];
        "Escalate to user" [shape=box];
        "FINAL USER APPROVAL" [shape=diamond style=filled fillcolor=orange];
    }

    "Write files to disk" [shape=box style=filled fillcolor=lightgreen];

    "Dispatch investigator\n(./investigator-prompt.md)" -> "Business requirements check + Q&A\n(./business-requirements.md)";
    "Business requirements check + Q&A\n(./business-requirements.md)" -> "Convention assessment needed?";
    "Convention assessment needed?" -> "Dispatch convention evaluator\n(./convention-evaluator-prompt.md)" [label="yes"];
    "Convention assessment needed?" -> "Dispatch designer\n(./designer-prompt.md)\nScope based on Brief status" [label="no"];
    "Dispatch convention evaluator\n(./convention-evaluator-prompt.md)" -> "CONVENTION APPROVAL";
    "CONVENTION APPROVAL" -> "Write ignored conflict report\n(if needed)";
    "Write ignored conflict report\n(if needed)" -> "Dispatch designer\n(./designer-prompt.md)\nScope based on Brief status";
    "Dispatch designer\n(./designer-prompt.md)\nScope based on Brief status" -> "USER APPROVAL";
    "USER APPROVAL" -> "For each doc needing writing" [label="approved"];
    "USER APPROVAL" -> "User feedback" [label="rejected"];
    "User feedback" -> "Dispatch designer\n(./designer-prompt.md)\nScope based on Brief status";

    "For each doc needing writing" -> "Dispatch writer\n(./writer-prompt.md)";
    "For each doc needing writing" -> "Dispatch reviewer\n(./reviewer-prompt.md)" [label="no writing needed"];
    "Dispatch writer\n(./writer-prompt.md)" -> "Collect generated doc";
    "Collect generated doc" -> "More docs?";
    "More docs?" -> "Dispatch writer\n(./writer-prompt.md)" [label="yes"];
    "More docs?" -> "Dispatch reviewer\n(./reviewer-prompt.md)" [label="no"];

    "Dispatch reviewer\n(./reviewer-prompt.md)" -> "Review result";
    "Review result" -> "FINAL USER APPROVAL" [label="PASS"];
    "Review result" -> "Fix issues" [label="FAIL"];
    "Fix issues" -> "Iteration count < 3?";
    "Iteration count < 3?" -> "Dispatch reviewer\n(./reviewer-prompt.md)" [label="yes"];
    "Iteration count < 3?" -> "Escalate to user" [label="no"];
    "Escalate to user" -> "FINAL USER APPROVAL";
    "FINAL USER APPROVAL" -> "Write files to disk" [label="approved"];
}
```

## Sub-agent Dispatch Rules

1. **read-only 調査担当**: investigator / convention evaluator / reviewer は対象プロジェクトを
   read-only で参照してよい。ファイル作成・編集、Git 書き込み、外部状態変更は禁止する
2. **生成担当は貼り付け入力のみ**: designer / writer に必要な情報を全てプロンプトへ貼り付ける。
   designer へ用途別の推奨パス・現行との差分、writer / reviewer へ承認済みの条項・移行先・参照更新を渡す。
   writer には対象ファイルの既存全文を渡す。移動と編集を行う場合は移動元のパス・全文・承認済みの変更も渡し、
   条項を集約する場合は移動元の該当条項を渡す。writer はファイルを直接読まない
3. **書き込みはメインエージェントのみ**: サブエージェントの出力を確認し、承認ゲート通過後に書き込む。
   conflict report は Convention approval gate 後に限り、検証済みのコミット不可 Scratch へ書ける
4. **一時保存**: 許可された一時領域へ、確認済みの出力から機密を除いて保存する。`assessment-only` や書込不可時は会話で返す。生成担当への貼り付け入力は手順 2 に従う
5. **モデル選択**: `topics/agent/task-routing.md` に従う。明確な事実・参照確認と承認済み仕様に沿う生成は低消費モデルの実効 `xhigh` 以上を使う。要件・構成設計・複雑な適用判断は確認作業と分け、初回から必要能力のある許可済みモデルへ割り当てる
6. **エスカレーション**: サブエージェントが BLOCKED / NEEDS_CONTEXT を返したら、追加情報を提供して再ディスパッチ。解決しなければユーザーにエスカレーション

## Output Conventions

- **言語**: 日本語。技術用語 (ファイル名、コマンド、ライブラリ名) は英語/ASCII
- **AGENTS.md**: 120 行目安 (上限 200 行)。毎セッション自動読み込みされるインデックス。
  書くべき情報: 読み取り順序 (用途ベース導線)、目的 (1-2文)、守るべきルール、頻用コマンド、落とし穴。
  書くべきでない情報: ファイル一覧、ディレクトリ構造、アーキテクチャ詳細、網羅的な docs/ ファイルリスト。
  これらは docs/ へ委譲するか、都度 ls/glob で確認する
- **CLAUDE.md**: 新規作成時は AGENTS.md へのシンボリックリンク (デフォルト)。
  既存内容との統合が必要な場合 (Naming Conflict 選択肢 A) のみ `@./AGENTS.md` を含むテキストファイル。
  シンボリックリンク作成はメインエージェントが `ln -s AGENTS.md CLAUDE.md` で行い、writer はディスパッチしない
- **README.md**: 人間向け入口。AGENTS.md と重複する場合は README.md を正とする
- **docs/ 配下のファイル**: 1 ファイル 70-300 行目安。冒頭に目的を 1 文。相互リンクは相対パス。
  配置は [テンプレートの推奨パス](template-workflow.md#配置の差分と移行) を起点とし、案件の用途と既存構成に合わせる。
- **不確実箇所**: `<!-- TODO: 要確認 -->` コメントを残す
- **情報の単一性**: 同じ情報を複数ファイルに書かない。参照リンクで対応

## Extend / Refresh Mode

既存ドキュメントがある場合の追加ルール:

- Ph.1 調査にギャップ分析を含める (不足・陳腐化・冗長)
- Ph.2 設計は差分提案 (追加セクション / 更新セクション / 削除セクション)
- Ph.3 生成は上書きではなく編集操作
- Ph.4 レビューは既存内容との整合性も検証
- 新規追加箇所に `<!-- NEW -->` コメントを付与

## Prompt Templates

- `./new-project-mode.md` -- `new-project` 専用フロー（通常モードのプロンプトは使わない）
- `./investigator-prompt.md` -- Ph.1 調査サブエージェント
- `./convention-evaluator-prompt.md` -- Ph.1.5 テンプレート規約評価サブエージェント
- `./designer-prompt.md` -- Ph.2 構造設計サブエージェント
- [designer-output-format.md](designer-output-format.md) -- Ph.2 ディスパッチ前に designer-prompt.md へ全文を差し込む出力形式
- `./writer-prompt.md` -- Ph.3 ドキュメント生成サブエージェント
- `./reviewer-prompt.md` -- Ph.4 レビューサブエージェント
