#!/usr/bin/env python3
"""「ITエンジニアの仕事の基礎」の、組み立てたサイトを確かめる。

使い方: python3 .github/engineering-work-basics-check/check_site.py 組み立てたサイトのフォルダ
（公開の手順で組み立てた _site/engineering_work_basics などを渡す。Python 3 の標準ライブラリだけで動く）

1. ページと、BudouX のライセンスがそろい、図を作るスクリプトが入っていない
2. ページの中のリンク・図・CSS・JS の行き先（#見出し も）が、すべてある
3. ページのある Day だけにリンクしている。講師用の手引きへのリンクは TOP だけにある
4. 折りたたみ（details）と囲みの中が HTML になっている
5. 折りたたみの決まり：初めは閉じておく。中に見出し（h2・h3）と、別の折りたたみを置かない。summary は文字だけ。
   答えの図は、折りたたみの中にだけ置く。回答例の図は、回答例のページにだけ置く
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.normpath(os.path.join(HERE, '..', '..', 'engineering_work_basics'))
BASE = '/engineering_work_basics/'
PAGES = ['index.html', 'day3.html', 'answers/day3.html', 'teacher/day3.html']
# 問題ページで、折りたたみの中にだけ置く図（受講者が書く前に見えると、答えになる）
HIDDEN_FIGURES = {'day3.html': {'two-views', 'two-views-differ', 'redrawn', 'receiver-flow'}}
# 回答例にだけ置く図（問題ページに出さず、回答例には必ず出す）
ANSWER_FIGURES = {'day3.html': {'first-flow', 'fixed-flow'}}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path'}


class Article(HTMLParser):
    """本文（id="article"）の中の、折りたたみ・見出し・図の位置を調べる"""

    def __init__(self):
        super().__init__()
        self.stack = []      # 本文の中で開いているタグ（先頭が article）
        self.errors = []
        self.details = 0
        self.shown = set()   # 折りたたみの外にある図
        self.hidden = set()  # 折りたたみの中にある図

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if not self.stack and attrs.get('id') != 'article':
            return
        inside = 'details' in self.stack
        if tag == 'details':
            self.details += 1
            if 'open' in attrs:
                self.errors.append('初めから開いている折りたたみがある（書く前に答えが見えてしまう）')
            if inside:
                self.errors.append('折りたたみの中に、別の折りたたみがある')
        if inside and tag in ('h2', 'h3'):
            self.errors.append('折りたたみの中に見出しがある（目次に、開く前から出てしまう）')
        if 'summary' in self.stack:
            self.errors.append(f'summary の中に <{tag}> がある（文字だけにする）')
        if tag == 'img':
            name = os.path.splitext(os.path.basename(attrs.get('src', '')))[0]
            (self.hidden if inside else self.shown).add(name)
            if not attrs.get('alt'):
                self.errors.append(f'図 {name} に alt がない')
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack.pop() != tag:
                pass


def main(site):
    errors = []
    for folder, _, names in os.walk(site):
        for name in names:
            if name.endswith('.py') or '_tools' in folder:
                errors.append(f'公開してはいけないファイル: {os.path.join(folder, name)}')
    pages = {}
    for folder, _, names in os.walk(site):
        for name in names:
            if name.endswith('.html'):
                path = os.path.join(folder, name)
                pages[os.path.relpath(path, site).replace(os.sep, '/')] = open(path, encoding='utf-8').read()
    missing = [p for p in PAGES if p not in pages]
    if missing:
        sys.exit(f'NG: ページがない: {missing}')

    if not os.path.isfile(os.path.join(site, 'assets', 'js', 'vendor', 'budoux-LICENSE.txt')):
        errors.append('BudouX のライセンスの全文（assets/js/vendor/budoux-LICENSE.txt）がない')

    # リンク・図・CSS・JS の行き先
    checked = 0
    for page, html in pages.items():
        for target in re.findall(r'(?:href|src)="([^"]*)"', html):
            url = urlsplit(urljoin(BASE + page, target))
            # 教材一覧（サイトトップ）へのリンクは、プレビューで組み立てると「/」になる
            if url.scheme or url.netloc or url.path == '/':
                continue
            if not url.path.startswith(BASE):
                errors.append(f'{page}: 教材の外を指すリンク {target}')
                continue
            rel = unquote(url.path[len(BASE):]) or 'index.html'
            if rel not in pages and rel + '.html' in pages:
                rel += '.html'
            if not os.path.isfile(os.path.join(site, rel)):
                errors.append(f'{page}: リンク切れ {target}')
            elif url.fragment and rel in pages and f'id="{unquote(url.fragment)}"' not in pages[rel]:
                errors.append(f'{page}: 行き先の見出しがない {target}')
            checked += 1

    # ページのある Day だけにリンクする（curriculum.yml を行ごとに読む。PyYAML がなくても動くように）
    items = []
    for line in open(os.path.join(COURSE, '_data', 'curriculum.yml'), encoding='utf-8'):
        if re.match(r'\s*- day:', line):
            items.append({'ready': True})
        elif items and re.match(r'\s*url:', line):
            items[-1]['url'] = line.split(':', 1)[1].strip()
        elif items and re.match(r'\s*ready:\s*false', line):
            items[-1]['ready'] = False
    if len(items) != 8:
        errors.append(f'Day の数が {len(items)}')
    for it in items:
        if (f'href="{BASE}{it["url"][1:]}"' in pages['index.html']) != it['ready']:
            errors.append(f'{it["url"]}: ready={it["ready"]} と、TOP のリンクが合っていない')

    # 講師用の手引きへは、TOP からだけリンクする
    for page, html in pages.items():
        linked = re.search(r'href="[^"]*teacher/', html) is not None
        if linked != (page == 'index.html'):
            errors.append(f'{page}: 講師用の手引きへのリンクが{"ある" if linked else "ない"}')

    # 本文の折りたたみ・見出し・図
    for page in PAGES:
        a = Article()
        a.feed(pages[page])
        errors += [f'{page}: {e}' for e in a.errors]
        if 'markdown="1"' in pages[page]:
            errors.append(f'{page}: markdown="1" が残っている（中が HTML になっていない）')
        missing = ANSWER_FIGURES.get(page.removeprefix('answers/'), set()) - a.shown
        if page.startswith('answers/') and missing:
            errors.append(f'{page}: 回答例の図がない: {sorted(missing)}')
        if page in HIDDEN_FIGURES:
            if a.shown & HIDDEN_FIGURES[page] or not HIDDEN_FIGURES[page] <= a.hidden:
                errors.append(f'{page}: 答えの図が、折りたたみの中だけに入っていない')
            if (a.shown | a.hidden) & ANSWER_FIGURES[page]:
                errors.append(f'{page}: 回答例の図が、問題ページに出ている')
            for name, tag in (('key-points', '<ol>'), ('done-check', '<ul>')):
                m = re.search(rf'<div class="{name}">(.*?)</div>', pages[page], re.S)
                if not m or tag not in m.group(1):
                    errors.append(f'{page}: {name} の中が {tag} になっていない')
            print(f'OK  {page}: 折りたたみ {a.details} 個を確かめた')

    if errors:
        print('NG:')
        for e in errors:
            print('  ' + e)
        return 1
    print(f'OK  リンク・図 {checked} か所の行き先、ページのある Day へのリンク、折りたたみの決まりを確かめた')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
