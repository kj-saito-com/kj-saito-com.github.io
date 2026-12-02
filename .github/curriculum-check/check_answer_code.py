#!/usr/bin/env python3
"""Phase3 の解答ページ（answers/dayN.md）のコードが、完成版アプリ（reference-app）と同じであることを確かめる。

使い方: python3 check_answer_code.py <phase3/answers ディレクトリ>

解答ページのコードは reference-app から取る決まり（統一仕様「8. 教材を書くときのルール」の3）なので、
どちらか片方だけを直すと食い違う。それを PR の段階で見つけるためのチェック。

- 見出し（### `src/.../TodoController.java` のように、ファイル名で終わるもの）のすぐ下のコードブロックを、
  その Day の時点のアプリの同じ名前のファイルと比べる
- その Day の時点のアプリは、.github/reference-app-e2e/checkpoint.py で組み立てる
  （Day12〜13 は checkpoint 13、Day14・15 はそれぞれの checkpoint、Day16 は round1、
    Day17・18 はそれぞれの checkpoint、Day19 は final、Day20 は checkpoint 20）
- ファイル全体と同じか、ファイルの一部（連続した行）と同じなら OK。行末の空白は無視する
  （`...` だけの行は「省略」の印として読み飛ばす）
- 見出しのファイルと違う言語のコードブロック（例：updateForm.jsp の見出しの下の css）は比べない
- 1つでも食い違いがあるか、比べたブロックが1つもなければ終了コード 1
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
APP = os.path.join(REPO, 'java_sql_spring_curriculum', 'reference-app')
CHECKPOINT = os.path.join(REPO, '.github', 'reference-app-e2e', 'checkpoint.py')

HEADING = re.compile(r'^#{2,5}\s+(?:[①-⑳]\s*)?`?([\w./-]+\.(java|xml|jsp|sql|properties))`?')
LANG_OF = {'java': {'java'}, 'xml': {'xml'}, 'jsp': {'jsp', 'html'}, 'sql': {'sql'}, 'properties': {'properties'}}
SKIP_LINES = {'...', '// ...', '<!-- ... -->', '<%-- ... --%>', '-- ...', '# ...'}


def build_states(tmp):
    built = {}

    def checkpoint(day):
        if day not in built:
            out = os.path.join(tmp, f'day{day}')
            subprocess.run([sys.executable, CHECKPOINT, str(day), out], check=True, stdout=subprocess.DEVNULL)
            built[day] = out
        return built[day]

    return {
        11: os.path.join(APP, 'day11-spring-basics'),
        12: checkpoint(13), 13: checkpoint(13), 14: checkpoint(14), 15: checkpoint(15),
        16: os.path.join(APP, 'round1'),
        17: checkpoint(17), 18: checkpoint(18),
        19: os.path.join(APP, 'final'),
        20: checkpoint(20),
    }


def app_files(root):
    files = [p for p in glob.glob(os.path.join(root, 'src', '**', '*'), recursive=True) if os.path.isfile(p)]
    pom = os.path.join(root, 'pom.xml')
    return files + ([pom] if os.path.exists(pom) else [])


def norm(text):
    return [line.rstrip() for line in text.strip('\n').split('\n')]


def code_blocks(md):
    """(行番号, 見出しのファイル名, 拡張子, 言語, コード) を返す。"""
    lines = open(md, encoding='utf-8').read().split('\n')
    current = None
    i = 0
    while i < len(lines):
        line = lines[i]
        m = HEADING.match(line)
        if m:
            current = (m.group(1), m.group(2))
        elif line.startswith('#'):
            current = None
        elif line.startswith('```') and len(line.strip()) > 3:
            lang = line.strip()[3:].strip()
            j = i + 1
            while not lines[j].startswith('```'):
                j += 1
            if current:
                yield i + 1, current[0], current[1], lang, '\n'.join(lines[i + 1:j])
            i = j
        i += 1


def matches(block, path):
    want = [l for l in norm(block) if l.strip() not in SKIP_LINES]
    have = norm(open(path, encoding='utf-8').read())
    if want == have:
        return True
    n = len(want)
    return any(have[k:k + n] == want for k in range(len(have) - n + 1))


def main():
    if len(sys.argv) != 2:
        sys.exit('使い方: check_answer_code.py <phase3/answers ディレクトリ>')
    answers = sys.argv[1]
    checked = failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        states = build_states(tmp)
        for md in sorted(glob.glob(os.path.join(answers, 'day*.md'))):
            day = int(re.search(r'day(\d+)', os.path.basename(md)).group(1))
            files = app_files(states[day])
            for line, name, ext, lang, code in code_blocks(md):
                if lang not in LANG_OF[ext]:
                    continue
                cands = [p for p in files if p.replace(os.sep, '/').endswith('/' + name.lstrip('/'))]
                if not cands:
                    cands = [p for p in files if os.path.basename(p) == os.path.basename(name)]
                checked += 1
                where = f'{md}:{line} {name}'
                if not cands:
                    failed += 1
                    print(f'NG  {where}: Day{day} の時点のアプリに、このファイルがありません')
                elif any(matches(code, c) for c in cands):
                    print(f'OK  {where}')
                else:
                    failed += 1
                    print(f'NG  {where}: Day{day} の時点のアプリのファイルと中身が違います（{os.path.relpath(cands[0], tmp if cands[0].startswith(tmp) else APP)}）')
    if checked == 0:
        print(f'NG  {answers}: 比べるコードが1つもありません')
        failed += 1
    print(f'\n{checked} ブロック中 失敗 {failed} 件')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
