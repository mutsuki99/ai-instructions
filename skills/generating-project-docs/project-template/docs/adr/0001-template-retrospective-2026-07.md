# ADR 0001: テンプレート振り返りレビューの反映方針（A+B+C 適用、D 不採用）

- **Status**: Accepted
- **Date**: 2026-07-17
- **Deciders**: テンプレート整備担当（ロール）
- **Tags**: template, retrospective, conventions
- **Supersedes**: なし

> 本 ADR は project-template リポジトリ**自身**のローカル意思決定記録である（成果物 `template/` にはコピーされない）。
> 元になった振り返りレビュー／比較レポートは `docs/scratch/` の一時記録であり本 ADR 確定後に破棄するため、
> 恒久的に必要な結論・バックログは本文へ転記した（一時記録への参照は禁則のためリンクしない）。

## Context

`template/`（新規プロジェクトへ `cp -a` する汎用ドキュメント/開発規約テンプレート）が一段落したため、
5 観点（構造・一貫性 / 開発プロセス規約 / セキュリティ・サプライチェーン / 運用性・オンボーディング / 外部比較）で
read-only の網羅レビューを実施し、人気公開テンプレートとの比較も行った。

- **サイズ所見**: Markdown 実体 ≈52.7 KB（`du` の 116KB はブロック/symlink による見かけ値）。日本語の多バイト膨張
  （実測 1.37×）と密度圧縮（0.70×）を正規化した英語等価は ≈38 KB。同種バンドル cookiecutter-data-science docs(44.9KB)
  の約 85% で、**「巨大」ではなく守備範囲の広さ（約 10 トピック）に由来**する。→ サイズ削減は目的化しない。
- **主要な欠陥**: (高) 削除で入口リンクが壊れるのに手当て指示が無い / プレースホルダ検査が日本語を検出できず docs も
  素通り / Ruby の「ハッシュ一致検証」が実際は lockfile 固定でハブ原則を満たさない。(中) TDD 節の自己矛盾、
  レビュー受け入れ用の重大度スケール未定義、削除可否/SSOT の分散、サプライチェーンの網羅ギャップ、開発規約の定番項目欠落、
  `.gitignore` の Node 偏重。

## Decision

- 修正の重大度 [高]（A）・[中]（B）・[低]（C）を**適用する**。適用内容は各コミットおよび `template/` 各ファイルに反映。
- 外部比較由来の拡張提案（D）は**採用しない**。テンプレートの自由度とのトレードオフであり、各プロジェクトの裁量に委ねる（下記 D 節に候補と出典を記録として残す）。
- サイズは適正と判断し、縮小自体は目標にしない。削減するなら security＋supply-chain クラスタ（英語等価 ≈12KB / 全体の 31%、
  既に minimal で任意）を第一候補とする。

### 適用済み（A+B）の要点
- A: 削除連鎖の手当て（AGENTS §6：削除後にリンク実在を機械確認 / conventions/README）、プレースホルダ検査を `<[\w-]+>` へ是正（日本語対応かつコメント・例文を誤検出しない）、Ruby ② を CHECKSUMS ベースへ。
- B: TDD 文言修正、レビュー重大度スケール追加、SSOT 寄せ（scratch チェック一元化・communication の minimal 扱い統一・§4↔§3 権威明記）、
  サプライチェーン補強（lockfile 差分レビュー / `npm audit signatures` / Actions のインジェクション・最小権限）、
  開発規約補填（テスト粒度・エラーハンドリング）、`.gitignore` の言語中立化。
- C: `git.md` の既定ブランチ汎用化、秘匿情報の定義を SSOT 化（正本は `documentation.md`）、`*-template.md` の原本識別規約、
  `review.md` の見出し採番統一、uv の sdist 回避（wheel 優先）。Bundler フラグの config 形式統一は B の Ruby 改訂で吸収済み。

## Consequences

- 削除運用時のリンク切れ事故と、埋め忘れ検知漏れ（日本語プレースホルダ）が解消される。
- Ruby のサプライチェーン手順がハブ原則（ハッシュ一致必須）と整合する。
- レビュー受け入れゲートが重大度定義を持ち機能する。
- リリース運用（SemVer/CHANGELOG）・OSS community health files・他エージェント相互運用・利用者向けドキュメント層・
  物理骨格例（＝D）は当時のテンプレートに含めなかった。候補と出典は D 節に記録した。

2026-12-02 に、テンプレートの Git 規約へリリースタグの採番方針を追加した。現行方針は [Git 運用規約 §7](../../template/docs/conventions/git.md#7-リリースタグの採番) を参照。

## 適用済みの追補（C: レビュー由来 [低]）

- `git.md` の `git branch --merged` を `<default-branch>` に汎用化。
- 秘匿情報の定義を SSOT 化。**正本は `documentation.md`**（常駐＝どのプロファイルでも残す層のため。
  `security.md` は依存管理を行わなければ削除可なので正本に置かない）。`security.md` / ADR / 引継ぎ書はこの定義を参照する。
- `*-template.md` の原本識別規約（原本はプレースホルダを残して保管し、使うときはコピーして埋める）を `documentation.md` に明記。
- `review.md` の見出し採番を他規約と統一。
- uv の sdist 回避（wheel 優先）を追記し、エコシステム間の深さを揃えた。
- Bundler フラグの config 形式統一は B の Ruby 改訂（②を CHECKSUMS ベース化）で対応済み。

## 不採用（D: 外部比較由来）

テンプレートの自由度とのトレードオフのため**採用しない**。各プロジェクトが必要に応じて追加する。候補と出典は記録として残す:

1. リリース運用の一気通貫（Conventional Commits → SemVer → Keep a Changelog）。
2. OSS community health files（LICENSE / CONTRIBUTING / CODE_OF_CONDUCT(Contributor Covenant) / 脆弱性報告 SECURITY / issue・PR テンプレ）。
3. マルチエージェント相互運用（`AGENTS.md` をベースに Cursor `.mdc` / Copilot `copilot-instructions.md` を薄く重ねる）。
4. 利用者(製品)向けドキュメント層（Diátaxis 4 象限）。
5. プロファイル別の最小物理骨格例（`src/` `tests/` 最小 CI）。

## References

### サイズ正規化の測定方法（後から再現するため）
- 自テンプレートの実体は `template/**/*.md` の UTF-8 バイト合計（`CLAUDE.md` はシンボリックリンクのため二重計上しない）。
- 言語差は、同一内容の Conventional Commits 仕様 英語版 `content/v1.0.0/index.md` と 日本語版 `index.ja.md` を
  実測して較正した（JA/EN バイト比 ≈1.37、文字数比 ≈0.70）。英語等価 = 実バイト ÷ 1.37。
- 比較対象のサイズは GitHub Contents API の `size`（バイト厳密）を採用。各リポジトリの既定ブランチを 2026-07 に取得した値であり、
  厳密な再現には対象リポジトリ内パス・commit SHA・取得日を併記して再取得する（例: cookiecutter-data-science docs ≈44.9KB は `docs/docs/*.md` 合計）。
- 本 ADR 記載の比較値（≈38KB / ≈44.9KB 等）はいずれも**概算値**であり、意思決定には絶対値ではなく大小関係のみを用いる。

### 外部比較の出典（採用時に再確認する。時点により変動しうる）
- AGENTS.md: https://agents.md
- Diátaxis: https://diataxis.fr ／ Divio: https://docs.divio.com/documentation-system/
- standard-readme: https://github.com/RichardLitt/standard-readme
- Keep a Changelog: https://keepachangelog.com/en/1.1.0/
- Conventional Commits: https://www.conventionalcommits.org/en/v1.0.0/ ／ SemVer: https://semver.org/
- MADR: https://adr.github.io/madr/ ／ ADR 総覧(Nygard 他): https://github.com/joelparkerhenderson/architecture-decision-record
- cookiecutter-data-science: https://cookiecutter-data-science.drivendata.org/
- GitHub community health files: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file
- Contributor Covenant: https://www.contributor-covenant.org/version/2/1/code_of_conduct/
- Google eng-practices: https://google.github.io/eng-practices/ ／ 12-Factor: https://12factor.net/
