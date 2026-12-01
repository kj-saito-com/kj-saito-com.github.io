#!/usr/bin/env python3
"""解答ページ（answers/*.md）の Java コードがコンパイルできることを確かめる。

使い方: python3 compile_answers.py <answers ディレクトリ> [...]
- ```java のコードブロックのうち、クラスなどの宣言を含むものを取り出す
- 同じページ・同じパッケージのブロックはまとめてコンパイルする
  （例：Day3 演習2 は演習1 の StringProcessor を使う）
- 1つでもコンパイルエラーがあれば終了コード 1
- 指定したディレクトリにコンパイル対象が1つもないときも終了コード 1
  （教材の移動やパスの書き間違いで、確認が丸ごと抜けないようにするため）
"""
import os, re, subprocess, sys, tempfile, glob
from collections import defaultdict

TYPE_DECL = re.compile(r'^\s*(public\s+)?(final\s+|abstract\s+|sealed\s+)*(class|interface|record|enum)\s+\w+', re.M)
PUBLIC_TYPE = re.compile(r'^\s*public\s+(?:final\s+|abstract\s+|sealed\s+)*(?:class|interface|record|enum)\s+(\w+)', re.M)

def blocks(md):
    lines = open(md, encoding='utf-8').read().split('\n')
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith('```java'):
            j = i + 1
            while not lines[j].strip().startswith('```'):
                j += 1
            yield i + 1, '\n'.join(lines[i + 1:j])
            i = j
        i += 1

if len(sys.argv) < 2:
    sys.exit('使い方: compile_answers.py <answers ディレクトリ> [...]')

failed = 0
total = 0
for d in sys.argv[1:]:
    if not os.path.isdir(d):
        print(f'NG  {d}: ディレクトリがありません')
        failed += 1
        continue
    groups_in_dir = 0
    for md in sorted(glob.glob(os.path.join(d, '*.md'))):
        groups = defaultdict(list)
        for line, code in blocks(md):
            if not TYPE_DECL.search(code):
                continue
            m = re.search(r'^\s*package\s+([\w.]+)\s*;', code, re.M)
            groups[m.group(1) if m else ''].append((line, code))
        for pkg, items in groups.items():
            total += 1
            groups_in_dir += 1
            with tempfile.TemporaryDirectory() as tmp:
                files = []
                for n, (line, code) in enumerate(items):
                    m = PUBLIC_TYPE.search(code)
                    sub = os.path.join(tmp, f'b{n}')
                    os.makedirs(sub)
                    path = os.path.join(sub, (m.group(1) if m else f'Block{line}') + '.java')
                    open(path, 'w', encoding='utf-8').write(code)
                    files.append(path)
                p = subprocess.run(['javac', '-encoding', 'UTF-8', '-Xlint:none', '-d', os.path.join(tmp, 'out')] + files,
                                   capture_output=True, text=True)
                where = f"{md} (package {pkg or '(なし)'}, 行 {', '.join(str(l) for l, _ in items)})"
                if p.returncode == 0:
                    print(f'OK  {where}')
                else:
                    failed += 1
                    print(f'NG  {where}')
                    print('\n'.join('    ' + l for l in p.stderr.splitlines() if 'error' in l or l.startswith(' ')))
    if groups_in_dir == 0:
        print(f'NG  {d}: コンパイル対象の Java コードが1つもありません')
        failed += 1
print(f'\n{total} グループ中 失敗 {failed} 件（ディレクトリ・対象なしの失敗を含む）')
sys.exit(1 if failed else 0)
