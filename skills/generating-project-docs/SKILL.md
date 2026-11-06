---
name: generating-project-docs
description: Use when a new project needs language- and environment-independent conventions before implementation, when a project lacks documentation and needs docs generated from codebase, when existing docs need extending or refreshing, or when project-template conventions should be assessed and selectively adapted to the project
---

# Generating Project Docs

新規プロジェクトの技術に依存しない規約整備、またはコードベースを根拠とするドキュメントの生成・拡充を日本語で行うスキル。

`new-project` は [new-project-mode.md](new-project-mode.md) の専用フローを使う。
通常の `generate` / `extend` / `refresh` は 4 フェーズをサブエージェントで実行し、メインエージェントがオーケストレーションとユーザー承認ゲートを担う。
オプション有効時は Phase 1 と Phase 2 の間に template 規約評価を挟む。

## When to Use

- プロジェクトにドキュメントがない、または簡易 README のみ
- 既存ドキュメントが古い、不完全、コードと乖離している
- AI エージェントが初見で作業できる AGENTS.md が欲しい
- 実装前の新規プロジェクトで、文書規約など言語・環境に依存しない規約だけ整えたい

## Mode Detection

スキル起動時、対象プロジェクトのルートを検査してモードを決定する。
まず依頼の目的を確認し、「実装前の規約整備」「言語・環境に依存しない規約だけ」などの指定があれば
`new-project` を選び、専用フローへ進む。既存ファイルがあってもこの指定を優先する。
空のプロジェクトで目的が不明な場合は `new-project` を候補として提示する。
コードがないことだけを根拠に技術構成を補ったり、通常モードのコード調査を必須にしたりしない。
コードに基づく文書生成・更新の依頼には、以下の通常モード判定を使う。

```dot
digraph mode_detection {
    "Check AGENTS.md exists?" [shape=diamond];
    "Read content" [shape=box];
    "Hand-written?" [shape=diamond];
    "User: keep or discard?" [shape=diamond style=filled fillcolor=orange];
    "extend mode" [shape=box style=filled fillcolor=lightyellow];
    "refresh mode\n(confirm with user)" [shape=box style=filled fillcolor=lightyellow];
    "generate mode\n(discard old, rename)" [shape=box style=filled fillcolor=lightyellow];
    "Check README.md / docs/ exist?" [shape=diamond];
    "generate mode\n(note existing files)" [shape=box style=filled fillcolor=lightyellow];
    "generate mode\n(from scratch)" [shape=box style=filled fillcolor=lightyellow];

    "Check AGENTS.md exists?" -> "Read content" [label="yes"];
    "Read content" -> "Hand-written?";
    "Hand-written?" -> "User: keep or discard?" [label="yes"];
    "User: keep or discard?" -> "extend mode" [label="keep (merge/import)"];
    "User: keep or discard?" -> "generate mode\n(discard old, rename)" [label="discard"];
    "Hand-written?" -> "refresh mode\n(confirm with user)" [label="no / auto-generated"];
    "Check AGENTS.md exists?" -> "Check README.md / docs/ exist?" [label="no"];
    "Check README.md / docs/ exist?" -> "generate mode\n(note existing files)" [label="yes"];
    "Check README.md / docs/ exist?" -> "generate mode\n(from scratch)" [label="no"];
}
```

通常モード確定後、ユーザーに報告して承認を得てからフェーズ 1 に進む。

## New Project Mode

`new-project` 選択時だけ [new-project-mode.md](new-project-mode.md) を読む。
以降の通常モード向けフェーズ・プロンプトは適用しない。同ファイルで参照する共通規則のみ使う。

## Optional Template Convention Adoption

モード確認時に、`project-template` の規約候補も評価するかをユーザーへ確認する。
既定は無効とし、無効時は従来の 4 フェーズを変更せず実行する。

有効時は Phase 1 の後、Phase 2 の前に **Phase 1.5 Convention Assessment** を実行する。
ユーザーが評価・提案だけを求めた場合は `assessment-only` とし、Phase 1.5 の未承認 Proposal を
返して終了する。候補承認、Scratch 書き込み、Phase 2 以降は実行せず、mode は調査文脈としてのみ記録する。

### Template source

1. ユーザーが明示した `project-template/template/` 相当のルート
2. この skill の実体ディレクトリから `../../project-template/template` として解決したパス

上記の順で探索し、実在する最初のパスを使う。symlink 経由で skill を利用している場合は、
skill ディレクトリの実体パスを解決してから相対パスを計算する。

- 読み取り対象は `project-template/template/` 相当のコピー成果物だけとする
- `project-template/AGENTS.md`、`project-template/README.md`、`project-template/docs/` 等の
  コンポーネント保守文書は候補に含めない
- template が見つからない場合はオプション機能だけをスキップし、通常フローは継続する
- 生成するプロジェクト文書から template の絶対パスや `~/.ai-instructions` を参照しない

template ルートからの相対パスとして、規約候補の入口には次を使う:

- `AGENTS.md`: `minimal` / `standard` / `strict` の導入プロファイル判断
- `docs/conventions/README.md`: 規約一覧と削除可否
- `docs/conventions/*.md`: 規約本文
- `docs/conventions/supply-chain/*.md`: 調査で確認した言語・基盤に該当するものだけ

`spec/`、`design/`、`operation/`、`adr/`、`scratch/` の雛形は規約候補ではない。
通常の構成設計で必要と判断した場合だけ参照する。

### Phase 1.5 Convention Assessment

`./convention-evaluator-prompt.md` を使い、Phase 1 の調査結果と template の規約候補を比較する。
主要 conventions の全見出しと、検出した技術に該当する supply-chain の全見出しを inventory 化し、
評価済みまたは根拠付き除外のいずれかを記録する。
候補はファイル単位ではなく **ファイルパス + 見出し**単位で識別し、次の状態に分類する。

| 状態 | 意味 | 後続処理 |
|---|---|---|
| `already-covered` | 既存規約が同等の意味を持つ | 重複導入しない |
| `adopt` | そのまま意味を採用できる | プロジェクトの正本・用語・構成に合わせて導入候補にする |
| `adapt` | 意味は有効だが固有化が必要 | 適応内容を示して導入候補にする |
| `deferred-conflict` | 既存規約・コード・設定と矛盾する | 恒久ファイルを変更せず Scratch レポートへ送る |
| `not-applicable` | 技術・運用上該当しない | 提案から除外する |

- 単に規約が存在しないことは conflict とみなさない
- conflict は既存規約、コード、CI、設定等の具体的なエビデンスを必須とする
- template は候補であり、対象プロジェクトの既存規約を自動的に上書きする権威ではない
- `security.md` と該当する `supply-chain/` は原則と実務手順の依存関係を保つ

### Convention approval gate

評価結果をユーザーへ提示し、`adopt` / `adapt` 候補ごとに採否を確認する。
構造化選択肢機能が利用可能なら優先して使う。

ユーザー判断後、各候補を次のいずれかへ確定する:

- **approved**: writer が導入してよい
- **deferred**: 導入希望はあるが conflict 解消まで保留
- **rejected**: 導入しない
- **already-covered**: 変更不要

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

**破棄確認ゲート (generate モード + 既存 AGENTS.md がある場合のみ)**:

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
旧ファイルの内容はサブエージェントに一切渡さない。コードベースのみを根拠とする。
リネーム後のバックアップファイル先頭には以下の経緯コメントを挿入する:

~~~html
<!-- このファイルは YYYY-MM-DD にユーザー指示により引き継がずバックアップされました。
     生成モード: generate (破棄→再作成)
     新しい AGENTS.md はコードベースのみを根拠に再作成されています。 -->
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
- コードベースのみを根拠に新規作成する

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

```dot
digraph phases {
    rankdir=TB;

    subgraph cluster_ph1 {
        label="Ph.1 Investigation";
        "Dispatch investigator\n(./investigator-prompt.md)" [shape=box];
        "Receive investigation-report" [shape=box];
    }

    subgraph cluster_ph2 {
        label="Ph.1.5 Assessment + Ph.2 Structure Design";
        "Template option enabled?" [shape=diamond];
        "Dispatch convention evaluator\n(./convention-evaluator-prompt.md)" [shape=box];
        "CONVENTION APPROVAL" [shape=diamond style=filled fillcolor=orange];
        "Write ignored conflict report\n(if needed)" [shape=box];
        "Dispatch designer\n(./designer-prompt.md)" [shape=box];
        "Receive structure-proposal" [shape=box];
        "USER APPROVAL" [shape=diamond style=filled fillcolor=orange];
        "User feedback" [shape=box];
    }

    subgraph cluster_ph3 {
        label="Ph.3 Document Generation";
        "For each doc in approved structure" [shape=box];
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

    "Dispatch investigator\n(./investigator-prompt.md)" -> "Receive investigation-report";
    "Receive investigation-report" -> "Template option enabled?";
    "Template option enabled?" -> "Dispatch convention evaluator\n(./convention-evaluator-prompt.md)" [label="yes"];
    "Template option enabled?" -> "Dispatch designer\n(./designer-prompt.md)" [label="no"];
    "Dispatch convention evaluator\n(./convention-evaluator-prompt.md)" -> "CONVENTION APPROVAL";
    "CONVENTION APPROVAL" -> "Write ignored conflict report\n(if needed)";
    "Write ignored conflict report\n(if needed)" -> "Dispatch designer\n(./designer-prompt.md)";
    "Dispatch designer\n(./designer-prompt.md)" -> "Receive structure-proposal";
    "Receive structure-proposal" -> "USER APPROVAL";
    "USER APPROVAL" -> "For each doc in approved structure" [label="approved"];
    "USER APPROVAL" -> "User feedback" [label="rejected"];
    "User feedback" -> "Dispatch designer\n(./designer-prompt.md)";

    "For each doc in approved structure" -> "Dispatch writer\n(./writer-prompt.md)";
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
   writer には対象ファイルの既存全文も渡し、ファイルを直接読ませない
3. **書き込みはメインエージェントのみ**: サブエージェントの出力を確認し、承認ゲート通過後に書き込む。
   conflict report は Convention approval gate 後に限り、検証済みのコミット不可 Scratch へ書ける
4. **モデル選択**:
   - Ph.1 調査: capable (コードベース理解に判断力が必要)
   - Ph.1.5 規約評価: capable (規約と実態の意味比較が必要)
   - Ph.2 設計: capable (最重要フェーズ)
   - Ph.3 生成: standard (仕様が明確なら十分)
   - Ph.4 レビュー: capable (品質判断に判断力が必要)
5. **エスカレーション**: サブエージェントが BLOCKED / NEEDS_CONTEXT を返したら、追加情報を提供して再ディスパッチ。解決しなければユーザーにエスカレーション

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
  ファイルが 3 ファイル以上になる場合はサブディレクトリで整理する。
  推奨ディレクトリ名: `architecture/`, `operations/`, `configuration/`, `testing/`, `integration/`
  (Docs Candidate Assessment の 5 分類に対応。designer がプロジェクト固有の名前に変更可能)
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
- `./convention-evaluator-prompt.md` -- 任意の Ph.1.5 template 規約評価サブエージェント
- `./designer-prompt.md` -- Ph.2 構造設計サブエージェント
- `./writer-prompt.md` -- Ph.3 ドキュメント生成サブエージェント
- `./reviewer-prompt.md` -- Ph.4 レビューサブエージェント
