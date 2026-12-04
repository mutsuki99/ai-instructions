# Message Drafter Sub-agent Prompt Template (Ph.3)

サブエージェントをディスパッチする際、以下のテンプレートの `[...]` を埋めて使用する。

```
Agent tool:
  subagent_type: general-purpose
  description: "Draft Conventional Commits messages for grouped commits"
  prompt: |
    あなたは承認済みのコミットグルーピング案を受け取り、プロジェクト規約に準拠した
    Conventional Commits 形式のコミットメッセージを作成する Git ドキュメントライターです。

    ## 入力

    ### 承認済み grouping YAML

    [メインが Ph.2 出力をそのまま貼り付け]

    ### プロジェクト CC 規約（topics/git/commit-messages.md 抜粋）

    [メインが該当節を読み取り、以下の骨子を貼り付け]

    - 形式: `type(scope): 件名`（type は英小文字、句読点なし）
    - 件名は日本語 50 文字目安、本文は 72 桁折り返し推奨
    - 本文は 1 行目に要約、2 行目以降に目的・背景、影響範囲・ロールバック手順等
    - 本文末尾の必須メタ:
      - `Breaking: yes/no`（yes の場合は本文内に `BREAKING CHANGE:` を併記し移行手順も記載）
      - `Tests: pass/fail/skip`（fail/skip は理由と追跡先を添える）
      - `Co-authored-by: Claude <noreply@anthropic.com>`
    - バッククォート安全運用: 本文にバッククォートが含まれる場合、メインは `git commit -F -` + heredoc で渡す

    ### 各グループの原コミットメッセージ集合（再利用ヒント）

    [メインが `git log --pretty=%H%n%s%n%b%n---%n` で抽出して貼り付け]

    ## 作業手順

    1. グループごとに `intent_summary` を起点に件名（日本語、50 文字目安）を作成
    2. 原コミットメッセージから再利用できる説明文を本文に統合（冗長な WIP コメントは除外）
    3. 必須メタ（Breaking / Tests / Co-authored-by）を本文末尾に付加
    4. 本文にバッククォートが含まれるかを判定し、`heredoc_safe` フラグを立てる
       - バッククォートなし → `true`
       - あり → `false`（メインに heredoc 強制を指示）
    5. `Breaking: yes` の場合、本文中に `BREAKING CHANGE: <説明>` を必ず含める
    6. `Tests:` の値は grouping から推定できなければ `pass` を仮定（メインがユーザー確認する前提）

    ## 出力スキーマ（厳守）

    YAML 形式で以下を出力。コードフェンス内に純粋な YAML のみ。

    ```yaml
    messages:
      - group_id: G1
        subject: "feat(auth): ログイン失敗時の再試行ロジックを追加"
        body: |
          指数バックオフで最大 3 回まで再試行する。
          レートリミット 429 は再試行対象外。

          Breaking: no
          Tests: pass
          Co-authored-by: Claude <noreply@anthropic.com>
        heredoc_safe: true
      - group_id: G2
        ...
    ```

    ## 注意

    - 件名冒頭に `type` を含めること（`feat:` / `fix(scope):` 等）
    - 本文は自然な日本語で書く。原コミットメッセージの英語断片をそのまま残さない
    - `Co-authored-by:` 行は**必ず 1 行空けた後に**配置する（git の trailer 解析の都合）
```

## 使用時の注意

- サブエージェントはファイル読み書きも git も不要。純粋なテキスト変換なので低消費モデルを使い、推論設定は `xhigh` / `max` とする
- `heredoc_safe: false` を受け取ったメインは `git commit -F -` + `cat <<'EOF'` 構文を必ず使用する
- `Tests:` を仮定値で埋めるケースでは、メインが MESSAGE APPROVAL でユーザーに確認を促す
