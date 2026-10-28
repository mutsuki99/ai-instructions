# AGENTS.md（プロジェクト開発ルール）

> このファイルは **AI エージェント向けのエントリポイント**です。
> `CLAUDE.md` は本ファイルへのシンボリックリンクです。
> 詳細な規約は `docs/` 配下に置き、本ファイルからは **`docs/` を参照する一方向**とします
> （`docs/` 側からこのファイルを参照しないこと。理由は `docs/conventions/documentation.md`）。

## 1. プロジェクト概要

<!-- このプロジェクト固有の説明をここに書く。例: 目的・主要コンポーネント・技術スタック -->

- プロジェクト名: `<project-name>`
- 目的: `<one-line-purpose>`
- 主要構成: `<components-overview>`

## 2. プロジェクト固有コマンド

AI が最初に参照する正規コマンドをここに集約する。
未提供のコマンドはプレースホルダのまま残さず、`なし` または理由を書く。

| 用途 | 正規コマンド | 備考 |
| --- | --- | --- |
| setup | `<setup-command>` | 依存インストール・初期化 |
| lint | `<lint-command>` | 静的解析・フォーマット確認 |
| test | `<test-command>` | 主要テスト |
| build | `<build-command>` | 成果物生成・型チェック等 |
| run | `<run-command>` | ローカル起動 |

## 3. 導入プロファイル

プロジェクト規模に合わせて規約の重さを調整する。
迷う場合は `standard` から始め、運用しながら削る。

| プロファイル | 想定 | 残すもの | 任意にしやすいもの |
| --- | --- | --- | --- |
| minimal | 小規模・短期・個人開発 | README、AGENTS、`documentation.md`、`git.md`、`development.md` | 詳細 spec、design、ADR、多層 review、サプライチェーン security、`communication.md` |
| standard | 通常のチーム開発 | 主要 conventions 一式、必要な spec/design/ADR | security の詳細運用、重い review 手順 |
| strict | 長期運用・高リスク変更を含む開発 | conventions 一式、spec/design/ADR、review、security | 原則なし。削る場合は理由を ADR 等に残す |

## 4. 常駐ルール（必ず守る要点）

ここには毎タスクで参照する要点を置く。詳細は各規約ドキュメントを参照。

- 品質優先度・ドキュメント・Git・秘匿情報などの核は常に守る。
- 規約の**詳細ファイルだけ**削除した場合（例: `communication.md`）は、その行のリンクだけ外し、要点は残す。
- 規約自体を**採用しない**場合（例: 多層レビュー・サプライチェーンを導入しない）は、該当項目ごと外す。

削除の手当ては §6、プロファイル別の残す/削るは §3。

- **品質優先度**（トレードオフ時の順位）: セキュリティ ＞ 正しさ ＞ 保守性 ＞ 速度。
  → 詳細: [docs/conventions/development.md](docs/conventions/development.md)
- **ドキュメント**: 3 層分類（永続化 / 意思決定 / 一時記録）に従って必要な記録を配置し、層をまたぐ参照禁則を守る。保存・commit・削除は分類だけで決めず、目的・許可・必要性に合わせる。
  → 詳細: [docs/conventions/documentation.md](docs/conventions/documentation.md)
- **言語・表記**: 技術用語を機械的に直訳しない（定着訳 → 説明訳 → カタカナ → 原語併記の順で選ぶ）。
  → 詳細: [docs/conventions/communication.md](docs/conventions/communication.md)
- **Git**: `main` へ直接 push しない。作業ブランチは `type/scope` 形式。linked worktree では現在の
  worktree 配下だけを編集する。コミットは Conventional Commits（日本語）。
  → 詳細: [docs/conventions/git.md](docs/conventions/git.md)
- **ローカル指示**: 通常のプロジェクト指示を読んだ後、最初の実質的アクション前に
  `CLAUDE.local.md` を探索する。現在の worktree に無い場合は同一リポジトリの元 checkout も確認し、
  最初に見つけたものを通常のプロジェクト規約を置換しない非公開の補足指示として read-only で読む。
  不在時は内容を推測せず、ローカル固有値をコミット可能な成果物へ転記しない。
  → worktree への引継ぎと管理: [docs/conventions/git.md](docs/conventions/git.md)
- **開発フロー**: 仕様・計画の記録と検証の深さは変更の意味・影響・リスクに合わせる。振る舞いや契約を変える場合は期待結果に合う検証を行い、再現可能なバグは修正前の再現確認と修正後の回帰確認を対応させる。未確認・未検証を成功扱いしない。軽微な誤記訂正に仕様書や実装テストを一律に求めない。コードコメントは最小限にし「なぜ(WHY)」に限る（仕様・背景は `docs/` へ）。
  → 詳細: [docs/conventions/development.md](docs/conventions/development.md)
- **レビュー**: 重要変更では実影響・リスク・完了条件に応じ必要な確認観点を選ぶ。独立レビュー・実測・配線追跡は観点例で、未確認・残件は根拠とともに報告する。重大度尺度やsummaryは初期例とし、未解決事項は実影響・完了条件に照らして判断する。固定欄や全層通過を一律に要求しない。
  → 詳細: [docs/conventions/review.md](docs/conventions/review.md)
- **秘匿情報**（常駐・プロファイル不問）: 認証情報・秘密鍵・個人情報などを、コード・永続化ドキュメント・ADR・コミット可の `docs/scratch/` に混入させない。
  → 定義・詳細: [docs/conventions/documentation.md](docs/conventions/documentation.md)
- **サプライチェーン**（任意導入）: 依存の追加・更新はサプライチェーンポリシーに従う。
  → 詳細: [docs/conventions/security.md](docs/conventions/security.md)

## 5. ドキュメント索引

- ドキュメント全体の地図と読み順: [docs/README.md](docs/README.md)
- 規約一覧: [docs/conventions/README.md](docs/conventions/README.md)
- 意思決定記録(ADR): [docs/adr/README.md](docs/adr/README.md)

## 6. このテンプレートの使い方（初期セットアップ後に削除可）

1. §1 のプレースホルダを埋める。
2. §2 の正規コマンドを埋める（未提供なら `なし` と理由を書く）。
3. `.gitignore` と `.worktreeinclude` を合わせて見直す。`.gitignore` は初期値を基に、必要な生成物・キャッシュ・
   ローカル秘密情報だけを追加する。`.worktreeinclude` の初期値は `CLAUDE.local.md` のみとし、
   worktree に必要かつ安全に複製できる Git 管理外ファイルだけをプロジェクト判断で追加する。
   巨大な汎用 ignore や include を丸ごと貼らない。
4. `minimal` / `standard` / `strict` の導入プロファイル（§3）を選び、不要な層・規約を削除する。
   削除可否は各 README（規約は [docs/conventions/README.md](docs/conventions/README.md)、層は [docs/README.md](docs/README.md)）に従う。
   **削除したら、それを指す入口も同時に更新する**:
   - §4 常駐ルールの該当行、§5 索引の該当リンク、[docs/README.md](docs/README.md) の層マップ・読み順から、削除した規約・層への参照を外す。
   - `docs/conventions/security.md` と `docs/conventions/supply-chain/` は一体（supply-chain は security.md を参照）。どちらかを消すなら両方消す。
   - 仕上げに、相対リンクがリンク元基準で実在するかを機械確認する（ファイル・ディレクトリ削除の取りこぼしを検出。
     出力があれば未処理の参照。`python3` が無ければ任意のリンクチェッカで代替してよい）。
     対象は**単純なインライン相対リンク**（任意でタイトル・アンカー・山括弧囲みパスに対応）。コードフェンス・インラインコード内の
     例は除外し、絶対パス・プロジェクト外への参照は不正として検出する。参照形式 `[a][id]` や生 HTML、アンカー先の有無は
     検査しない（内部リンクはインライン形式に統一する。documentation.md §3）:

     ```sh
     python3 - <<'PY'
     import re, glob, os, sys
     from urllib.parse import urlsplit
     root = os.path.realpath('.')
     bad = 0
     for f in glob.glob('**/*.md', recursive=True):
         in_fence = False
         for i, line in enumerate(open(f, encoding='utf-8'), 1):
             if line.lstrip().startswith('```'):
                 in_fence = not in_fence
                 continue
             if in_fence:
                 continue
             scan = re.sub(r'(`+)(.+?)\1', '', line)         # drop inline code spans (任意長のバッククォート)
             for raw in re.findall(r'\]\(([^)]+)\)', scan):
                 t = raw.strip()
                 if not t:
                     continue
                 if t.startswith('<') and '>' in t:
                     t = t[1:t.index('>')]
                 else:
                     t = t.split(None, 1)[0]                 # drop optional "title" (空白/タブ)
                 t = t.split('#')[0]                         # drop anchor
                 if not t:
                     continue
                 u = urlsplit(t)
                 if u.scheme or u.netloc:                    # external: http(s), mailto:, //host
                     continue
                 if os.path.isabs(t):
                     print(f'{f}:{i} -> {raw} (絶対パス)'); bad = 1; continue
                 target = os.path.realpath(os.path.join(os.path.dirname(f), t))
                 if os.path.commonpath([root, target]) != root:
                     print(f'{f}:{i} -> {raw} (プロジェクト外)'); bad = 1; continue
                 if not os.path.exists(target):
                     print(f'{f}:{i} -> {raw}'); bad = 1
     sys.exit(bad)
     PY
     ```
5. この §6 自体も削除対象なので、最終確認時は README と AGENTS の初期プレースホルダが残っていないか確認する。
   パターンは山括弧で囲んだトークンを拾う（日本語も対象。`<!-- -->` コメントや `<...>` 例文は拾わない）。

   ```sh
   rg -n '<[\w-]+>' README.md AGENTS.md
   ```

6. ヒットがなければ README / AGENTS のセットアップは完了。`docs/` 配下の ADR / Runbook などにある `<...>` は、
   各テンプレートを**コピーして使うとき**に埋める。埋めたら、その**コピー先ファイルを個別に**確認する
   （原本の `*-template.md` はプレースホルダを残すため対象外。規約ドキュメントの `<...>` は説明・
   プロジェクト設定値なので一律には消さない）:

   ```sh
   rg -n '<[\w-]+>' 埋めたファイル.md
   ```
