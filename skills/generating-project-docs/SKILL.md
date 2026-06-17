---
name: generating-project-docs
description: Use when a project lacks documentation (no AGENTS.md, minimal README only) and needs docs generated from codebase, or when existing docs need extending or refreshing
---

# Generating Project Docs

コードベースを解析し、AI エージェント向け (AGENTS.md) と人間向け (README.md) のドキュメント一式を日本語で生成・拡充するスキル。

4 フェーズをサブエージェントで実行し、メインエージェントがオーケストレーションとユーザー承認ゲートを担う。

## When to Use

- プロジェクトにドキュメントがない、または簡易 README のみ
- 既存ドキュメントが古い、不完全、コードと乖離している
- AI エージェントが初見で作業できる AGENTS.md が欲しい

## Mode Detection

スキル起動時、対象プロジェクトのルートを検査してモードを決定する。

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

モード確定後、ユーザーに報告して承認を得てからフェーズ 1 に進む。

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
        label="Ph.2 Structure Design";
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
    "Receive investigation-report" -> "Dispatch designer\n(./designer-prompt.md)";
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

1. **コンテキストはテキスト貼り付け**: サブエージェントにファイルを読ませない。必要な情報は全てプロンプトに含める
2. **モデル選択**:
   - Ph.1 調査: capable (コードベース理解に判断力が必要)
   - Ph.2 設計: capable (最重要フェーズ)
   - Ph.3 生成: standard (仕様が明確なら十分)
   - Ph.4 レビュー: capable (品質判断に判断力が必要)
3. **エスカレーション**: サブエージェントが BLOCKED / NEEDS_CONTEXT を返したら、追加情報を提供して再ディスパッチ。解決しなければユーザーにエスカレーション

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

- `./investigator-prompt.md` -- Ph.1 調査サブエージェント
- `./designer-prompt.md` -- Ph.2 構造設計サブエージェント
- `./writer-prompt.md` -- Ph.3 ドキュメント生成サブエージェント
- `./reviewer-prompt.md` -- Ph.4 レビューサブエージェント
