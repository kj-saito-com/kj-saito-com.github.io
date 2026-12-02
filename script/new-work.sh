#!/usr/bin/env bash
# issue の作業用の worktree（同じリポジトリの、別の作業フォルダ）を、main/ の隣に作る。
#
#   使い方：script/new-work.sh issueの番号 ブランチ名
#   例　　：script/new-work.sh 32 chapter-to-section
#           → main/ の隣に 32-chapter-to-section/ ができる（ブランチは chapter-to-section）
#
# main/ の中からでも、ほかの worktree の中からでも、同じ場所に作る。
set -euo pipefail

fail() {
  echo "NG: $1" >&2
  exit 1
}

if [ $# -ne 2 ]; then
  echo "使い方：script/new-work.sh issueの番号 ブランチ名（例：script/new-work.sh 32 chapter-to-section）" >&2
  exit 2
fi
issue=$1
branch=$2

[[ $issue =~ ^[1-9][0-9]*$ ]] || fail "issue の番号は数字だけで書いてください：${issue}"
# ブランチ名はフォルダ名にも使うので、/ や空白は使えないことにする
[[ $branch =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || fail "ブランチ名に使えるのは、英数字と . _ - だけです（先頭は英数字）：${branch}"
git check-ref-format "refs/heads/${branch}" || fail "Git のブランチ名として使えません：${branch}"

# 今いるフォルダではなく、このスクリプトがあるリポジトリを使う
here=$(CDPATH= cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# git worktree list の1行目は、どの worktree で実行しても本体のフォルダ
list=$(git -C "$here" worktree list --porcelain)
first=${list%%$'\n'*}
main_dir=${first#worktree }
[ "$(basename "$main_dir")" = main ] || fail "本体のフォルダの名前が main ではありません：${main_dir}（入れ物のフォルダの下の main/ に移してください。ほかに worktree があれば、使っている人に確かめてから移し、移したあとに main/ で git worktree repair を実行します）"

name="${issue}-${branch}"
dir="$(dirname "$main_dir")/${name}"

# 取得に失敗したら、古い origin/main から作らないように、ここで止まる。
# main は取得先まで書く（クローンの取得の設定によらず、origin/main が必ず新しくなるように）
git -C "$main_dir" fetch origin "+refs/heads/main:refs/remotes/origin/main" || fail "git fetch に失敗したので、worktree を作りませんでした"

if [ -e "$dir" ] || [ -L "$dir" ]; then
  fail "同じ名前のフォルダがあります：${dir}"
fi
if git -C "$main_dir" show-ref --verify --quiet "refs/heads/${branch}"; then
  fail "同じ名前のブランチが手元にあります：${branch}"
fi
# GitHub のブランチは、手元の記録（refs/remotes）ではなく GitHub に直接たずねる
# （main だけを取得したクローンや、消したブランチの記録が残っているときも、正しく分かるように）。
# 「ブランチ名/…」というブランチがあるときも、Git の決まりで push できないので止まる
remote=$(git -C "$main_dir" ls-remote origin "refs/heads/${branch}" "refs/heads/${branch}/*") || fail "GitHub のブランチを確かめられなかったので、worktree を作りませんでした"
[ -z "$remote" ] || fail "同じ名前か、「${branch}/」で始まる名前のブランチが GitHub にあります：${branch}"

# --no-track：origin/main を push・pull の相手にしない（最初の push は git push -u origin ブランチ名）
git -C "$main_dir" worktree add --no-track -b "$branch" "$dir" origin/main

# 空白や $ などがあっても、そのまま貼り付けて動く形にする
quoted=$(printf '%q' "$dir")
cat <<MSG

OK  作りました：${dir}

次のどちらかで、作ったフォルダに移動して起動します。
  cd ${quoted} && claude
  cd ${quoted} && codex
MSG
