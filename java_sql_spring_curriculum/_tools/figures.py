#!/usr/bin/env python3
"""教材の図（SVG）をまとめて作り直す。

使い方（リポジトリのどこからでもよい）:
    python3 java_sql_spring_curriculum/_tools/figures.py          # 全部
    python3 java_sql_spring_curriculum/_tools/figures.py phase1   # Phase1 だけ
    python3 java_sql_spring_curriculum/_tools/figures.py --check  # 作り直した結果がコミット済みの SVG と同じか確かめる

図を直すときは、SVG を手で書き換えず、phaseN.py を直してからこのスクリプトを実行する。
Python 3 の標準ライブラリだけで動く。
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'figures')
PHASES = ['phase1', 'phase2', 'phase3']


def main(argv):
    check = '--check' in argv
    phases = [a for a in argv if not a.startswith('--')] or PHASES
    sys.path.insert(0, HERE)
    differ = []
    expected = set()
    for phase in phases:
        mod = importlib.import_module(phase)
        out_dir = os.path.join(OUT, phase)
        os.makedirs(out_dir, exist_ok=True)
        for name, make in mod.FIGURES.items():
            path = os.path.normpath(os.path.join(out_dir, name + '.svg'))
            expected.add(path)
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
        # スクリプトから図を消したのに、SVG だけが残っていないか
        extra = []
        for root, _, files in os.walk(OUT):
            if phases is not PHASES and os.path.basename(root) not in phases:
                continue
            paths = [os.path.normpath(os.path.join(root, f)) for f in files if f.endswith('.svg')]
            extra += [p for p in paths if p not in expected]
        if extra:
            print('NG: 次の図は、作るスクリプトがありません（使っていなければ消してください）')
            for p in sorted(extra):
                print('  ', os.path.relpath(p))
        if differ:
            print('NG: 次の図が、スクリプトから作った結果と違います（figures.py を実行して作り直してください）')
            for p in differ:
                print('  ', os.path.relpath(p))
        if differ or extra:
            return 1
        print('OK  図はスクリプトから作った結果と同じ')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
