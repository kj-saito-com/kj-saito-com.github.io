#!/usr/bin/env python3
"""演習のある教材（アルゴリズムとデータ構造、オブジェクトとメモリ）を確かめる。

使い方: python3 .github/algorithms-check/check.py [教材のフォルダ名]
（フォルダ名を省くと algorithms_data_structures。オブジェクトとメモリは object_memory と書く）

1. 演習（exercises）と完成版（solutions）で、同じでなければならないファイルが同じこと
   - テスト（src/test 以下）はすべて同じ
   - src/main 以下は、exercises 側に `// TODO:` がないファイルなら同じ（演習で書き換えないファイル）
   - 両方に同じファイルがそろっている
2. 解答例のページ（answers/dayN.md）のコードが、完成版のファイルと一致すること
   - コードブロックの直前の行に <!-- code-check: solutions/…/X.java --> と書いたブロックを比べる
   - ファイルの連続した行と同じなら OK（行末の空白と空行は無視する）
   - アプリのファイルではないコード（実行結果や別の書き方の例）は <!-- code-check: skip 理由 --> と書く
   - java のコードブロックで、どちらの印もないものは失敗にする（比べ忘れを防ぐため）
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'algorithms_data_structures'
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', COURSE))
EX = os.path.join(ROOT, 'exercises')
SOL = os.path.join(ROOT, 'solutions')

MARK = re.compile(r'<!--\s*code-check:\s*(\S+)')

errors = []


def files_under(base):
    out = set()
    for p in glob.glob(os.path.join(base, 'src', '**', '*'), recursive=True):
        if os.path.isfile(p):
            out.add(os.path.relpath(p, base))
    return out


def check_projects():
    ex, sol = files_under(EX), files_under(SOL)
    for rel in sorted(ex ^ sol):
        errors.append(f'片方にしかないファイル: {rel}')
    if not ex:
        errors.append(f'演習のファイルがない: {EX}')
    same = 0
    for rel in sorted(ex & sol):
        a = open(os.path.join(EX, rel), encoding='utf-8').read()
        b = open(os.path.join(SOL, rel), encoding='utf-8').read()
        must_match = rel.startswith(os.path.join('src', 'test')) or '// TODO:' not in a
        if must_match and a != b:
            errors.append(f'exercises と solutions で内容が違う（同じでなければならないファイル）: {rel}')
        if must_match:
            same += 1
        if '// TODO:' in b:
            errors.append(f'solutions に TODO が残っている: {rel}')
    print(f'OK  exercises と solutions の共通ファイル {same} 個を比べた')


def norm(lines):
    return [l.rstrip() for l in lines if l.strip()]


def check_answers():
    compared = 0
    for page in sorted(glob.glob(os.path.join(ROOT, 'answers', '*.md'))):
        lines = open(page, encoding='utf-8').read().split('\n')
        i = 0
        while i < len(lines):
            m = re.match(r'^```(\w*)', lines[i])
            if not m:
                i += 1
                continue
            lang = m.group(1)
            j = i + 1
            while not lines[j].startswith('```'):
                j += 1
            block = lines[i + 1:j]
            prev = next((lines[k] for k in range(i - 1, -1, -1) if lines[k].strip()), '')
            mark = MARK.search(prev)
            where = f'{os.path.relpath(page, ROOT)}:{i + 1}'
            if not mark:
                if lang == 'java':
                    errors.append(f'{where}: java のコードに code-check の印がない')
            elif mark.group(1) != 'skip':
                path = os.path.join(ROOT, mark.group(1))
                if not os.path.exists(path):
                    errors.append(f'{where}: ファイルがない: {mark.group(1)}')
                else:
                    src = norm(open(path, encoding='utf-8').read().split('\n'))
                    blk = norm(block)
                    if not any(src[k:k + len(blk)] == blk for k in range(len(src) - len(blk) + 1)):
                        errors.append(f'{where}: コードが {mark.group(1)} と一致しない')
                    compared += 1
            i = j + 1
    print(f'OK  解答例のコード {compared} か所を完成版と比べた')
    if compared == 0:
        errors.append('解答例のコードを1つも比べていない')


check_projects()
check_answers()
if errors:
    print('NG:')
    for e in errors:
        print('  ' + e)
    sys.exit(1)
print('OK  すべて一致')
