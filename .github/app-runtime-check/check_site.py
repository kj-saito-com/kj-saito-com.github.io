#!/usr/bin/env python3
"""「Webアプリが動くしくみと調べ方」の、組み立てたサイトを確かめる。

使い方: python3 .github/app-runtime-check/check_site.py 組み立てたサイトのフォルダ
（公開の手順で組み立てた _site/app_runtime などを渡す。Python 3 の標準ライブラリだけで動く）

1. ページがそろい、演習のアプリと、図を作るスクリプトが入っていない
2. ページの中のリンク・図・CSS・JS の行き先（#見出し も）が、すべてある
3. 準備中の Day（curriculum.yml で ready: false）にリンクしていない
4. 折りたたみと囲みの中が HTML になっている。折りたたみは閉じておき、中に見出し（h2・h3）と別の折りたたみを置かない
5. 答えの図は、折りたたみの中にだけ置く
6. 処理を追う図は、決めた Day の折りたたみの中に1つだけあり、手の数と、手が指す部品の名前が合っている
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.normpath(os.path.join(HERE, '..', '..', 'app_runtime'))
BASE = '/app_runtime/'
# 公開している Day と、そのページで折りたたみの中にだけ置く図（受講者が書く前に見えると、答えになる）
DAYS = {
    'day1': {'flow'},
    'day2': {'field', 'argument'},
    'day3': {'timing', 'key'},
    'day4': {'localhost', 'db'},
    'day5': {'memory', 'processes', 'shared'},
}
# 処理を追う図（_includes の ◯◯-trace.html）がある Day と、手の数
TRACES = {'day2': 4, 'day5': 6}
PAGES = ['index.html', 'setup.html', 'logs.html'] + [f'{d}.html' for d in DAYS] + [f'answers/{d}.html' for d in DAYS]
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path'}


class Article(HTMLParser):
    """本文（id="article"）の中の、折りたたみ・見出し・図の位置を調べる"""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.shown = set()    # 折りたたみの外にある図
        self.hidden = set()   # 折りたたみの中にある図
        self.traces = 0       # 処理を追う図の数
        self.steps = []       # 処理を追う図の、手ごとの属性
        self.names = {'data-el': set(), 'data-hl': set()}   # 図の部品と、ソースの部分の名前

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if not self.stack and attrs.get('id') != 'article':
            return
        inside = 'details' in self.stack
        if tag == 'details' and ('open' in attrs or inside):
            self.errors.append('初めから開いている折りたたみか、折りたたみの中の折りたたみがある')
        if inside and tag in ('h2', 'h3'):
            self.errors.append('折りたたみの中に見出しがある（目次に、開く前から出てしまう）')
        if 'summary' in self.stack:
            self.errors.append(f'summary の中に <{tag}> がある（文字だけにする）')
        if tag == 'img':
            name = os.path.splitext(os.path.basename(attrs.get('src', '')))[0]
            (self.hidden if inside else self.shown).add(name)
            if not attrs.get('alt'):
                self.errors.append(f'図 {name} に alt がない')
        if 'data-trace' in attrs:
            self.traces += 1
            if not inside:
                self.errors.append('処理を追う図が、折りたたみの外にある')
        if tag == 'li' and 'data-show' in attrs:
            self.steps.append(attrs)
        else:
            for key, names in self.names.items():
                if key in attrs:
                    names.add(attrs[key])
        if tag not in VOID:
            self.stack.append(tag)

    def check_traces(self, count):
        """処理を追う図の数・手の数と、手が指す名前。count は手の数（図がないページは 0）"""
        if self.traces != (1 if count else 0) or len(self.steps) != count:
            self.errors.append(f'処理を追う図が {self.traces} つ、手が {len(self.steps)} つある（手は {count} のはず）')
        for number, step in enumerate(self.steps, 1):
            for key, target in (('data-show', 'data-el'), ('data-fig', 'data-el'), ('data-hl', 'data-hl')):
                unknown = set((step.get(key) or '').split()) - self.names[target]
                if unknown:
                    self.errors.append(f'処理を追う図の {number} 手目の {key} に、ない名前がある: {sorted(unknown)}')

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        # HTML にならなかった Markdown が、文字のまま残っていないか
        if self.stack and not {'pre', 'code'} & set(self.stack) and re.search(r'\*\*|```|\]\(|^\s*\|.*\|', data):
            self.errors.append(f'Markdown が文字のまま残っている: {data.strip()[:40]}')


def main(site):
    errors = []
    pages = {}
    for folder, _, names in os.walk(site):
        for name in names:
            path = os.path.join(folder, name)
            rel = os.path.relpath(path, site).replace(os.sep, '/')
            if name.endswith('.html'):
                pages[rel] = open(path, encoding='utf-8').read()
            elif not rel.startswith('assets/'):
                errors.append(f'公開してはいけないファイル: {rel}')
    if sorted(pages) != sorted(PAGES):
        errors.append(f'ページの過不足: {sorted(set(pages) ^ set(PAGES))}')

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

    # 準備中の Day は、ページもリンクもない（curriculum.yml を行ごとに読む。PyYAML がなくても動くように）
    ready = {}
    for line in open(os.path.join(COURSE, '_data', 'curriculum.yml'), encoding='utf-8'):
        m = re.match(r'\s*url: /(\w+)', line)
        if m:
            day = m[1]
            ready[day] = True
        elif re.match(r'\s*ready:\s*false', line):
            ready[day] = False
    if {d for d, r in ready.items() if r} != set(DAYS):
        errors.append(f'curriculum.yml の ready と、このスクリプトの DAYS が違う: {ready}')
    for day, is_ready in ready.items():
        if (f'href="{BASE}{day}"' in pages['index.html']) != is_ready:
            errors.append(f'index.html: {day} は ready={is_ready} なのに、一覧のリンクが合わない')

    for page, html in pages.items():
        article = Article()
        article.feed(html)
        article.check_traces(TRACES.get(page[:-len('.html')], 0))
        errors += [f'{page}: {e}' for e in article.errors]
        hidden = DAYS.get(page[:-len('.html')])
        if hidden is not None:
            if hidden & article.shown or not hidden <= article.hidden:
                errors.append(f'{page}: 折りたたみの中にだけ置く図 {sorted(hidden)} の場所が違う')
            for name, tag in (('done-check', '<ul>'), ('callout important', '<span class="box-title">先に書く')):
                m = re.search(rf'<div class="{name}">(.*?)</div>', html, re.S)
                if not m or tag not in m.group(1):
                    errors.append(f'{page}: {name} の囲みがないか、中が HTML になっていない')

    if errors:
        print('\n'.join(['NG:'] + errors))
        return 1
    print(f'OK  {len(pages)} ページ、リンクと図 {checked} か所、折りたたみの決まりを確かめた')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
