#!/usr/bin/env python3
"""解答ページ（answers/dayN.md）の SQL を、PostgreSQL で上から順に実行して確かめる。

使い方: python3 run_sql.py <answers ディレクトリ> [...]
接続先は環境変数 PGHOST / PGPORT / PGUSER / PGPASSWORD で指定する（スーパーユーザーで実行する）。

- ページごとに新しいデータベースを作り、```sql のブロックを上から順に実行する
  （同じページの前のブロックで作ったテーブルを、後のブロックで使えるようにするため）
- データベース名には実行ごとに違う番号を付け、作成に成功したデータベースだけを検査・削除する。
  作成・削除に失敗したときも失敗として数える（古いデータベースのまま検査が通ってしまわないように）
- ブロックの直前に <!-- sql-check: skip --> と書いたブロックは実行しない
  （別の画面と同時に動かす前提の例など、1本の流れで実行できないもの）
- ブロックの直前に <!-- sql-check: expect-error 文字列 --> と書いたブロックは、エラーになり、
  そのエラーメッセージに「文字列」が含まれることを確かめる（文字列は省略できる）
- ページのどこかに <!-- sql-check: setup ../books-sample.sql --> と書くと、
  ブロックを実行する前にそのファイル（ページからの相対パス）を実行する
- --show を付けると、各ブロックの実行結果も表示する（実行計画の例を取るときに使う）
- 1つでも失敗するか、指定ディレクトリに実行対象が1つもなければ終了コード 1
"""
import glob, os, re, subprocess, sys, time

MARK = re.compile(r'<!--\s*sql-check:\s*(skip|expect-error)(?:\s+(.*?))?\s*-->')
SETUP = re.compile(r'<!--\s*sql-check:\s*setup\s+(\S+)\s*-->')

def blocks(md):
    lines = open(md, encoding='utf-8').read().split('\n')
    i = 0
    while i < len(lines):
        if lines[i].strip() == '```sql':
            j = i + 1
            while lines[j].strip() != '```':
                j += 1
            k = i - 1
            while k >= 0 and lines[k].strip() == '':
                k -= 1
            m = MARK.search(lines[k]) if k >= 0 else None
            mode = m.group(1) if m else 'run'
            expected = (m.group(2) or '') if m else ''
            yield i + 1, mode, expected, '\n'.join(lines[i + 1:j])
            i = j
        i += 1

def psql(db, sql):
    return subprocess.run(['psql', '-X', '-q', '-v', 'ON_ERROR_STOP=1', '-d', db],
                          input=sql, capture_output=True, text=True)

def admin(command):
    # CREATE DATABASE / DROP DATABASE はトランザクションの中で実行できないので、1文ずつ -c で実行する
    return subprocess.run(['psql', '-X', '-q', '-v', 'ON_ERROR_STOP=1', '-d', 'postgres', '-c', command],
                          capture_output=True, text=True)

def last_line(p):
    lines = (p.stderr or p.stdout or '').strip().splitlines()
    return lines[-1] if lines else f'終了コード {p.returncode}'

RUN_ID = f'{os.getpid()}_{int(time.time())}'

args = [a for a in sys.argv[1:] if a != '--show']
show = '--show' in sys.argv
if not args:
    sys.exit('使い方: run_sql.py [--show] <answers ディレクトリ> [...]')

failed = 0
total = 0
for d in args:
    pages = sorted(glob.glob(os.path.join(d, '*.md'))) if os.path.isdir(d) else []
    count_in_dir = 0
    for md in pages:
        # f-string の {} の中にバックスラッシュを書くと Python 3.11 以前で文法エラーになるので、先に変数に入れる
        page_name = re.sub(r'\W', '_', os.path.splitext(os.path.basename(md))[0])
        db = f'check_{RUN_ID}_{page_name}'
        p = admin(f'CREATE DATABASE {db}')
        if p.returncode != 0:
            failed += 1
            print(f'NG  {md}: 検査用データベース {db} を作れませんでした')
            print('    ' + last_line(p))
            continue
        try:
            for setup in SETUP.findall(open(md, encoding='utf-8').read()):
                path = os.path.normpath(os.path.join(os.path.dirname(md), setup))
                p = psql(db, open(path, encoding='utf-8').read())
                if p.returncode != 0:
                    failed += 1
                    print(f'NG  {md}: 準備の {path} が失敗しました')
                    print('    ' + last_line(p))
                else:
                    print(f'--  {md}: 準備として {path} を実行')
            for line, mode, expected, sql in blocks(md):
                if mode == 'skip':
                    print(f'--  {md}:{line} 実行しない（sql-check: skip）')
                    continue
                total += 1
                count_in_dir += 1
                p = psql(db, sql)
                if show:
                    print(f'\n=== {md}:{line}\n{p.stdout}{p.stderr}')
                errors = [l for l in p.stderr.splitlines() if 'ERROR' in l or 'エラー' in l]
                if mode == 'expect-error':
                    # 「どのエラーになるか」も確かめる（指定した文字列がエラーメッセージに含まれること）
                    ok = p.returncode != 0 and expected in p.stderr
                else:
                    ok = p.returncode == 0
                if ok:
                    print(f'OK  {md}:{line}' + ('（期待どおりエラー）' if mode == 'expect-error' else ''))
                else:
                    failed += 1
                    print(f'NG  {md}:{line}')
                    for l in (errors or p.stderr.splitlines() or ['エラーになりませんでした'])[:5]:
                        print('    ' + l)
        finally:
            # 自分で作ったデータベースだけを消す
            p = admin(f'DROP DATABASE {db}')
            if p.returncode != 0:
                failed += 1
                print(f'NG  {md}: 検査用データベース {db} を削除できませんでした')
                print('    ' + last_line(p))
    if count_in_dir == 0:
        print(f'NG  {d}: 実行対象の SQL が1つもありません（ディレクトリがない場合を含む）')
        failed += 1
print(f'\n{total} ブロック中 失敗 {failed} 件')
sys.exit(1 if failed else 0)
