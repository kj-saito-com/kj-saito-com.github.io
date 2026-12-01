#!/usr/bin/env python3
"""reference-app/round1 から、Day13〜15 の時点のプロジェクトを組み立てる。

使い方: python3 checkpoint.py <Day の番号（13〜15）> <出力先のディレクトリ>
round1 をコピーし、その Day より後で作るファイルを消して、checkpoints/dayNN/ のファイルで上書きする。
出力先はまだ存在しないパスを指定する（既にあるとエラーにする。作業中のフォルダを消してしまわないため）。
データベースは、出力先の src/main/resources/database/schema.sql（Day15 以前は Day12 の todo テーブルだけ）で作る。
"""
import os
import shutil
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'java_sql_spring_curriculum', 'reference-app')
ROUND1 = os.path.join(ROOT, 'round1')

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


def main():
    day = int(sys.argv[1])
    dest = sys.argv[2]
    if day not in (13, 14, 15):
        sys.exit('Day は 13〜15 を指定してください')
    if os.path.exists(dest):
        sys.exit(f'出力先 {dest} は既にあります。まだ存在しないパスを指定してください')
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
