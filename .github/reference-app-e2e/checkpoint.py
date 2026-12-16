#!/usr/bin/env python3
"""reference-app から、途中の Day の時点のプロジェクトを組み立てる。

使い方: python3 checkpoint.py <Day の番号（13〜15、17〜18、20）か、Day17 の区切り（17-1、17-2、17-3）> <出力先のディレクトリ>
- Day13〜15：round1（Day16 の完成形）をコピーし、その Day より後で作るファイルを消して、checkpoints/day15/ で上書きする
- Day17〜18：final（Day19 の完成形）をコピーし、その Day より後で作るファイルを消して、
  checkpoints/day18/ →（Day17 なら）checkpoints/day17/ の順に上書きする
- Day17 の区切り1〜3の終わり（17-1〜17-3。区切り4の終わりは Day17 と同じ）：
  - 17-1：round1 をコピーし、checkpoints/day17-step1/ と、Day17 のメッセージファイルで上書きする
  - 17-3：Day17 の状態を checkpoints/day17-step3/ で上書きする
  - 17-2：17-3 の状態から区切り3で作るファイルを消し、checkpoints/day17-step2/ で上書きする
- Day20：final（Day19 の完成形）をコピーし、追加課題（期限日）の解答例 checkpoints/day20/ で上書きする
出力先はまだ存在しないパスを指定する（既にあるとエラーにする。作業中のフォルダを消してしまわないため）。
データベースは、出力先の src/main/resources/database/schema.sql（Day15 以前は Day12 の todo テーブルだけ）で作る。
"""
import os
import shutil
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'java_sql_spring_curriculum', 'reference-app')
ROUND1 = os.path.join(ROOT, 'round1')
FINAL = os.path.join(ROOT, 'final')

J = 'src/main/java/com/example/todo/'
T = 'src/test/java/com/example/todo/'
R = 'src/main/resources/com/example/todo/'
V = 'src/main/webapp/WEB-INF/views/'

# その Day で作るファイル（後の Day の状態を作るときに消す）
CREATED_ON = {
    16: ['src/main/resources/database/data.sql',
         J + 'app/account', J + 'app/login', J + 'domain/model/Account.java',
         J + 'domain/repository/account', R + 'domain/repository/account',
         J + 'domain/service/account', J + 'domain/service/userdetails',
         V + 'account', V + 'login', T + 'app/account', T + 'app/login'],
    15: [J + 'app/todo', V + 'todo', T + 'app/WebTestSupport.java', T + 'app/todo'],
    14: [J + 'domain/service/todo', T + 'domain/service/todo'],
}

# 2周目（final から組み立てる）
CREATED_ON_ROUND2 = {
    19: [J + 'app/account/AccountCreateForm.java', J + 'app/account/AccountCreateFormValidator.java',
         J + 'domain/service/account/AccountService.java', J + 'domain/service/account/AccountServiceImpl.java',
         V + 'account/createForm.jsp', T + 'domain/service/account'],
    18: [T + 'domain/service/todo/UnfinishRaceTest.java', J + 'domain/repository/todo/TodoCriteria.java', J + 'app/todo/TodoSearchForm.java'],
}


# Day17 の区切り3で作るファイル（区切り2の状態を作るときに消す）
CREATED_ON_DAY17_STEP3 = [V + 'todo/updateForm.jsp']
MESSAGES = 'src/main/resources/i18n/application-messages.properties'


def copy_tree_over(src_root, dest):
    for base, _, files in os.walk(src_root):
        for f in files:
            src = os.path.join(base, f)
            target = os.path.join(dest, os.path.relpath(src, src_root))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy(src, target)


def remove_paths(dest, paths):
    for p in paths:
        full = os.path.join(dest, p)
        if not os.path.exists(full):
            sys.exit(f'消す予定のファイルがありません: {p}')
        shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)


def build_round2(day, dest):
    shutil.copytree(FINAL, dest, ignore=shutil.ignore_patterns('target', 'log'))
    if day == 20:
        copy_tree_over(os.path.join(ROOT, 'checkpoints', 'day20'), dest)
        return
    for d, paths in CREATED_ON_ROUND2.items():
        if d > day:
            remove_paths(dest, paths)
    copy_tree_over(os.path.join(ROOT, 'checkpoints', 'day18'), dest)
    if day == 17:
        remove_paths(dest, [T + 'domain/service/todo/CreateRaceTest.java'])
        copy_tree_over(os.path.join(ROOT, 'checkpoints', 'day17'), dest)


def build_day17_step(step, dest):
    checkpoints = os.path.join(ROOT, 'checkpoints')
    if step == 1:
        shutil.copytree(ROUND1, dest, ignore=shutil.ignore_patterns('target', 'log'))
        copy_tree_over(os.path.join(checkpoints, 'day17-step1'), dest)
        shutil.copy(os.path.join(checkpoints, 'day17', MESSAGES), os.path.join(dest, MESSAGES))
        return
    build_round2(17, dest)
    copy_tree_over(os.path.join(checkpoints, 'day17-step3'), dest)
    if step in (2, 4):
        remove_paths(dest, CREATED_ON_DAY17_STEP3)
        copy_tree_over(os.path.join(checkpoints, 'day17-step2'), dest)
    if step == 4:
        copy_tree_over(os.path.join(checkpoints, 'day17-lock'), dest)


def main():
    dest = sys.argv[2]
    if sys.argv[1] in ('18-1', '18-2', '18-3'):
        if sys.argv[1] == '18-1':
            build_day17_step(3, dest)
            copy_tree_over(os.path.join(ROOT, 'checkpoints', 'day18-update'), dest)
        else:
            build_round2(17, dest)
            copy_tree_over(os.path.join(ROOT, 'checkpoints', 'day18-version'), dest)
            if sys.argv[1] == '18-3':
                copy_tree_over(os.path.join(ROOT, 'checkpoints', 'day18-return'), dest)
        return
    if sys.argv[1] in ('17-1', '17-2', '17-3', '17-4'):
        if os.path.exists(dest):
            sys.exit(f'出力先 {dest} は既にあります。まだ存在しないパスを指定してください')
        build_day17_step(int(sys.argv[1][-1]), dest)
        print(f'Day17 の区切り{sys.argv[1][-1]}の終わりの状態を {dest} に作りました')
        return
    day = int(sys.argv[1])
    if day not in (13, 14, 15, 17, 18, 20):
        sys.exit('Day は 13〜15、17〜18、20 か、17-1〜17-3 を指定してください')
    if os.path.exists(dest):
        sys.exit(f'出力先 {dest} は既にあります。まだ存在しないパスを指定してください')
    if day >= 17:
        build_round2(day, dest)
        print(f'Day{day} の状態を {dest} に作りました')
        return
    shutil.copytree(ROUND1, dest, ignore=shutil.ignore_patterns('target', 'log'))
    for d, paths in CREATED_ON.items():
        if d > day:
            for p in paths:
                full = os.path.join(dest, p)
                if not os.path.exists(full):
                    sys.exit(f'消す予定のファイルがありません: {p}')
                shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
    # Day15 以前は、Day16 で変えるファイルを、その時点のもの（ブランクプロジェクト・Day12 の schema.sql）に戻す
    overlay = os.path.join(ROOT, 'checkpoints', 'day15')
    for base, _, files in os.walk(overlay):
        for f in files:
            src = os.path.join(base, f)
            rel = os.path.relpath(src, overlay)
            target = os.path.join(dest, rel)
            if not os.path.exists(os.path.dirname(target)):
                continue  # その Day にはまだないフォルダ（例：Day14 には app/todo のテストがない）
            shutil.copy(src, target)
    print(f'Day{day} の状態を {dest} に作りました')


if __name__ == '__main__':
    main()
