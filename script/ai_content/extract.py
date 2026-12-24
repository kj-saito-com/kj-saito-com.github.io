"""ビルド後の HTML から、学習用に公開してよい本文だけを取り出し、節ごとの Markdown にする。

ほかの処理から使う関数（ファイルは書き出さない）：

- SiteIndex(site, courses)：公開ページの一覧。courses は discover_public の結果
- SiteIndex.prepared(page)：除外を済ませた本文。article_html は、リンクを変換する前の HTML（入力の指紋用。保存・公開しない）
- references(index, page)：本文が参照するリンクと画像の、公開判定と正規化した URL（入力の指紋用）
- extract_page(index, page)：節・学習目標・演習・完了チェックと、除外した件数

除外を先に、変換を後に行う。エラーと件数には、規則名とページの ID だけを出し、除外した内容は出さない。
"""
from __future__ import annotations

import copy
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from bs4 import NavigableString, Tag
from bs4.element import PreformattedString

from .discover import PRIVATE_FOLDERS, InputError, Page, ScopeError, _soup, link_path

SIM_TEXT = '画面上で操作する演習があります'
DYNAMIC_CHOICE_TEXT = '選択肢は教材画面で確認してください'

# class と CSS だけで隠しているもの（HTML からは分からないので、ここに並べる）
CSS_HIDDEN = '.trace-fig-scroll, .trace-current, .trace-now, .trace-count, .sim-convo'
# 規則名 → 要素ごと除外するもの。上から順に当てはめる
EXCLUDE_RULES = {
    'details': 'details',
    'conditional': '[data-after], [data-hide-until]',
    'hidden': '[hidden]',
    'css_hidden': CSS_HIDDEN,
    'not_text': 'script, style, template, noscript, iframe, object, canvas, svg, video, audio',
}
HIDDEN_STYLE = re.compile(r'display\s*:\s*none|visibility\s*:\s*hidden', re.I)
# 問いの文ではない、画面の操作のための部品
CONTROLS = '.choice-actions, .memo-note, .memo-actions, button, input, textarea'

# 教材のリポジトリの中で、完成したコードや解答を置くフォルダ
REPOSITORY = ['kj-saito-com', 'kj-saito-com.github.io']
REPOSITORY_HOSTS = {'github.com', 'raw.githubusercontent.com'}
REPOSITORY_PRIVATE = PRIVATE_FOLDERS | {'solutions', 'reference-app'}
# ページのほかに、リンクを残してよいファイル（_site からの相対パス）
PUBLIC_FILES = frozenset({
    'java_sql_spring_curriculum/phase2/books-sample.sql',
    'java_sql_spring_curriculum/phase2/books-bulk.sql',
})

# 節番号・「Day N の」・空白を除いた見出しと、完全に一致させる
HEADINGS_OF = {
    'objective': {'学習の目的と背景', '学習の目的', 'この日の要点', 'この日のゴール', 'この回のゴール', 'ゴール',
                  '到達目標', '4つの到達目標'},
    'exercise': {'実践課題（演習）', '実践課題', '演習', 'コア演習（必須）', '発展演習（オプション）'},
    'check': {'完了チェック'},
}
# 「演習1：…」「発展課題2: …」のように、番号の付いた見出しは、1つの演習として扱う
EXERCISE_HEADING = re.compile(r'(発展)?(演習|課題)\d+([〜・-]\d+)*($|[:：（(])')
# 演習の見出しの直下に本文がないときに、優先する小見出しと、避ける小見出し
TASK_HEADING = re.compile(r'課題($|[（(])')
ANSWER_HEADING = re.compile(r'解答|回答例|模範|正解|答え(合わせ|の例|$)|ヒント|手がかり')
CLASSES_OF = {'key-points': 'objective', 'done-check': 'check', 'write-first': 'exercise'}
WRITE_FIRST = '先に書く'

HEADING_TAGS = ('h1', 'h2', 'h3', 'h4', 'h5', 'h6')
CONTAINER_TAGS = ('div', 'section', 'article', 'main', 'aside', 'header', 'footer', 'nav',
                  'form', 'fieldset', 'p', 'figcaption')
# 画面では間を空けて並ぶ、短い見出しの部品（文字が続いてしまわないように、後ろに空白を足す）
LABELS = '.phase-badge, .day-num, .record-name, .record-time, .doc-title, .msg-who, .who, .cite-chip, .box-title'
BREAK = '\x1f'      # <br> の仮の印

# 解答などへのリンクが文の途中にあるとき、文が欠けないように、代わりに置く文字
PRIVATE_LINK_TEXT = '該当資料'
# 文や行の区切りになる要素（この外側の文字は、同じ文とみなさない）
LINE_TAGS = [*HEADING_TAGS, *CONTAINER_TAGS, 'ul', 'ol', 'li', 'dl', 'dt', 'dd', 'table', 'caption', 'tr', 'th', 'td',
             'pre', 'figure', 'blockquote', 'hr', 'br']
# 前の文字が助詞・読点・開き括弧で終わるか、後ろに文が続けば、文の途中とみなす
SENTENCE_BEFORE = re.compile(r'\w\s*[はがをにでとのもやへ、（(「『]\s*$')
SENTENCE_AFTER = re.compile(r'\s*(?:。|(?![|｜/／・→←»>])[\s\S]*\w)')


# ---- 結果 ----

@dataclass(frozen=True)
class Link:
    kind: str           # page・file・external は URL を残す。text は文字だけ残す。private は文字も除く
    url: str | None


@dataclass(frozen=True)
class Image:
    url: str
    file: str | None    # サイトからの相対パス。外部の画像は None


@dataclass(frozen=True)
class References:
    links: tuple
    images: tuple


@dataclass(frozen=True)
class Prepared:
    article: Tag        # 書き換えない（変換するときは複製する）
    anchors: frozenset  # 除外後の本文に残っている ID
    excluded: dict      # 規則名 → 件数

    @property
    def article_html(self):
        return str(self.article)


@dataclass(frozen=True)
class Section:
    section_id: str
    anchor: str | None      # HTML の見出し ID。ない見出しと、最初の見出しより前は None
    level: int              # 見出しの深さ。最初の見出しより前は 0
    heading_path: tuple
    source_url: str
    blocks: tuple           # Markdown。途中で分割しない単位（段落・リスト・表・コードなど）を、本文の順に並べる
    images: tuple           # 本文の順の Image


@dataclass(frozen=True)
class Item:
    """学習目標・演習・完了チェックの候補。本文は持たず、出典だけを示す。"""
    item_id: str            # section_id から始まる
    section_id: str         # 本文のある節。見出しの直下に本文がなければ、下の小見出しの節
    source_kind: str        # heading・choice・markup
    block_indexes: tuple    # その節の blocks の番号（0始まり）。空にはしない


@dataclass(frozen=True)
class ExtractedPage:
    page: Page
    sections: tuple
    objectives: tuple
    exercises: tuple
    checks: tuple
    excluded: dict      # 規則名 → 件数
    notes: dict         # 見つからなかったもの・本文のない候補・説明の足りない図 → 件数


# ---- 除外 ----

def _remove(elements):
    count = 0
    for element in elements:
        if not element.decomposed:      # 外側と一緒に消えたものは数えない
            element.decompose()
            count += 1
    return count


def _prepare(site, page):
    soup = _soup(site, page.file)
    articles = soup.select('article#article')
    if len(articles) != 1:
        raise ScopeError('本文（article#article）が1つでない', page.page_id)
    article = articles[0]
    excluded = Counter()
    for comment in article.find_all(string=lambda text: isinstance(text, PreformattedString)):
        comment.extract()
    for rule, selector in EXCLUDE_RULES.items():
        excluded[rule] += _remove(article.select(selector))
    excluded['hidden'] += _remove(article.find_all(style=HIDDEN_STYLE))
    for sim in article.select('[data-sim]'):
        if not sim.decomposed:
            text = soup.new_tag('p')
            text.string = SIM_TEXT
            sim.insert_before(text)
            sim.decompose()
            excluded['sim'] += 1
    _remove(article.select(CONTROLS))
    for select in article.select('select'):
        select.replace_with(f'（{DYNAMIC_CHOICE_TEXT}）')
    anchors = frozenset(element['id'] for element in article.find_all(id=True))
    return Prepared(article, anchors, {rule: n for rule, n in excluded.items() if n})


# ---- リンクと画像 ----

def _external_url(href):
    parts = urlsplit(href.strip())
    if not parts.netloc or parts.scheme not in ('', 'http', 'https'):
        return None
    url = parts._replace(scheme=parts.scheme or 'https').geturl()
    return re.sub(r'[\s()<>]', lambda m: f'%{ord(m[0]):02X}', url)


def _is_repository_answer(href):
    parts = urlsplit(href.strip())
    segments = unquote(unquote(parts.path)).lower().split('/')[1:]
    return (parts.hostname in REPOSITORY_HOSTS and segments[:2] == REPOSITORY
            and bool(REPOSITORY_PRIVATE & set(segments[2:])))


class SiteIndex:
    """公開ページの一覧と、除外を済ませた本文。1回の実行の間だけ使う。"""

    def __init__(self, site, courses):
        self.site = Path(site)
        self.pages = {page.file: page for course in courses for page in course.pages}
        self.private = {file for course in courses for file in course.private_files}
        self._prepared = {}

    def prepared(self, page):
        if page.file not in self._prepared:
            self._prepared[page.file] = _prepare(self.site, page)
        return self._prepared[page.file]

    def link(self, href, page):
        path = link_path(href, unquote(page.url), page.page_id)
        if path is None:
            url = _external_url(href)
            if url is None:
                return Link('text', None)
            return Link('private', None) if _is_repository_answer(href) else Link('external', url)
        name = path[1:]
        if not name or name.endswith('/'):
            files = [name + 'index.html']
        elif name.endswith('.html'):
            files = [name]
        else:
            files = [name + '.html', name + '/index.html']
        if PRIVATE_FOLDERS & set(name.lower().split('/')) or self.private & set(files):
            return Link('private', None)
        for file in files:
            if file in self.pages:
                return Link('page', self._page_url(self.pages[file], href))
        if name in PUBLIC_FILES and self._exists(name):
            return Link('file', quote(path))
        return Link('text', None)

    def _page_url(self, target, href):
        """リンク先の節が、除外したところにあるときは、ページまでの URL にする。"""
        fragment = unquote(urlsplit(href.strip()).fragment)
        if fragment and fragment in self.prepared(target).anchors:
            return f'{target.url}#{quote(fragment)}'
        return target.url

    def image(self, src, page):
        """data: など、URL として残せない画像は None"""
        path = link_path(src, unquote(page.url), page.page_id)
        if path is None:
            url = _external_url(src)
            return Image(url, None) if url else None
        segments = path[1:].split('/')
        if segments[0] != page.page_id.split('/')[0] or PRIVATE_FOLDERS & {s.lower() for s in segments}:
            raise ScopeError('公開範囲の外の画像', page.page_id)
        if not self._exists(path[1:]):
            raise InputError('画像がない', page.page_id)
        return Image(quote(path), path[1:])

    def _exists(self, file):
        path = (self.site / file).resolve()
        return self.site.resolve() in path.parents and path.is_file()


def references(index, page):
    article = index.prepared(page).article
    images = (index.image(img.get('src'), page) for img in article.select('img'))
    return References(tuple(index.link(a['href'], page) for a in article.select('a[href]')),
                      tuple(image for image in images if image))


def _text_beside(anchor, siblings):
    """同じ段落・同じ行の中で、リンクの前（previous_siblings）か後ろ（next_siblings）にある文字。ほかのリンクの文字は除く。"""
    found, node = [], anchor
    while node is not None and node.name not in LINE_TAGS:
        for sibling in getattr(node, siblings):
            if not isinstance(sibling, Tag):
                found.append(str(sibling))
            elif sibling.name in LINE_TAGS or sibling.find(LINE_TAGS):
                return found
            elif sibling.name != 'a':
                found.append(''.join(text for text in sibling.find_all(string=True) if not text.find_parent('a')))
        node = node.parent
    return found


def _in_sentence(anchor):
    """リンクを除くと文が欠けるか。メニュー・一覧・表のセルなどに、単独で置いたリンクは False"""
    if anchor.find_parent('nav') or any(name.startswith('sidebar-') for name in anchor.get('class') or []):
        return False
    before = ''.join(reversed(_text_beside(anchor, 'previous_siblings')))
    after = ''.join(_text_beside(anchor, 'next_siblings'))
    return bool(SENTENCE_BEFORE.search(before) or SENTENCE_AFTER.match(after))


# ---- Markdown の部品 ----

def _spaces(text):
    """全角の空白は残す。"""
    return re.sub(r'[ \t\r\n\f]+', ' ', text)


def _plain(element):
    return _spaces(element.get_text()).strip()


def _escape(text):
    return re.sub(r'\\(?=[!-/:-@\[-`{-~])|[`*]|<(?=[A-Za-z/!?])', lambda m: '\\' + m[0], text)


def _escape_start(line):
    """文の始まりが、見出し・リスト・引用の記号に見えないようにする。"""
    line = re.sub(r'^(#{1,6} |[-+] |>)', r'\\\1', line)
    return re.sub(r'^(\d+)([.)] )', r'\1\\\2', line)


def _ticks(text, least):
    return '`' * max(least, max(map(len, re.findall('`+', text)), default=0) + 1)


def _code_span(text):
    text = text.replace('\n', ' ')
    if not text.strip():
        return text
    pad = ' ' if text[0] in '` ' or text[-1] in '` ' else ''
    ticks = _ticks(text, 1)
    return f'{ticks}{pad}{text}{pad}{ticks}'


def _alt(text):
    return re.sub(r'([\\\[\]])', r'\\\1', _spaces(text).strip())


def _wrap(text, before, after):
    """前後の空白を外に出して、記号ではさむ。"""
    inner = text.strip(' ')
    if not inner:
        return text
    start = text.index(inner)
    return f'{text[:start]}{before}{inner}{after}{text[start + len(inner):]}'


def _indent(text, width):
    """2行目からを字下げする。"""
    first, *rest = text.split('\n')
    return '\n'.join([first, *(' ' * width + line if line else '' for line in rest)])


def _join(blocks):
    result = ''
    for block in blocks:
        gap = '\n' if re.match(r'(- |\d+\. )', block) else '\n\n'
        result += (gap if result else '') + block
    return result


def _code_block(element):
    text = element.get_text()
    first = next(iter(element.children), None)
    if isinstance(first, NavigableString) and first.startswith('\n'):
        text = text[1:]     # <pre> の直後の改行は、画面に出ない
    if text.endswith('\n'):
        text = text[:-1]
    language = ''
    parent = element.find_parent(class_=re.compile('^language-'))
    for tag in (element, element.find('code'), parent):
        for name in (tag.get('class') or []) if tag else []:
            match = re.fullmatch(r'language-([\w+#.-]+)', name)
            if match and match[1] != 'plaintext':
                language = language or match[1]
    ticks = _ticks(text, 3)
    return f'{ticks}{language}\n{text}\n{ticks}'


def _span(cell, name):
    value = str(cell.get(name, ''))
    return max(1, min(int(value), 100)) if re.fullmatch(r'[0-9]+', value) else 1


def _grid(rows):
    """結合したセルの値を、またがるすべてのマスに入れる。rows は (値, 列の数, 行の数) の一覧"""
    grid, carried = [], {}
    for row in rows:
        cells, line, following = list(row), [], {}
        while cells or any(column >= len(line) for column in carried):
            column = len(line)
            if column in carried:
                text, left = carried[column]
                width = 1
            elif cells:
                text, width, height = cells.pop(0)
                left = height - 1
            else:
                text, width, left = '', 1, 0
            for offset in range(width):
                line.append(text)
                if left:
                    following[column + offset] = (text, left - 1)
        carried = following
        grid.append(line)
    return grid


# ---- 本文を節に分ける ----

@dataclass
class _Section:
    local_id: str
    anchor: str | None
    level: int
    path: tuple
    blocks: list = field(default_factory=list)
    images: list = field(default_factory=list)


@dataclass
class _Mark:
    """見出しではなく、HTML の印（問い・囲み）から見つけた候補"""
    kind: str
    source: str
    question_id: str | None
    section: _Section
    start: int
    end: int


def _mark_of(element):
    """印の付いた要素なら (種類, 根拠, 問いの ID)"""
    if element.has_attr('data-choice'):
        return 'exercise', 'choice', element['data-choice'] or None
    if element.has_attr('data-memo'):
        return 'exercise', 'markup', element['data-memo'] or None
    classes = element.get('class') or []
    for name, kind in CLASSES_OF.items():
        if name in classes:
            return kind, 'markup', None
    title = element.select_one('.box-title') if 'callout' in classes else None
    if title and re.sub(r'（.*）$', '', _plain(title)) == WRITE_FIRST:
        return 'exercise', 'markup', None
    return None


class _Converter:
    def __init__(self, index, page):
        self.page = page
        self.excluded = Counter(index.prepared(page).excluded)
        self.notes = Counter()
        self.sections, self.marks = [], []
        self._headings = []     # 今の節までの (深さ, 見出し)
        self._unnamed = 0
        self._files = {}        # 正規化した URL → Image
        self._blocks = {'ul': self._list, 'ol': self._list, 'dl': self._definitions, 'table': self._table,
                        'pre': _code_block, 'figure': self._figure, 'blockquote': self._quote, 'hr': lambda _: ''}
        self._block_tags = [*HEADING_TAGS, *CONTAINER_TAGS, *self._blocks]
        article = copy.copy(index.prepared(page).article)
        self._normalize(article, index)
        self._walk(article)

    def _normalize(self, article, index):
        """リンクと画像を、公開判定の済んだ URL に置き換える。"""
        for anchor in article.select('a[href]'):
            if anchor.decomposed:
                continue
            link = index.link(anchor['href'], self.page)
            if link.kind == 'private':
                if _in_sentence(anchor):
                    anchor.replace_with(PRIVATE_LINK_TEXT)
                else:
                    anchor.decompose()
                self.excluded['private_link'] += 1
            elif link.url:
                anchor['href'] = link.url
            else:
                del anchor['href']
        for img in article.select('img'):
            image = index.image(img.get('src'), self.page)
            img['src'] = image.url if image else ''
            if image:
                self._files[image.url] = image
            if not _alt(img.get('alt') or ''):
                self.notes['image_without_alt'] += 1
        for br in article.select('pre br'):
            br.replace_with('\n')
        for label in article.select(LABELS):
            label.append(' ')

    # ---- 節 ----

    def _section(self):
        if not self.sections:
            self.sections.append(_Section('_lead', None, 0, ()))
        return self.sections[-1]

    def _start(self, heading):
        anchor = heading.get('id') or None
        if anchor is None:
            self._unnamed += 1
            local_id = f'_pos-{self._unnamed}'
        else:
            if re.fullmatch(r'_lead|_pos-\d+', anchor):
                raise ScopeError('見出しの ID が予約した名前と同じ', self.page.page_id)
            if any(section.anchor == anchor for section in self.sections):
                raise ScopeError('見出しの ID が重複している', self.page.page_id)
            local_id = re.sub(r'[%#/~?\s]', lambda m: ''.join(f'%{b:02X}' for b in m[0].encode()), anchor)
        level, title = int(heading.name[1]), _plain(heading)
        # h1 はページの題名なので、下の節の見出しの並びには入れない
        self._headings = [(n, text) for n, text in self._headings if 1 < n < level]
        self._headings.append((level, title))
        self.sections.append(_Section(local_id, anchor, level, tuple(text for _, text in self._headings)))

    # ---- ブロック ----

    def _walk(self, container, out=None):
        """中身を順に Markdown にする。out がなければ、見出しで節を分けて、今の節に足す。"""
        run = []

        def add(text):
            if text:
                (self._section().blocks if out is None else out).append(text)

        def flush():
            add(self._paragraph(run))
            run.clear()

        for node in container.children:
            name = node.name if isinstance(node, Tag) else None
            if name in HEADING_TAGS:
                flush()
                if out is None:
                    self._start(node)
                else:
                    add(_wrap(_escape(_plain(node)), '**', '**'))
            elif name in self._blocks:
                flush()
                add(self._blocks[name](node))
            elif name in CONTAINER_TAGS or (name and name != 'a' and node.find(self._block_tags)):
                flush()
                mark = _mark_of(node) if out is None else None
                if mark:
                    section = self._section()
                    start = len(section.blocks)
                if node.has_attr('data-choice'):
                    add(self._choice(node))
                else:
                    self._walk(node, out)
                if mark and len(section.blocks) > start:
                    self.marks.append(_Mark(*mark, section, start, len(section.blocks)))
            else:
                run.append(node)
        flush()

    def _nested(self, element):
        blocks = []
        self._walk(element, blocks)
        return blocks

    def _choice(self, form):
        legend = form.find('legend')
        question = self._paragraph([legend]) if legend else ''
        options = [text for text in (self._paragraph([label]) for label in form.select('label')) if text]
        if not options:
            self.notes['dynamic_choice'] += 1
        body = '\n'.join(f'- {_indent(text, 2)}' for text in options) or DYNAMIC_CHOICE_TEXT
        return f'{question}\n\n{body}' if question else body

    def _list(self, element):
        start = str(element.get('start', '1'))
        first = int(start) if re.fullmatch(r'[0-9]+', start) else 1
        lines = []
        for number, item in enumerate(element.find_all('li', recursive=False), first):
            text = _join(self._nested(item))
            marker = f'{number}. ' if element.name == 'ol' else '- '
            if text:
                lines.append(marker + _indent(text, len(marker)))
        return '\n'.join(lines)

    def _definitions(self, element):
        lines = []
        for item in element.find_all(['dt', 'dd']):
            text = _join(self._nested(item)) if item.find_parent('dl') is element else ''
            if text:
                lines.append(f'- **{text}**' if item.name == 'dt' else f'  - {_indent(text, 4)}')
        return '\n'.join(lines)

    def _figure(self, element):
        return '\n\n'.join(self._nested(element))

    def _quote(self, element):
        text = '\n\n'.join(self._nested(element))
        return '\n'.join(f'> {line}' if line else '>' for line in text.split('\n')) if text else ''

    def _table(self, element):
        rows = [row for row in element.find_all('tr') if row.find_parent('table') is element]
        cells = [[(cell, _span(cell, 'colspan'), _span(cell, 'rowspan'))
                  for cell in row.find_all(['th', 'td'], recursive=False)] for row in rows]
        head = sum(1 for row in rows if row.find_parent('thead'))
        if not head and cells and all(cell.name == 'th' for cell, _, _ in cells[0]):
            head = 1
        simple = head <= 1 and not any(width > 1 or height > 1 or cell.find(['pre', 'ul', 'ol', 'dl', 'table'])
                                       for row in cells for cell, width, height in row)
        texts = [[(_join(self._nested(cell)), width, height) for cell, width, height in row] for row in cells]
        header, body = _grid(texts[:head]), _grid(texts[head:])
        columns = max(map(len, header + body), default=0)
        if not columns:
            return ''
        names = [' / '.join(dict.fromkeys(row[n] for row in header if n < len(row) and row[n]))
                 for n in range(columns)]
        body = [row + [''] * (columns - len(row)) for row in body]
        if simple:
            text = '\n'.join([self._row(names), self._row(['---'] * columns), *map(self._row, body)])
        else:
            text = '\n'.join(self._expanded(number, names, row) for number, row in enumerate(body, 1))
        caption = element.find('caption', recursive=False)
        title = self._paragraph([caption]) if caption else ''
        return f'{title}\n\n{text}' if title else text

    @staticmethod
    def _row(values):
        cells = (re.sub(r'  \n|\n\n', '<br>', value).replace('\n', ' ').replace('|', '\\|') for value in values)
        return f'| {" | ".join(cells)} |'

    @staticmethod
    def _expanded(number, names, row):
        lines = [f'  - {name or f"列{n}"}: {_indent(value, 4)}'.rstrip()
                 for n, (name, value) in enumerate(zip(names, row), 1)]
        return '\n'.join([f'- 行{number}', *lines])

    # ---- 文の中 ----

    def _paragraph(self, nodes):
        lines = self._inline(nodes).split(BREAK)
        return '  \n'.join(_escape_start(line.strip()) for line in lines).strip()

    def _inline(self, nodes):
        return ''.join(self._tag(node) if isinstance(node, Tag) else _escape(_spaces(node)) for node in nodes)

    def _tag(self, element):
        if element.name == 'br':
            return BREAK
        if element.name == 'code':
            return _code_span(element.get_text())
        if element.name == 'img':
            alt, url = _alt(element.get('alt') or ''), element['src']
            if not url:
                return _escape(alt)
            self._section().images.append(self._files[url])
            return f'![{alt}]({url})'
        text = self._inline(element.children)
        if element.name == 'a' and element.get('href'):
            return _wrap(text, '[', f']({element["href"]})')
        if element.name in ('strong', 'b'):
            return _wrap(text, '**', '**')
        if element.name in ('em', 'i'):
            return _wrap(text, '*', '*')
        return text

    # ---- 学習目標・演習・完了チェック ----

    def section_id(self, section):
        return f'{self.page.page_id}#{section.local_id}'

    def items(self, kind):
        found = []
        used = []       # 上の見出しの候補が、本文として指した節
        for number, section in enumerate(self.sections):
            if any(section is other for other in used):
                continue
            marks = [mark for mark in self.marks if mark.section is section and mark.kind == kind]
            questions = self._questions(kind, section)
            if questions:
                marks = questions
            elif self._heading_matches(kind, number):
                body = section if section.blocks else self._body_below(kind, number)
                if body is None:
                    self.notes[f'{kind}_without_body'] += 1
                    continue
                if body is not section:
                    used.append(body)
                marks = [_Mark(kind, 'heading', None, body, 0, len(body.blocks))]
            for order, mark in enumerate(marks, 1):
                name = re.sub(r'[%#/~?\s]', '_', mark.question_id) if mark.question_id else order
                section_id = self.section_id(mark.section)
                found.append(Item(f'{section_id}/{kind}/{name}', section_id,
                                  mark.source, tuple(range(mark.start, mark.end))))
        if len({item.item_id for item in found}) != len(found):
            raise ScopeError('問いの ID が重複している', self.page.page_id)
        if not found:
            self.notes[f'{kind}_not_found'] += 1
        return tuple(found)

    def _questions(self, kind, section):
        return [mark for mark in self.marks if mark.section is section and mark.kind == kind
                and (mark.question_id or mark.source == 'choice')]

    def _body_below(self, kind, number):
        """見出しの直下に本文がないとき、代わりに指す下の節。「課題」を優先し、なければ最初の節にする。

        別の候補になる節と、解答・ヒントの節は、その下の節も含めて選ばない。
        """
        section = self.sections[number]
        depth = len(section.path) if section.level > 1 else 0   # h1 は、下の節の見出しの並びに入っていない
        first = None
        for child in self.sections[number + 1:]:
            if child.level <= section.level:
                break
            titles = [_title_key(title) for title in child.path[depth:]]
            if (not child.blocks or self._questions(kind, child)
                    or any(_is_item_title(title) or ANSWER_HEADING.search(title) for title in titles)):
                continue
            if any(TASK_HEADING.match(title) for title in titles):
                return child
            first = first or child
        return first

    def _heading_matches(self, kind, number):
        section = self.sections[number]
        title = _heading_key(section)
        if kind == 'exercise' and EXERCISE_HEADING.match(title):
            return True
        if title not in HEADINGS_OF[kind]:
            return False
        if kind != 'exercise':
            return True
        # 小見出しごとの演習や、問いがあるときは、そちらを1件ずつ数える
        for child in self.sections[number + 1:]:
            if child.level <= section.level:
                break
            if EXERCISE_HEADING.match(_heading_key(child)) or any(
                    mark.section is child and mark.kind == kind for mark in self.marks):
                return False
        return True


def _title_key(title):
    title = re.sub(r'^\d+(\.\d+)*\.?\s+', '', title)
    title = re.sub(r'^Day\s*\d+\s*の\s*', '', title)
    return re.sub(r'\s+|★重点$', '', title)


def _heading_key(section):
    return _title_key(section.path[-1]) if section.path else ''


def _is_item_title(title):
    return bool(EXERCISE_HEADING.match(title)) or any(title in titles for titles in HEADINGS_OF.values())


def extract_page(index, page):
    converter = _Converter(index, page)
    sections = tuple(Section(
        section_id=converter.section_id(section),
        anchor=section.anchor,
        level=section.level,
        heading_path=section.path,
        source_url=f'{page.url}#{quote(section.anchor)}' if section.anchor else page.url,
        blocks=tuple(section.blocks),
        images=tuple(section.images),
    ) for section in converter.sections)
    objectives, exercises, checks = (converter.items(kind) for kind in ('objective', 'exercise', 'check'))
    return ExtractedPage(page, sections, objectives, exercises, checks,
                         dict(converter.excluded), dict(converter.notes))
