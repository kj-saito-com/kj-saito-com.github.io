#!/usr/bin/env python3
"""reference-app から指定時点のアプリを新しいディレクトリに作る。
13〜15 は round1、17-1 は round1 とメッセージ、17-2 以降は final と各時点の差分を使う。
account（発展A）と20（発展B）はどちらも final から独立して作る。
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

# 完成形から一段階ずつ戻す。各組の後半はその時点に存在しないファイル。
STAGES = {
    '18': ('day18', ['src/main/resources/database/search-test-data.sql',
                     J + 'domain/repository/todo/TodoCriteria.java',
                     J + 'app/todo/TodoSearchForm.java', J + 'app/todo/TodoSearchFormValidator.java']),
    '18-2': ('day18-step2', [T + 'domain/service/todo/UnfinishRaceTest.java']),
    '18-1': ('day18-step1', []),
    '17': ('day17', [V + 'todo/updateForm.jsp']),
    '17-2': ('day17-step2', [T + 'domain/service/todo/CreateRaceTest.java']),
}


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
    checkpoints = os.path.join(ROOT, 'checkpoints')
    if day == '17-1':
        shutil.copytree(ROUND1, dest, ignore=shutil.ignore_patterns('target', 'log'))
        copy_tree_over(os.path.join(checkpoints, 'day17-step1'), dest)
        messages = 'src/main/resources/i18n/application-messages.properties'
        shutil.copy(os.path.join(checkpoints, 'day18-step2', messages), os.path.join(dest, messages))
        return
    shutil.copytree(FINAL, dest, ignore=shutil.ignore_patterns('target', 'log'))
    if day in ('account', '20'):
        copy_tree_over(os.path.join(checkpoints, 'account' if day == 'account' else 'day20'), dest)
        return
    for stage, (folder, paths) in STAGES.items():
        remove_paths(dest, paths)
        copy_tree_over(os.path.join(checkpoints, folder), dest)
        if stage == day:
            return


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in (*STAGES, '17-1', '13', '14', '15', 'account', '20'):
        sys.exit('checkpoint.py 13|14|15|17-1|17-2|17|18-1|18-2|18|account|20 新しい出力先')
    day, dest = sys.argv[1:]
    if os.path.exists(dest):
        sys.exit(f'出力先 {dest} は既にあります。まだ存在しないパスを指定してください')
    if day not in ('13', '14', '15'):
        build_round2(day, dest)
        print(f'{day} の状態を {dest} に作りました')
        return
    day = int(day)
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
