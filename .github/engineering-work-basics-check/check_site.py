#!/usr/bin/env python3
"""「ITエンジニアの仕事の基礎」の、組み立てたサイトを確かめる。

使い方: python3 .github/engineering-work-basics-check/check_site.py 組み立てたサイトのフォルダ
（公開の手順で組み立てた _site/engineering_work_basics などを渡す。Python 3 の標準ライブラリだけで動く）

1. ページがそろい、図を作るスクリプトが入っていない
2. ページの中のリンク・図・CSS・JS の行き先（#見出し も）が、すべてある
3. ページのある Day だけにリンクしている。教材と講師用の手引きを、タブとメニューで行き来でき、「前へ・次へ」と Day の本文からは手引きに進まない
4. 折りたたみ（details）と囲みの中が HTML になっている
5. 折りたたみの決まり：初めは閉じておく。中に見出し（h2・h3）と、別の折りたたみを置かない。summary は文字だけ。
   答えの図は、折りたたみの中にだけ置く
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.normpath(os.path.join(HERE, '..', '..', 'engineering_work_basics'))
BASE = '/engineering_work_basics/'
DAYS = ['day1', 'day2', 'day3', 'day4', 'day5', 'day6', 'day7', 'day8']   # 公開している Day
PAGES = ['index.html'] + [f'{d}.html' for d in DAYS] + [f'teacher/{d}.html' for d in DAYS]
# 問題ページで、折りたたみの中にだけ置く図（受講者が書く前に見えると、答えになる）
HIDDEN_FIGURES = {
    'day1.html': {'places'},
    'day2.html': {'up-down'},
    'day3.html': {'template', 'two-readings', 'redrawn', 'first-flow', 'fixed-flow'},
    'day4.html': set(),
    'day5.html': {'two-scopes'},
    'day6.html': {'plan'},
    'day7.html': {'timeline'},
    'day8.html': {'timeline'},
}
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

    # 講師用の手引き：どのページのメニューからも、TOP の一覧からも、すべての Day の手引きを開ける
    def block(html, pattern):
        m = re.search(pattern, html, re.S)
        return m.group(0) if m else ''

    for page, html in pages.items():
        places = {'メニュー': block(html, r'<nav class="sidebar".*?</nav>')}
        if page == 'index.html':
            places['一覧'] = block(html, r'<div class="phase-cards">.*?<h2[^>]*id="teacher"')
        for name, part in places.items():
            for d in DAYS:
                if f'href="{BASE}teacher/{d}"' not in part:
                    errors.append(f'{page}: {name}に、{d} の講師用の手引きへのリンクがない')
    # Day のページと手引きは、タブで行き来できる。前へ・次へと、Day の本文からは、手引きに進まない
    for d in DAYS:
        for page, active in ((f'{d}.html', d), (f'teacher/{d}.html', f'teacher/{d}')):
            tabs = re.findall(r'<a class="tab( is-active)?" href="([^"]*)"', block(pages[page], r'<div class="tabs".*?</div>'))
            want = [(' is-active' if t == active else '', BASE + t) for t in (d, f'teacher/{d}')]
            if tabs != want:
                errors.append(f'{page}: 「教材」「講師用」のタブが正しくない {tabs}')
            pager = block(pages[page], r'<nav class="pager".*?</nav>')
            if not pager or 'teacher/' in pager:
                errors.append(f'{page}: 「前へ・次へ」がないか、講師用の手引きにリンクしている')
        if re.search(r'href="[^"]*teacher/', block(pages[f'{d}.html'], r'<article.*?</article>')):
            errors.append(f'{d}.html: 本文から、講師用の手引きにリンクしている')

    # 本文の折りたたみ・見出し・図
    for page in PAGES:
        a = Article()
        a.feed(pages[page])
        errors += [f'{page}: {e}' for e in a.errors]
        if 'markdown="1"' in pages[page]:
            errors.append(f'{page}: markdown="1" が残っている（中が HTML になっていない）')
        if re.search(r'\|\s*[-—–]+\s*\|', pages[page]):
            errors.append(f'{page}: 表が文字のまま出ている（表のあとに空行を入れる）')
        if page in HIDDEN_FIGURES:
            if a.shown & HIDDEN_FIGURES[page] or not HIDDEN_FIGURES[page] <= a.hidden:
                errors.append(f'{page}: 答えの図が、折りたたみの中だけに入っていない')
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
