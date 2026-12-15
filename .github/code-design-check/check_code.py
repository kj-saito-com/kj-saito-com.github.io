#!/usr/bin/env python3
"""「コードの設計とデザインパターン」の本文に載せたコードが、比較のコード（examples）と同じことを確かめる。

使い方: python3 .github/code-design-check/check_code.py

- java のコードブロックの直前の行に <!-- code-check: examples/…/X.java --> と書く（場所は code_design/ から）
- ファイルの連続した行と同じなら OK。行末の空白と空行は無視し、全体の字下げはそろえてから比べる
  （クラスの中のメソッドだけを、左に詰めて載せられるように）
- ファイルにないコードは <!-- code-check: skip 理由 --> と書く。どちらの印もない java のブロックは失敗にする
"""
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'code_design'
MARK = re.compile(r'<!--\s*code-check:\s*(\S+)')


def norm(lines):
    return [line.rstrip() for line in lines if line.strip()]


def contains(source, block):
    """source のどこかに、block と（全体の字下げを除いて）同じ連続した行があるか"""
    block = textwrap.dedent('\n'.join(block)).split('\n')
    size = len(block)
    return any(textwrap.dedent('\n'.join(source[k:k + size])).split('\n') == block
               for k in range(len(source) - size + 1))


def main():
    errors, compared = [], 0
    for page in sorted(ROOT.glob('*.md')):
        lines = page.read_text(encoding='utf-8').split('\n')
        i = 0
        while i < len(lines):
            fence = re.match(r'^```(\w*)', lines[i])
            if not fence:
                i += 1
                continue
            end = next(j for j in range(i + 1, len(lines)) if lines[j].startswith('```'))
            block = norm(lines[i + 1:end])
            previous = next((line for line in reversed(lines[:i]) if line.strip()), '')
            mark = MARK.search(previous)
            where = f'{page.name}:{i + 1}'
            if not mark:
                if fence[1] == 'java':
                    errors.append(f'{where}: java のコードに code-check の印がない')
            elif mark[1] != 'skip':
                path = ROOT / mark[1]
                if not path.is_file():
                    errors.append(f'{where}: ファイルがない: {mark[1]}')
                elif not block or not contains(norm(path.read_text(encoding='utf-8').split('\n')), block):
                    errors.append(f'{where}: コードが {mark[1]} と一致しない')
                compared += 1
            i = end + 1
    if compared == 0:
        errors.append('本文のコードを1つも比べていない')
    if errors:
        print('\n'.join(['NG:'] + errors))
        return 1
    print(f'OK  本文のコード {compared} か所が、examples のコードと一致する')
    return 0


if __name__ == '__main__':
    sys.exit(main())
