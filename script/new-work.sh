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
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# git worktree list の1行目は、どの worktree で実行しても本体のフォルダ
list=$(git -C "$here" worktree list --porcelain)
first=${list%%$'\n'*}
main_dir=${first#worktree }
[ "$(basename "$main_dir")" = main ] || fail "本体のフォルダの名前が main ではありません：${main_dir}（入れ物のフォルダの下の main/ に移してください）"

name="${issue}-${branch}"
dir="$(dirname "$main_dir")/${name}"

# 取得に失敗したら、古い origin/main から作らないように、ここで止まる。
# --prune は、GitHub で消したブランチの記録を手元からも消す（同じ名前があると間違えないように）
git -C "$main_dir" fetch --prune origin || fail "git fetch に失敗したので、worktree を作りませんでした"

if [ -e "$dir" ] || [ -L "$dir" ]; then
  fail "同じ名前のフォルダがあります：${dir}"
fi
for ref in "refs/heads/${branch}" "refs/remotes/origin/${branch}"; do
  if git -C "$main_dir" show-ref --verify --quiet "$ref"; then
    fail "同じ名前のブランチがあります：${ref}"
  fi
done

# --no-track：origin/main を push・pull の相手にしない（最初の push は git push -u origin ブランチ名）
git -C "$main_dir" worktree add --no-track -b "$branch" "$dir" origin/main

cat <<MSG

OK  作りました：${dir}

次のどちらかで、作ったフォルダに移動して起動します。
  cd "${dir}" && claude
  cd "${dir}" && codex
MSG
