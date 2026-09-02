---
name: pr-review-loop
description: Use when two AI agents take turns on a pull request - one reviewing and posting findings, the other responding and fixing - and the exchange should continue automatically until the reviewing agent judges it green
---

# PR Review Loop

2 つの AI エージェントが PR 上でレビューと対応を往復し、reviewer 役が Green と判定するまで
自走させるスキル。役割はツールに固定せず起動時に割り当てるため、reviewer と responder が
逆転する構成でも同じ手順を使う。

デッドロックを構造的に防ぐことを設計の中心に置く。ラウンド番号やマーカーの記帳は行わず、
ターンは毎回 PR の現在状態から導出する。

## When to Use

- 実装した PR を別のエージェントに総合レビューさせ、指摘対応まで往復させたい
- レビュー結果と対応履歴を PR 上に残したい
- 双方のエージェントを人が仲介せずに収束させたい

## When NOT to Use

- 単発のレビュー結果だけが欲しい（`topics/dev/review.md` の T-4 を直接適用する）
- 対象 PR が未作成、または対象が自分の直前の変更のみ（T-1 / T-3 で足りる）
- 人間のレビュアーが主体で、AI の往復が議論を妨げる場合
- 片方のエージェントしか稼働できない場合（往復が成立しない）

## グローバル規約に委ねる部分

以下は本スキルでは再定義しない。重複させず、必要なら参照する。

| 対象 | 正本 |
|---|---|
| レビュー観点・トリガー・指摘の範囲と受領 | `topics/dev/review.md`（T-4 / C-1〜C-6 / 原則 6・7） |
| 結果の提示形式 | `topics/dev/review-summary.md` |
| AI 作成の明記・PR コメント運用・URL 報告 | `topics/ops/pr-issue.md` |
| 監視 arming 前の検証・停止境界・未達通知 | `topics/agent/monitoring-signal-precheck.md` |
| 想定外時の中断・報告 | `topics/agent/safety.md` C |
| 必要十分な実装の判断基準 | `topics/dev/sdd.md`（YAGNI / KISS） |

## Phase 0: 役割割り当て

1. 対象 PR 番号を確認する。未指定ならユーザーへ確認する。
2. 自分の役割を決める。ユーザー指示があればそれに従う。無ければ **その PR の変更を実装した
   エージェントを responder、もう一方を reviewer** とする。判断できなければユーザーへ確認する。
3. 自分の AI 署名を確認する（`topics/ops/pr-issue.md` §AI 作成の明記）。これが自分の投稿の
   識別子になるため、全コメントに必ず付ける。
4. 相手側へ渡すキックオフ文を出力する（§キックオフ文）。
5. 役割別手順を読む。reviewer は `reviewer-prompt.md`、responder は `responder-prompt.md`。

## 共通プロトコル

### 判定権

- Green / Red の判定権は **reviewer 役だけ**が持つ。responder は自己判断で完了としない。
- reviewer は概要コメントの 1 行目を `GREEN` または `RED` から始める。
- responder はこの語だけを終了判定に使い、本文の語調から Green を推測しない。

### ターン判定（記帳しない）

- PR の最新コメントに付いている AI 署名が **自分以外** なら自分のターン。
  **自分の署名** なら相手待ち。
- ラウンド番号・マーカー・カウンタは持たない。毎回 PR の現在状態から導出する。
- 両エージェントが同一の GitHub アカウントで投稿する場合、投稿者では区別できない。
  識別には AI 署名だけを使う。
- AI 署名が無い（＝人間の）コメントが最新の場合は **ループを止めてユーザーの指示を待つ**。
  宛先を推測して往復を続けない（`topics/agent/safety.md` C）。

### ターン完了の合図

1 ラウンドの出力は複数のコメントに分かれる。相手が投稿途中の状態に反応して走り出すのを
防ぐため、各ラウンドは **最後に通常 PR コメントを 1 件** 投稿して締める。

- reviewer の合図は `GREEN` / `RED` で始まる概要コメント。responder はインラインコメントだけが
  現れた時点では動かず、概要コメントの投稿を待つ。
- responder はインラインへ個別返信してもよいが、最後に必ず通常 PR コメントを投稿して締める。
- 相手の合図コメントが現れていない間は、署名が相手のものでも自分のターンとして扱わない。

### 監視

> 間隔と上限は `[default]` 扱い。ユーザー指示・プロジェクト規約で上書きしてよい。

- 監視対象は対象 PR の新規コメント（通常コメントとインラインレビューの両方）。
  push は判定に使わない。
- 間隔 3 分。**自分の最終投稿から 60 分間**、相手の署名が付いた新規コメントが現れなければ停止。
- 取得漏れを防ぐため日時フィルタは広めに取り、通常コメント・インラインコメント・
  レビュー本文をすべて対象にする。片方だけの取得で判定しない。
- 停止時は「どちらのターンで止まったか」「最後に観測したコメント」「未解消の指摘」を
  添えてユーザーへ通知する。

### 収束しない場合

- 同じ指摘が 2 往復しても収束しない場合は往復を続けず、対立点を要約してユーザーへ判断を仰ぐ。
- 一方が指摘の妥当性を否定し、他方が維持する状態が続くのは収束不能として扱う。

## キックオフ文

最初に起動した側は、相手側エージェントへ貼り付けるキックオフ文を出力する。
相手が本スキルを持つ場合は起動指示だけでよい。

```text
PR #<番号> で pr-review-loop を <reviewer|responder> 役として開始してください。
（本スキル未導入の場合: ~/.ai-instructions/skills/pr-review-loop/SKILL.md と
 <reviewer-prompt.md|responder-prompt.md> を読んでから開始してください）
```

## Phase Flow

```dot
digraph pr_review_loop {
    rankdir=TB;
    "Ph.0 役割割り当て" [shape=box];
    "自分のターンか?\n(最新コメントの AI 署名)" [shape=diamond];
    "reviewer: レビュー + 指摘投稿" [shape=box];
    "responder: 対応 + 返信投稿" [shape=box];
    "GREEN?" [shape=diamond];
    "監視 (3分間隔)" [shape=box];
    "STOP: ユーザーへ通知" [shape=box style=filled fillcolor=orange];
    "完了: ユーザーへ通知" [shape=box style=filled fillcolor=lightgreen];

    "Ph.0 役割割り当て" -> "自分のターンか?\n(最新コメントの AI 署名)";
    "自分のターンか?\n(最新コメントの AI 署名)" -> "監視 (3分間隔)" [label="相手待ち"];
    "自分のターンか?\n(最新コメントの AI 署名)" -> "reviewer: レビュー + 指摘投稿" [label="自分 / reviewer"];
    "自分のターンか?\n(最新コメントの AI 署名)" -> "responder: 対応 + 返信投稿" [label="自分 / responder"];
    "自分のターンか?\n(最新コメントの AI 署名)" -> "STOP: ユーザーへ通知" [label="人間コメントが最新"];
    "reviewer: レビュー + 指摘投稿" -> "GREEN?";
    "GREEN?" -> "完了: ユーザーへ通知" [label="yes"];
    "GREEN?" -> "監視 (3分間隔)" [label="no"];
    "responder: 対応 + 返信投稿" -> "監視 (3分間隔)";
    "監視 (3分間隔)" -> "自分のターンか?\n(最新コメントの AI 署名)" [label="新規コメント"];
    "監視 (3分間隔)" -> "STOP: ユーザーへ通知" [label="60分無反応 / 収束不能"];
}
```

## 完了時

- reviewer は Green を出したうえでユーザーへ通知する。
- responder は Green を観測したらループを終了し、対応内容の要約をユーザーへ報告する。
- 双方とも PR の URL を応答に含める（`topics/ops/pr-issue.md` §完了報告）。
