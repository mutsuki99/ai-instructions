# CLAUDE.md (User memory entrypoint)

# Core は常駐で読み込む
@~/.ai-instructions/core.md

# 常に守らせたい“強いルール”は起動時に import する（必要に応じて削減してOK）
@~/.ai-instructions/topics/security-deps.md
@~/.ai-instructions/topics/git-workflow.md
@~/.ai-instructions/topics/sdd.md
@~/.ai-instructions/topics/context-integrity.md
@~/.ai-instructions/topics/tdd.md
@~/.ai-instructions/topics/deploy.md

# 作業開始前の preflight（明示）
# - ファイル編集前に `git branch --show-current` で現在ブランチを確認する
# - `main` / `master` または今回タスクと不一致のブランチなら、作業ブランチを作成して切り替える
# - 作業ブランチは `main` / `master` / 指定リリースブランチの最新コミットから作成する（作成前に `fetch` + `pull --ff-only`）
# - `git push` 直前にリモート `main` / `master` の更新有無を確認し、更新があれば rebase + conflict 解消後に push

# 重めの詳細は必要時にオンデマンド参照（import してもよい）
# @~/.ai-instructions/topics/pr.md
# @~/.ai-instructions/topics/macos-colima.md
# @~/.ai-instructions/topics/input-noise.md
# @~/.ai-instructions/topics/chinese-mix.md
