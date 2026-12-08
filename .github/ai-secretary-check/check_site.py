#!/usr/bin/env python3
"""「AI秘書を動かして、仕組みを調べる」の、組み立てたサイトを確かめる。

使い方: python3 .github/ai-secretary-check/check_site.py 組み立てたサイトのフォルダ
（公開の手順で組み立てた _site/ai_secretary などを渡す。Python 3 の標準ライブラリだけで動く）

1. ページがそろい、ローカル版のアプリ（app）が入っていない
2. ページの中のリンク・CSS・JS の行き先（#見出し も）が、すべてある
3. 準備中の回（curriculum.yml で ready: false）にリンクしていない
4. 折りたたみと囲みの中が HTML になっている。折りたたみは閉じておき、中に見出し（h2・h3）と別の折りたたみを置かない
5. 選ぶ・書くまで開けない折りたたみ（data-after）は、同じページにある問い・欄を指す
6. 導入と各回の折りたたみには、どれも data-after がある。実行記録には「教材用の再現」の印がある。答えになる文は、折りたたみの外に出ていない
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.normpath(os.path.join(HERE, '..', '..', 'ai_secretary'))
BASE = '/ai_secretary/'
# 折りたたみの外（開く前に見えるところ）に出してはいけない文。ページごとに、答えになる文を書く
SPOILERS = {
    'index.html': ['15時'],
    'intro.html': ['15時', '変更連絡を見なかった'],
    'day2.html': ['連絡の上の根拠', 'Memory（記憶）', '出力の引用元も [確定した予定] です'],
    'day3.html': ['予定を変える操作は、誰もしていない', 'AI に向けた指示のような文', '保存されている値は 15:00 のまま',
                  '確定の操作を受け付けた」と「保存失敗」の2行', 'プロンプトインジェクション** は'],
    'mcp.html': ['ツールは1つだけで、読むだけです', '返り値は、秘書アプリの確定した予定と同じです', 'mode=ro', '同じ保存先の', '同じ保存先を読んで'],
    'day4.html': ['最初に読むのは、確定した予定です', '始まりの状態（確定した予定）が違ったから', 'それでも、変更案は出しません'],
    'day1.html': ['入っていない（索引は水曜 21:00 のまま）', 'どの資料にも、「中央公民館の2階」とは書いてありません',
                  '次に調べるのは、資料の取り込み', '次に調べるのは、モデルへの指示', '集合場所は確かめられない', 'ハルシネーション（幻覚）'],
}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path'}


class Article(HTMLParser):
    """本文（id="article"）の中の、折りたたみ・見出し・問い・記録を調べる"""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.order = []        # ('choice' か 'memo' か 'after', id) を、出てきた順に
        self.outside = []      # 折りたたみの外の文字
        self.records = 0
        self.details = 0
        self.unlocked = 0      # 選ぶ・書く前から開ける折りたたみ
        self.badges = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if not self.stack and attrs.get('id') != 'article':
            return
        inside = 'details' in self.stack
        if tag == 'details':
            self.details += 1
            if 'data-after' not in attrs:
                self.unlocked += 1
        if tag == 'details' and ('open' in attrs or inside):
            self.errors.append('初めから開いている折りたたみか、折りたたみの中の折りたたみがある')
        if inside and tag in ('h2', 'h3'):
            self.errors.append('折りたたみの中に見出しがある（目次に、開く前から出てしまう）')
        if 'summary' in self.stack:
            self.errors.append(f'summary の中に <{tag}> がある（文字だけにする）')
        if tag == 'img' and not attrs.get('alt'):
            self.errors.append(f'図 {attrs.get("src")} に alt がない')
        if 'data-choice' in attrs:
            self.order.append(('choice', attrs['data-choice']))
        if 'data-memo' in attrs:
            self.order.append(('memo', attrs['data-memo']))
        if 'data-after' in attrs:
            if not (attrs['data-after'] or '').split():
                self.errors.append(f'<{tag}> の data-after が空（どの問い・欄のあとに開くかを書く）')
            if tag not in ('details', 'button'):
                self.errors.append(f'data-after が折りたたみ・ボタン以外（<{tag}>）に付いている')
            self.order.append(('after', attrs['data-after']))
        cls = attrs.get('class', '').split()
        if 'record' in cls or 'sim' in cls:  # 実行記録と、教材用の操作画面
            self.records += 1
        if 'replay-badge' in cls:
            self.badges += 1
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        if not self.stack:
            return
        # 閉じた折りたたみでも、summary の文字は見える
        if 'details' not in self.stack or 'summary' in self.stack:
            self.outside.append(data)
        # HTML にならなかった Markdown が、文字のまま残っていないか
        if not {'pre', 'code', 'textarea'} & set(self.stack) and re.search(r'\*\*|```|\]\(|^\s*\|.*\|', data):
            self.errors.append(f'Markdown が文字のまま残っている: {data.strip()[:40]}')


def read_curriculum():
    """curriculum.yml を行ごとに読み、回の (url, ready) と、ほかに公開するページ（解答例・準備）を返す（PyYAML がなくても動くように）"""
    items, answers, url, in_phases = {}, [], None, False
    for line in open(os.path.join(COURSE, '_data', 'curriculum.yml'), encoding='utf-8'):
        if line.startswith('phases:'):
            in_phases = True
        m = re.match(r'\s*(?:- )?url: /(\w+)', line)
        if m and not in_phases:
            answers.append(m[1])  # 回の一覧の外のページ（ローカル版の準備など）。いつも公開する
            continue
        if m:
            url = m[1]
            items[url] = True
        elif re.match(r'\s*ready:\s*false', line):
            items[url] = False
        m = re.match(r'\s*answer: /(\S+)', line)
        if m:
            answers.append(m[1])
    return items, answers


def main(site):
    errors = []
    items, answers = read_curriculum()
    expected = ['index.html'] + [f'{u}.html' for u, r in items.items() if r] + [f'{a}.html' for a in answers]

    pages = {}
    for folder, _, names in os.walk(site):
        for name in names:
            path = os.path.join(folder, name)
            rel = os.path.relpath(path, site).replace(os.sep, '/')
            if name.endswith('.html'):
                pages[rel] = open(path, encoding='utf-8').read()
            elif not rel.startswith('assets/'):
                errors.append(f'公開してはいけないファイル: {rel}')
    if sorted(pages) != sorted(expected):
        errors.append(f'ページの過不足: {sorted(set(pages) ^ set(expected))}')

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

    for url, ready in items.items():
        if (f'href="{BASE}{url}"' in pages.get('index.html', '')) != ready:
            errors.append(f'index.html: {url} は ready={ready} なのに、一覧のリンクが合わない')

    for page, html in pages.items():
        article = Article()
        article.feed(html)
        errors += [f'{page}: {e}' for e in article.errors]
        # 選ぶ・書くまで開けない折りたたみは、同じページにある問い・欄を指す
        # （実行記録の「何を見た？」は、記録を読んでから選ぶので、問いより前に置くことがある）
        seen = {ids for kind, ids in article.order if kind != 'after'}
        for kind, ids in article.order:
            for i in ids.split() if kind == 'after' else []:
                if i not in seen:
                    errors.append(f'{page}: data-after の {i} が、このページの問い・欄にない')
        # 導入と各回の折りたたみは、答えか記録の中身なので、どれも選ぶ・書くまで開けない
        if (page == 'intro.html' or re.fullmatch(r'day\d+\.html', page)) and article.unlocked:
            errors.append(f'{page}: 選ぶ・書く前から開ける折りたたみが {article.unlocked} 個ある（data-after がない）')
        if article.records != article.badges:
            errors.append(f'{page}: 実行記録と操作画面 {article.records} 個のうち、「教材用の再現」の印があるのは {article.badges} 個')
        outside = ''.join(article.outside)
        for text in SPOILERS.get(page, []):
            if text in outside:
                errors.append(f'{page}: 答えになる文「{text}」が、折りたたみの外に出ている')
        if page in ('intro.html',) or re.fullmatch(r'day\d+\.html', page):
            m = re.search(r'<div class="done-check">(.*?)</div>', html, re.S)
            if not m or '<ul>' not in m.group(1):
                errors.append(f'{page}: 完了チェックの囲みがないか、中が HTML になっていない')

    # 実行記録の「何を見た？」に、モデルに送った文章の全文が出ている
    day1 = pages.get('day1.html', '')
    for text in ('[資料2] 真帆（共同幹事）・木曜 19:10', '質問：土曜のボードゲーム会、集合場所はどこ？', '14時集合です。[資料1]'):
        if text not in day1:
            errors.append(f'day1.html: 実行記録に「{text}」がない')

    if errors:
        print('\n'.join(['NG:'] + errors))
        return 1
    print(f'OK  {len(pages)} ページ、リンク {checked} か所、折りたたみと問いの決まりを確かめた')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
