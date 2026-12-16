#!/usr/bin/env python3
"""Phase3 の解答ページ（answers/*.md）のコードが、完成版アプリ（reference-app）と同じであることを確かめる。

使い方: python3 check_answer_code.py <phase3/answers ディレクトリ>

解答ページのコードは reference-app から取る決まり（統一仕様「8. 教材を書くときのルール」の3）なので、
どちらか片方だけを直すと食い違う。それを PR の段階で見つけるためのチェック。

どのファイルと比べるか
- コードブロックの直前の見出しに書かれたファイル名と比べる。見出しの書き方は次のどれでもよい
    ### `src/main/java/com/example/todo/app/todo/TodoController.java`
    ### ③ `TodoEnvConfig.java`
    ### Service（`TodoServiceImpl.java` の `update` メソッド）
    ### TaskRepository.java（問題ページと同じ）
- 見出しにディレクトリ付きのパスがあれば、そのパスのファイルだけと比べる（なければ失敗）。
  ファイル名だけのときは、同じ名前のファイルを探す
- 比べる相手は、その Day の時点のアプリ。.github/reference-app-e2e/checkpoint.py で組み立てる
  （Day12〜13 は checkpoint 13、Day14・15 はそれぞれの checkpoint、Day16 は round1、
    Day17・18 はそれぞれの checkpoint、Day19 は final、発展A・B はそれぞれ checkpoint account・20）
- ページの途中に <!-- answer-state: 17-1 --> と書くと、そこから下は、checkpoint.py のその状態と比べる
  （Day17 は、4つの区切りのそれぞれが終わった時点のコードを載せているため）

一致の決まり
- ファイル全体と同じか、ファイルの一部（連続した行）と同じなら OK。行末の空白と空行は無視する
  （抜粋で空行を詰めて載せることがあるため。空行はコードの意味を変えない）
- `...` だけの行は「途中を省略」の印。省略の前後のかたまりが、それぞれファイルの中にこの順番であれば OK
- 見出しのファイルと違う言語のコードブロック（例：updateForm.jsp の見出しの下の css）は比べない

比べ忘れを防ぐ決まり
- java・xml・jsp・sql・properties のコードブロックが、ファイル名のない見出しの下にあると失敗にする
  （見出しにファイル名を書き忘れると、そのコードが比べられないまま通ってしまうため）
- アプリのファイルではないコード（説明用の例など）は、ブロックの直前の行に
  <!-- answer-check: skip 理由 --> と書くと比べない
- 1つでも失敗があるか、比べたブロックが1つもなければ終了コード 1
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

EXTS = 'java|xml|jsp|sql|properties'
# 見出しの中の `ファイル名`（どこにあってもよい）か、見出しの先頭のファイル名
IN_BACKTICKS = re.compile(r'`([\w./-]+\.(' + EXTS + r'))`')
AT_START = re.compile(r'^#{2,6}\s+(?:[①-⑳]\s*)?([\w./-]+\.(' + EXTS + r'))(?![\w.])')
LANG_OF = {'java': {'java'}, 'xml': {'xml'}, 'jsp': {'jsp', 'html'}, 'sql': {'sql'}, 'properties': {'properties'}}
APP_LANGS = {'java', 'xml', 'jsp', 'sql', 'properties'}
ELLIPSIS = {'...', '// ...', '<!-- ... -->', '<%-- ... --%>', '-- ...', '# ...'}
STATE_MARK = re.compile(r'<!--\s*answer-state:\s*([\d-]+)\s*-->')
SKIP_MARK = re.compile(r'<!--\s*answer-check:\s*skip\b')


def build_states(tmp):
    """Day の番号 → その Day の時点のアプリの場所、と、checkpoint.py の状態の名前 → 場所を返す関数。"""
    built = {}

    def checkpoint(day):
        day = str(day)
        if day not in built:
            out = os.path.join(tmp, f'day{day}')
            subprocess.run([sys.executable, CHECKPOINT, day, out], check=True, stdout=subprocess.DEVNULL)
            built[day] = out
        return built[day]

    return {
        11: os.path.join(APP, 'day11-spring-basics'),
        12: checkpoint(13), 13: checkpoint(13), 14: checkpoint(14), 15: checkpoint(15),
        16: os.path.join(APP, 'round1'),
        17: checkpoint(17), 18: checkpoint(18),
        19: os.path.join(APP, 'final'),
        20: os.path.join(APP, 'final'),
        'account': checkpoint('account'), 'deadline': checkpoint(20),
    }, checkpoint


def app_files(root):
    files = [p for p in glob.glob(os.path.join(root, 'src', '**', '*'), recursive=True) if os.path.isfile(p)]
    pom = os.path.join(root, 'pom.xml')
    return files + ([pom] if os.path.exists(pom) else [])


def file_in_heading(line):
    """見出しに書かれたファイル名（とその拡張子）。なければ None。"""
    m = IN_BACKTICKS.search(line) or AT_START.match(line)
    return (m.group(1), m.group(2)) if m else None


def code_blocks(md):
    """(行番号, 見出しのファイル名か None, 拡張子, 言語, コード, skip の印があるか, answer-state の値か None) を返す。"""
    lines = open(md, encoding='utf-8').read().split('\n')
    current = None
    state = None
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('#'):
            current = file_in_heading(line)
        elif STATE_MARK.search(line):
            state = STATE_MARK.search(line).group(1)
        elif line.startswith('```') and len(line.strip()) > 3:
            lang = line.strip()[3:].strip()
            j = i + 1
            while not lines[j].startswith('```'):
                j += 1
            k = i - 1
            while k >= 0 and not lines[k].strip():
                k -= 1
            skip = k >= 0 and bool(SKIP_MARK.search(lines[k]))
            name, ext = current if current else (None, None)
            yield i + 1, name, ext, lang, '\n'.join(lines[i + 1:j]), skip, state
            i = j
        i += 1


def norm(text):
    """行末の空白を取り、空行を除いた行のリスト。"""
    return [line.rstrip() for line in text.split('\n') if line.strip()]


def find_run(have, run, start):
    """have の start 以降で run と同じ連続した行が始まる位置。なければ -1。"""
    n = len(run)
    for k in range(start, len(have) - n + 1):
        if have[k:k + n] == run:
            return k
    return -1


def matches(block, path):
    have = norm(open(path, encoding='utf-8').read())
    runs, run = [], []
    for line in norm(block):
        if line.strip() in ELLIPSIS:
            if run:
                runs.append(run)
            run = []
        else:
            run.append(line)
    if run:
        runs.append(run)
    pos = 0
    for run in runs:
        k = find_run(have, run, pos)
        if k < 0:
            return False
        pos = k + len(run)
    return True


def candidates(files, name):
    name = name.lstrip('/')
    if '/' in name:
        # ディレクトリまで書いてあるときは、そのパスのファイルだけ（名前だけで探し直さない）
        return [p for p in files if p.replace(os.sep, '/').endswith('/' + name)]
    return [p for p in files if os.path.basename(p) == name]


def main():
    if len(sys.argv) != 2:
        sys.exit('使い方: check_answer_code.py <phase3/answers ディレクトリ>')
    answers = sys.argv[1]
    checked = failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        states, checkpoint = build_states(tmp)
        # 問題ページからそのまま使う同時実行テストと検索用のSQLも、各日の実行対象と照合する。
        for day, name in [(17, 'CreateRaceTest.java'), (18, 'UnfinishRaceTest.java'),
                          (19, 'search-test-data.sql')]:
            md = os.path.join(os.path.dirname(os.path.abspath(answers)), f'day{day}.md')
            paths = candidates(app_files(states[day]), name)
            checked += 1
            if len(paths) != 1:
                failed += 1
                print(f'NG  {md}: {name} の比較対象を1つに特定できません')
                continue
            with open(paths[0], encoding='utf-8') as src:
                expected = src.read().strip()
            if any(block[4].strip() == expected for block in code_blocks(md)):
                print(f'OK  {md}: {name}')
            else:
                failed += 1
                print(f'NG  {md}: 貼り付け用の {name} が実行したファイルと異なります')
        for md in sorted(glob.glob(os.path.join(answers, '*.md'))):
            key = os.path.splitext(os.path.basename(md))[0]
            day = int(key[3:]) if key.startswith('day') else key
            for line, name, ext, lang, code, skip, state in code_blocks(md):
                files = app_files(checkpoint(state) if state else states[day])
                when = f'Day{state or day}'
                where = f'{md}:{line}'
                if skip:
                    print(f'--  {where} 比べない（answer-check: skip）')
                    continue
                if name is None:
                    if lang in APP_LANGS:
                        failed += 1
                        print(f'NG  {where}: {lang} のコードの見出しにファイル名がありません'
                              '（見出しに `ファイル名` を書くか、アプリのファイルでなければ直前に <!-- answer-check: skip 理由 --> を書く）')
                    continue
                if lang not in LANG_OF[ext]:
                    continue
                checked += 1
                where += f' {name}'
                cands = candidates(files, name)
                if not cands:
                    failed += 1
                    print(f'NG  {where}: {when} の時点のアプリに、このファイルがありません')
                elif any(matches(code, c) for c in cands):
                    print(f'OK  {where}')
                else:
                    failed += 1
                    print(f'NG  {where}: {when} の時点のアプリのファイルと中身が違います')
    if checked == 0:
        print(f'NG  {answers}: 比べるコードが1つもありません')
        failed += 1
    print(f'\n{checked} ブロック中 失敗 {failed} 件')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
