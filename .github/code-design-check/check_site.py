#!/usr/bin/env python3
"""「コードの設計とデザインパターン」の、組み立てたサイトを確かめる。

使い方: python3 .github/code-design-check/check_site.py 組み立てたサイトのフォルダ
（_site/code_design などを渡す。Python 3 の標準ライブラリだけで動く）

1. ページがそろい、比較のコード（examples）が入っていない
2. 教材の中のリンク・CSS・JS の行き先（#見出し も）が、すべてある
   （GitHub へのリンクは main を指し、マージするまで開けないので、確かめない）
3. 準備中の Day（curriculum.yml で ready: false）にリンクしていない
4. 折りたたみと囲みの中が HTML になっている。折りたたみは閉じておき、中に見出し（h2・h3）と別の折りたたみを置かない
5. 問いの答えになる言葉と、パターンの名前が、開く前・比べる前に見えない
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.normpath(os.path.join(HERE, '..', '..', 'code_design'))
BASE = '/code_design/'
# 公開している Day と、そのページの決まり
#   spoilers：折りたたみの中にだけ置く言葉（受講者が答えを書く前に見えると、答えになる）
#   names・reveal：パターンの名前（呼び方がいくつかあれば、全部）と、初めて名前を出してよい見出し
#   title_names：ページの題名と見出しに出さない言葉。書かなければ names と同じ
#   （Day 2 は、クラス名 ReservationFactory が比べる前から本文に出るので、「Factory」は題名と見出しでだけ禁止する。
#   Day 3 の InquiryState に入っている「State」も同じ）
DAYS = {
    'day1': {
        'spoilers': ['PrepaidPayment', 'PrepaidLedger', 'PREPAID', 'InsufficientBalanceException', '6か所', '登録の1行', '全部開いて'],
        'names': ['Strategy'],
        'reveal': 'この形の名前',
    },
    'day2': {
        'spoilers': ['expiresAt', 'plusDays', 'コンパイルエラー', '5日', '1行ずつ', 'Web 予約用のクラスに依存'],
        'names': ['単純な Factory', 'Factory Method', 'ファクトリー', '作り方を1か所に集める'],
        'title_names': ['Factory', 'ファクトリー', '作り方を1か所に集める'],
        'reveal': 'この形の名前',
    },
    'day3': {
        'spoilers': ['OnHold', 'ON_HOLD', '3か所', '登録の1行', '足し忘れ', '保留を解いた日時から', '状態の数だけ', '逆になりました'],
        'names': ['ステート'],
        'title_names': ['State', 'ステート'],
        'reveal': 'この形の名前',
    },
    'day4': {
        'spoilers': ['CalendarUpdater', 'SharedCalendar', '5か所', '登録の1行', '足し忘れ', 'コンパイルエラー', '弱いところ',
                     'KeyService', 'issueCode', '4か所', '一つのまとまり', '直す量は'],
        'names': ['Observer', 'オブザーバー', 'リスナー'],
        'reveal': 'この形の名前',
    },
}
PAGES = ['index.html'] + [f'{d}.html' for d in DAYS]
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path'}


class Article(HTMLParser):
    """本文（id="article"）の中の、折りたたみ・見出しと、開く前に見える文字を調べる"""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.shown = ''       # 折りたたみの外の文字と、折りたたみの summary
        self.hidden = ''      # 折りたたみの中の文字
        self.headings = ''    # 見出し（h2・h3）の文字。site.js が、ページの目次に並べる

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
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        if not self.stack:
            return
        if {'h2', 'h3'} & set(self.stack):
            self.headings += data
        if 'details' in self.stack and 'summary' not in self.stack:
            self.hidden += data
        else:
            self.shown += data
        # HTML にならなかった Markdown が、文字のまま残っていないか
        if not {'pre', 'code'} & set(self.stack) and re.search(r'\*\*|```|\]\(|^\s*\|.*\|', data):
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
        errors += [f'{page}: {e}' for e in article.errors]
        day = DAYS.get(page[:-len('.html')])
        if day is None:
            continue
        for word in day['spoilers']:
            if word in article.shown:
                errors.append(f'{page}: 答えになる「{word}」が、折りたたみを開く前に見える')
            if word not in article.hidden:
                errors.append(f'{page}: 「{word}」が折りたたみの中にない（本文を変えたら、spoilers も直す）')
        before, found, _ = article.shown.partition(day['reveal'])
        if not found:
            errors.append(f'{page}: 「{day["reveal"]}」の節がない')
        for name in day['names']:
            if name in before + article.hidden:
                errors.append(f'{page}: パターンの名前「{name}」が、「{day["reveal"]}」の節より前か、折りたたみの中に出ている')
            if found and name not in article.shown:
                errors.append(f'{page}: パターンの名前「{name}」が本文にない（本文を変えたら、names も直す）')
        title = re.search(r'<title>(.*?)</title>', html, re.S)
        if not title:
            errors.append(f'{page}: ページの題名（title）がない')
        for name in day.get('title_names', day['names']):
            if title and name in title[1]:
                errors.append(f'{page}: ページの題名（title）に、パターンの名前「{name}」がある')
            if name in article.headings:
                errors.append(f'{page}: 見出しにパターンの名前「{name}」がある（ページの目次に、比べる前から出てしまう）')
        m = re.search(r'<div class="done-check">(.*?)</div>', html, re.S)
        if not m or '<ul>' not in m.group(1):
            errors.append(f'{page}: done-check の囲みがないか、中が HTML になっていない')

    # 一覧とメニュー（curriculum.yml）にも、パターンの名前を出さない
    menu = re.sub(r'#.*', '', open(os.path.join(COURSE, '_data', 'curriculum.yml'), encoding='utf-8').read())
    for name in ('Strategy', 'Factory', 'State', 'Observer', 'Adapter', 'Decorator'):
        if name in menu:
            errors.append(f'curriculum.yml: パターンの名前「{name}」が出ている')

    if errors:
        print('\n'.join(['NG:'] + errors))
        return 1
    print(f'OK  {len(pages)} ページ、教材の中のリンク {checked} か所、折りたたみの決まりを確かめた')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
