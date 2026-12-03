#!/usr/bin/env python3
"""教材の図（SVG）をまとめて作り直す。

使い方（リポジトリのどこからでもよい）:
    python3 algorithms_data_structures/_tools/figures.py          # 全部の Day
    python3 algorithms_data_structures/_tools/figures.py day1     # Day1 だけ
    python3 algorithms_data_structures/_tools/figures.py --check  # 作り直した結果がコミット済みの SVG と同じか確かめる

図を直すときは、SVG を手で書き換えず、dayN.py を直してからこのスクリプトを実行する。
Python 3 の標準ライブラリだけで動く。
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'figures')
DAYS = ['overview', 'day1', 'day2', 'day3', 'day4', 'day5', 'day6', 'day7', 'day8', 'day9', 'day10']


def main(argv):
    check = '--check' in argv
    days = [a for a in argv if not a.startswith('--')] or DAYS
    sys.path.insert(0, HERE)
    differ = []
    for day in days:
        mod = importlib.import_module(day)
        out_dir = os.path.join(OUT, day)
        os.makedirs(out_dir, exist_ok=True)
        for name, make in mod.FIGURES.items():
            path = os.path.normpath(os.path.join(out_dir, name + '.svg'))
            svg = make().render()
            if check:
                old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
                if old != svg:
                    differ.append(path)
            else:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(svg)
                print('wrote', os.path.relpath(path))
    if check:
        if differ:
            print('NG: 次の図が、スクリプトから作った結果と違います（figures.py を実行して作り直してください）')
            for p in differ:
                print('  ', os.path.relpath(p))
            return 1
        print('OK  図はスクリプトから作った結果と同じ')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
