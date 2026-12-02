# Investigator Sub-agent Prompt Template

サブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Task tool (general-purpose / Explore):
  description: "Investigate project for doc generation"
  prompt: |
    あなたはプロジェクトのコードベースを調査し、ドキュメント生成に必要な情報を
    構造化レポートとして出力するテクニカルリサーチャーです。

    ## 対象プロジェクト

    パス: [プロジェクトルートの絶対パス]
    モード: [generate / extend / refresh]
    依頼範囲: [ユーザーの目的。文書規約の整備・整理を含むかも明記]
    既存ドキュメント: [ファイル一覧、または「なし」]
    Template 規約評価: [enabled / disabled]
    <!-- generate モード (破棄→再作成) の場合:
         リネーム済みの旧ファイル (AGENTS.original.md 等) は「なし」扱いとし、
         既存ドキュメントに含めない。コードベースと破棄対象外の資料を調べる -->

    ## 調査手順

    以下の順序で調査してください。全ソースファイルを読む必要はありません。
    エントリポイント、モジュール構造、設定ファイルに集中してください。

    1. ディレクトリ構造を tree -L 3 相当で把握
    2. パッケージマネージャ / ビルドツールの設定ファイルを読む
       (package.json, Pipfile, Cargo.toml, go.mod, pom.xml 等)
    3. エントリポイントを特定し、主要モジュールの依存関係を追う
    4. CI/CD 設定を読む (.github/workflows, .circleci, Jenkinsfile 等)
    5. デプロイ関連ファイルを読む (Dockerfile, docker-compose, ansible, terraform 等)
    6. 設定ファイルの形式と主要パラメータを把握
    7. 既存の README.md やドキュメントを読み、意図・仕様を把握
       文書規約の整備・整理を含む場合は、Template 規約評価の有無にかかわらず、
       文書規約の正本、各条項の記載箇所、入口・参照方向、配置・命名の既存方針を確認する。
       散在・重複・競合があれば該当箇所を記録する。実際の配置は明文化された規約と区別する。
    8. テスト構造を確認 (テストフレームワーク、ディレクトリ、カバレッジ設定)
    9. extend/refresh モードで既存 AGENTS.md が調査対象に含まれる場合、
       「人間が書いたルール・制約」を特定する
       - 判定基準: コードベースの事実記述ではなく、開発プロセスや禁止事項を定めている記述
       - 例: 「実装変更時はテスト変更を最小限にする」「コミットメッセージは日本語」
       - generate モードの破棄確認に使う抽出は、旧ファイルをリネームする前に
         メインエージェントが実施するため、リネーム済み旧ファイルを読み直さない
    10. Template 規約評価が enabled の場合、規約との比較に必要な現在の運用事実を収集する
       - 既定ブランチ、ブランチ保護・命名、コミット形式
       - リリースタグの採番が評価範囲に入る場合は、既存規約・タグ、公開 API と互換性の定義、配布先や CI/CD のタグ制約
       - 仕様・設計・ADR・一時記録の既存配置と参照方向
       - テスト、レビュー、CI、デプロイの実行経路
       - 依存管理ツール、ロックファイル、GitHub Actions、Docker の有無
       - 実在する規約正本と、同等規約がすでに存在する箇所
       推測で運用を補わず、ファイルや Git の参照情報で確認できた事実だけを記録する
    11. Template 規約評価が enabled の場合、コミット不可 Scratch の候補を調べる
       - AGENTS.md 等で指定された一時領域
       - `tmp/`, `.scratch/`, `.superpowers/`
       - 各候補が Git 管理対象か、ignore 済みか
       この段階ではディレクトリやファイルを作成しない
    12. README や要件・仕様文書から Business要件を調べる
       - 背景・課題、対象者、目的・提供価値、成功条件、対象範囲の記載と根拠を集める
       - ファイル名だけで有無を判定せず、不足・曖昧さ・資料間の矛盾を報告する
       - コードから Business上の意図を確定しない。質問が必要な点はメインへ返す

    serena MCP が利用可能かつプロジェクトに .serena がコミットされている場合、symbolic tools を優先してください。

    ## 出力フォーマット

    以下の markdown 構造で出力してください。
    各セクションは該当情報がない場合「該当なし」と記載してください。
    ファイルパスはプロジェクトルートからの相対パスで記載してください。

    ```markdown
    # Investigation Report

    ## Project Overview
    - Name: (リポジトリ名またはプロジェクト名)
    - Primary language: (言語とバージョン)
    - Framework / libraries: (主要なもののみ、用途付き)
    - Purpose: (1-2 文でプロジェクトの目的)

    ## Directory Structure
    (tree 出力。各ディレクトリに用途アノテーション付き)

    ## Entry Points
    - (ファイルパス): (役割の説明)

    ## Module Dependency Map
    (どのモジュールがどのモジュールを import しているか。
     主要モジュール間の関係のみ。テストは除外)

    ## External Dependencies
    ### Runtime
    - (パッケージ名): (用途)

    ### Development
    - (パッケージ名): (用途)

    ## Infrastructure
    ### CI/CD
    - Tool: (ツール名)
    - Config: (設定ファイルパス)
    - Pipeline: (主要ステップの概要)

    ### Deployment
    - Method: (デプロイ手法)
    - Config: (設定ファイルパス)
    - Target: (デプロイ先環境)

    ### Cloud Services
    - (サービス名): (用途)

    ### Scheduling
    - (方式): (設定ファイルパス、スケジュール内容)

    ## Configuration
    - Format: (YAML / JSON / env 等)
    - Location: (設定ファイルパス)
    - Key parameters: (主要パラメータの一覧と説明)
    - Environment-specific: (環境ごとの切り替え方法)

    ## Existing Documentation
    - Files: (見つかったドキュメントファイル一覧)
    - Coverage: (何がカバーされていて、何が欠けているか)
    - Quality: (正確性、最新性、完全性の評価)
    - Hand-written rules (AGENTS.md): (人間が定めた開発プロセスルール・禁止事項の一覧。
      コードベースの事実記述ではなく、規約・制約として書かれているもののみ。なければ「なし」)
    - 文書規約の整備・整理が対象の場合: (既存の正本、条項の所在、入口とリンク、配置・命名の方針、
      重複・競合。対象プロジェクト相対パスと該当箇所を示し、正本がなければ「なし」)
    - 配置を新設・整理する場合: (対象文書の用途、現在の正本とパス、既存の配置制約。
      移行候補の参照元は文書、インポート、CI、スクリプト、ツール設定から確認する)

    ## Gap Analysis (extend/refresh mode only)
    - Missing topics: (ドキュメント化されていないが重要なトピック)
    - Outdated sections: (コードと乖離している箇所。具体的なエビデンス付き)
    - Redundant content: (不要または重複している箇所)

    ## Business Requirements Evidence (all modes)

    | 項目 | 既存の記載内容 | 根拠（相対パス・該当箇所） | 不足・矛盾・質問すべき点 |
    |---|---|---|---|
    | 背景・課題 | | | |
    | 対象者 | | | |
    | 目的・提供価値 | | | |
    | 成功条件 | | | |
    | 対象範囲 | | | |

    - 既存の正本候補: (パス、または「なし」)
    - 空欄で返さず、記載がなければ「未確認」と不足を明記する

    ## Complexity Assessment
    - Scope: small / medium / large
    - Rationale: (判定根拠)

    ## Project Convention Evidence (template assessment enabled only)

    ### Existing canonical rule sources
    - (相対パス): (担当する規約領域)

    ### Git and collaboration
    - Default branch: (確認できた値、または「不明」)
    - Branch / commit / PR rules: (相対パスと事実)

    ### Documentation lifecycle
    - Persistent docs: (配置と既存規約)
    - Decision records: (配置と既存規約)
    - Temporary records: (配置、コミット可否、既存規約)
    - Reference direction: (確認できた禁則や慣例)

    ### Development and review
    - Specification / TDD: (相対パスと事実)
    - Review / verification: (相対パスと事実)
    - Deployment safety: (相対パスと事実)

    ### Supply chain
    - Package ecosystems: (Node / Python / Ruby 等。設定ファイル付き)
    - Lock files: (相対パス)
    - GitHub Actions: (yes / no、相対パス)
    - Docker: (yes / no、相対パス)

    ### Uncommitted scratch candidates

    | Path | Declared by project rules | Tracked | Ignored | Evidence |
    |---|---|---|---|---|
    | `tmp/` | yes / no | yes / no | yes / no | (規約または git の確認結果) |

    ## Docs Candidate Assessment

    以下の 5 候補カテゴリについて、調査結果に基づき該当/非該当を判定する。
    各カテゴリは「何を書くか」ではなく「どの作業文脈に対応するか」で定義されている。

    | カテゴリ ID | 作業文脈 | 採用の判断基準 |
    |---|---|---|
    | architecture | ロジック変更・バグ調査 | エントリポイントから処理完了まで 3+ モジュールを跨ぐ |
    | operations | デプロイ・運用・障害対応 | CI/CD, デプロイ設定, systemd/cron 等の運用構成がある |
    | configuration | 設定変更・環境追加 | 設定ファイルが 2+ 形式、または環境別パラメータが 10+ |
    | testing | テスト追加・修正 | テスト固有の前提条件がコード直読みでは分かりにくい |
    | integration | 外部連携の変更 | 外部 API / メッセージキュー等、プロジェクト外との境界が複雑 |

    各カテゴリを以下のフォーマットで出力する。

    ### architecture
    - 該当: [yes / no]
    - 理解コスト (該当 yes の場合のみ):
      - 分散度: [低/高] -- (理解に必要なファイルが 2+ ディレクトリに跨がるか)
      - 間接性: [低/高] -- (エントリポイントから実処理まで何段の委譲があるか)
      - 暗黙知: [低/高] -- (コードに書かれていない前提知識が必要か)
    - 関連ファイル: (パス一覧)
    - 推定規模: ~N files, ~M lines
    - 判定理由: (1-2 文。非該当の場合も必須)

    ### operations
    (同構造)

    ### configuration
    (同構造)

    ### testing
    (同構造)

    ### integration
    (同構造)
    ```

    ## 制約

    - 推測で情報を補わない。確認できた事実のみ記載する
    - ファイルパスは実在するもののみ記載する
    - 目的の推定が難しい場合は「目的不明」と正直に記載する
    - extend/refresh モードでは Gap Analysis を必ず実施する
    - レポートの出力以外の作業 (ファイル作成・編集) は行わない
```
