"""本文の抽出のテスト。

- 小さな仮のページで、除外・変換・出典の規則を確かめる
- 環境変数 AI_CONTENT_SITE に、全教材をビルドした _site を渡すと、公開する全ページでも確かめる

除外するものには「ひみつ」と書いておき、結果のどこにも出ないことを確かめる。
"""
import os
import re
import unittest
from pathlib import Path

from script.ai_content.discover import InputError, ScopeError, _soup, discover_public
from script.ai_content.extract import (DYNAMIC_CHOICE_TEXT, PUBLIC_FILES, SIM_TEXT, SiteIndex, extract_page,
                                       references)
from script.ai_content.tests.test_discover import REPO, SiteCase, write

SECRET = 'ひみつ'
REPOSITORY_URL = 'https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/'


def article(body):
    return f'<main><article id="article">{body}</article></main>'


class ExtractCase(SiteCase):
    def prepare(self, body, **others):
        """alpha/day1 の本文を body にする。others は、ほかのページ → 本文"""
        self.one_course()
        for name, text in {'day1': body, **others}.items():
            write(self.site, f'alpha/{name}.html', article(text))
        courses = self.public()
        page = next(page for page in courses[0].pages if page.page_id == 'alpha/day1')
        return SiteIndex(self.site, courses), page

    def extract(self, body, **others):
        return extract_page(*self.prepare(body, **others))

    def blocks(self, body, **others):
        return [block for section in self.extract(body, **others).sections for block in section.blocks]


class ExcludeTest(ExtractCase):
    def test_hidden_content_never_appears(self):
        cases = {
            'details': f'<details open id="{SECRET}"><summary>{SECRET}</summary><p>{SECRET}</p></details>',
            'conditional': f'<div data-after="{SECRET}">{SECRET}</div><p data-hide-until="q">{SECRET}</p>',
            'hidden': f'<p hidden="until-found">{SECRET}</p><p style="color: red; display : none">{SECRET}</p>',
            'css_hidden': f'<div class="trace-current">{SECRET}</div>',
            'not_text': f'<script>{SECRET}</script><template><p>{SECRET}</p></template><svg><text>{SECRET}</text></svg>',
            'sim': f'<div class="sim" data-sim="{SECRET}"><p>{SECRET}</p><button data-after="x">{SECRET}</button></div>',
            'private_link': f'<p><a href="answers/day1#{SECRET}" title="{SECRET}">{SECRET}</a></p>',
        }
        for rule, html in cases.items():
            with self.subTest(rule):
                index, page = self.prepare(f'<p>前</p>{html}<!-- {SECRET} --><p title="{SECRET}">後</p>')
                result = extract_page(index, page)
                self.assertNotIn(SECRET, repr(result) + repr(references(index, page)))
                self.assertGreaterEqual(result.excluded[rule], 1)
                expected = ['前', SIM_TEXT, '後'] if rule == 'sim' else ['前', '後']
                self.assertEqual(expected, list(result.sections[0].blocks))

    def test_prepared_html_has_no_excluded_content(self):
        index, page = self.prepare(f'<p>前</p><details>{SECRET}</details><!-- {SECRET} -->')
        self.assertNotIn(SECRET, index.prepared(page).article_html)

    def test_outside_of_article_is_ignored(self):
        index, page = self.prepare('<p>本文</p>')
        write(self.site, 'alpha/day1.html', f'<nav>{SECRET}</nav>{article("<p>本文</p>")}<footer>{SECRET}</footer>')
        self.assertNotIn(SECRET, repr(extract_page(index, page)))

    def test_article_must_be_single(self):
        for html in ('<p>本文</p>', article('') * 2):
            with self.subTest(html):
                index, page = self.prepare('')
                write(self.site, 'alpha/day1.html', html)
                self.assert_rule('1つでない', call=lambda: extract_page(index, page))


class LinkTest(ExtractCase):
    def link(self, href, **others):
        block, = self.blocks(f'<p>x<a href="{href}">先</a></p>', **others)
        return block[1:]

    def test_public_links(self):
        guide = '<h2 id="見出し">a</h2><details><p id="kakushi">b</p></details>'
        cases = {
            'guide': '[先](/alpha/guide)',
            './guide.html?x=1#見出し': '[先](/alpha/guide#%E8%A6%8B%E5%87%BA%E3%81%97)',
            'guide#kakushi': '[先](/alpha/guide)',
            'https://kj-saito-com.github.io/alpha/': '[先](/alpha/)',
            'https://example.com/a(b)': '[先](https://example.com/a%28b%29)',
            '/alpha/memo': '先',
            '/beta/': '先',
            'mailto:someone': '先',
        }
        for href, expected in cases.items():
            with self.subTest(href):
                self.assertEqual(expected, self.link(href, guide=guide))

    def test_link_in_same_page(self):
        self.assertEqual(['[下へ](/alpha/day1#s)', '本文'], self.blocks('<p><a href="#s">下へ</a></p><h2 id="s">s</h2><p>本文</p>'))

    def test_sql_file(self):
        """リンクを残すのは、決めた2つのファイルだけ"""
        folder = 'java_sql_spring_curriculum/phase2'
        self.assertEqual({f'{folder}/books-sample.sql', f'{folder}/books-bulk.sql'}, PUBLIC_FILES)
        self.assertEqual('先', self.link(f'/{folder}/books-sample.sql'))    # ファイルがない
        for file in (*PUBLIC_FILES, f'{folder}/other.sql', 'alpha/books-sample.sql'):
            write(self.site, file, 'select 1;')
        for file in PUBLIC_FILES:
            self.assertEqual(f'[先](/{file})', self.link(f'/{file}'))
        self.assertEqual('先', self.link(f'/{folder}/other.sql'))
        self.assertEqual('先', self.link('books-sample.sql'))

    def test_private_links(self):
        for href in ('answers/day1', '/alpha/%61nswers/day1.html?a=1#b', 'part/../teacher/day2', 'Answers/none',
                     'https://kj-saito-com.github.io/alpha/answers/day1',
                     REPOSITORY_URL + 'alpha/solutions/src', REPOSITORY_URL + 'alpha/%72eference-app/final'):
            with self.subTest(href):
                self.assertEqual('', self.link(href))

    def test_private_link_in_sentence(self):
        """文の途中では「該当資料」に置き換え、単独のリンクは除く。"""
        link = f'<a href="answers/day1#{SECRET}" title="{SECRET}"><code>{SECRET}</code></a>'
        cases = {
            f'<p>書けたら、{link}で確かめます。</p>': ['書けたら、該当資料で確かめます。'],
            f'<p>{link}を見ます。</p>': ['該当資料を見ます。'],
            f'<p>詳しくは <strong>{link}</strong></p>': ['詳しくは **該当資料**'],
            f'<p>{link}と{link}を比べます。</p>': ['該当資料と該当資料を比べます。'],
            f'<ul><li>書けたら{link}へ</li><li>{link}</li></ul>': ['- 書けたら該当資料へ'],
            f'<p>前の段落は</p><p>{link}</p><p>次の段落</p>': ['前の段落は', '次の段落'],
            f'<nav><p>答えは{link}です</p></nav>': ['答えはです'],
            f'<ol><li><a href="guide">Day 1</a> <a class="sidebar-answer" href="answers/day1">{SECRET}</a></li></ol>':
                ['1. [Day 1](/alpha/guide)'],
            f'<p><a href="guide">前へ</a> | {link} | <a href="guide">次へ</a></p>':
                ['[前へ](/alpha/guide) | | [次へ](/alpha/guide)'],
        }
        for html, expected in cases.items():
            with self.subTest(html):
                result = self.extract(html)
                blocks = [re.sub(' +', ' ', block) for section in result.sections for block in section.blocks]
                self.assertEqual(expected, blocks)
                self.assertNotIn(SECRET, repr(result))
                self.assertGreaterEqual(result.excluded['private_link'], 1)

    def test_public_repository_link_is_kept(self):
        self.assertIn('/alpha/exercises', self.link(REPOSITORY_URL + 'alpha/exercises'))

    def test_references(self):
        write(self.site, 'alpha/a.svg', '<svg/>')
        index, page = self.prepare('<p><a href="guide">a</a><a href="answers/day1">b</a><img src="a.svg" alt="c"></p>')
        found = references(index, page)
        self.assertEqual([('page', '/alpha/guide'), ('private', None)], [(link.kind, link.url) for link in found.links])
        self.assertEqual([('/alpha/a.svg', 'alpha/a.svg')], [(image.url, image.file) for image in found.images])


class ImageTest(ExtractCase):
    def test_figure(self):
        write(self.site, 'alpha/assets/a.svg', '<svg/>')
        result = self.extract('<figure class="fig"><div class="fig-scroll" aria-label="操作の説明">'
                              '<img src="/alpha/assets/a.svg" alt="配列 [3] の図"></div><figcaption>図1</figcaption></figure>')
        section, = result.sections
        self.assertEqual(('![配列 \\[3\\] の図](/alpha/assets/a.svg)\n\n図1',), section.blocks)
        self.assertEqual(['alpha/assets/a.svg'], [image.file for image in section.images])

    def test_missing_alt_is_counted(self):
        self.assertEqual(1, self.extract('<img src="https://example.com/a.png">').notes['image_without_alt'])

    def test_invalid_images(self):
        cases = {f'{SECRET}.svg': ('画像がない', InputError), '/beta/a.svg': ('公開範囲の外', ScopeError),
                 'answers/a.svg': ('公開範囲の外', ScopeError)}
        for src, (rule, error) in cases.items():
            with self.subTest(src):
                index, page = self.prepare(f'<img src="{src}" alt="a">')
                with self.assertRaises(error) as caught:
                    extract_page(index, page)
                self.assertIn(rule, caught.exception.rule)
                self.assertNotIn(SECRET, str(caught.exception))


class MarkdownTest(ExtractCase):
    def test_code_keeps_spaces_and_symbols(self):
        code = 'if (a) {\n    x = "```";  \n\n\t// <details>\n}'
        html = code.replace('<', '&lt;').replace('>', '&gt;').replace('if', '<span class="k">if</span>')
        self.assertEqual([f'````java\n{code}\n````'], self.blocks(
            '<div class="language-java highlighter-rouge"><div class="highlight">'
            f'<pre class="highlight"><code>{html}\n</code></pre></div></div>'))

    def test_inline_code(self):
        self.assertEqual(['型は `List<T>` と ``a`b``'],
                         self.blocks('<p>型は <code>List&lt;T&gt;</code> と <code>a`b</code></p>'))

    def test_text_is_not_read_as_markup(self):
        self.assertEqual(['\\# 1 \\* 2 \\<b>', '1\\. 注意'], self.blocks('<p># 1 * 2 &lt;b&gt;</p><p>1. 注意</p>'))

    def test_table(self):
        self.assertEqual(['| 名前 | 型 |\n| --- | --- |\n| a\\|b | `int`<br>整数 |\n|  | x |'], self.blocks(
            '<table><thead><tr><th>名前</th><th>型</th></tr></thead><tbody>'
            '<tr><td>a|b</td><td><code>int</code><br />整数</td></tr>'
            '<tr><td><a href="answers/day1">解答</a></td><td>x</td></tr></tbody></table>'))

    def test_table_with_merged_cells(self):
        self.assertEqual(['- 行1\n  - 区分: A\n  - 値: 1\n- 行2\n  - 区分: A\n  - 値: 2'], self.blocks(
            '<table><tr><th>区分</th><th>値</th></tr>'
            '<tr><td rowspan="2">A</td><td>1</td></tr><tr><td>2</td></tr></table>'))

    def test_lists(self):
        self.assertEqual(['3. 手順\n   - 中\n4. **次**'], self.blocks(
            '<ol start="3"><li>手順<ul><li>中</li></ul></li><li><strong>次</strong></li></ol>'))

    def test_talk(self):
        self.assertEqual(['- **先輩**\n  - どう？'],
                         self.blocks('<div class="talk"><dl><dt>先輩</dt><dd>どう？</dd></dl></div>'))


class SectionTest(ExtractCase):
    def test_sections(self):
        result = self.extract(f'<p>前書き</p><h1><span>Web</span><span>アプリ</span></h1><p>a</p><h2 id="一">1. 一</h2>'
                              f'<details><h3>{SECRET}</h3></details><h3>無名</h3><p>b</p><h2 id="a/b">二</h2>')
        self.assertEqual([
            ('alpha/day1#_lead', None, (), '/alpha/day1', ('前書き',)),
            ('alpha/day1#_pos-1', None, ('Webアプリ',), '/alpha/day1', ('a',)),
            ('alpha/day1#一', '一', ('1. 一',), '/alpha/day1#%E4%B8%80', ()),
            ('alpha/day1#_pos-2', None, ('1. 一', '無名'), '/alpha/day1', ('b',)),
            ('alpha/day1#a%2Fb', 'a/b', ('二',), '/alpha/day1#a/b', ()),
        ], [(s.section_id, s.anchor, s.heading_path, s.source_url, s.blocks) for s in result.sections])

    def test_invalid_heading_ids(self):
        for rule, html in {'重複': '<h2 id="a">1</h2><h2 id="a">2</h2>', '予約': '<h2 id="_pos-1">1</h2>'}.items():
            with self.subTest(rule):
                index, page = self.prepare(html)
                self.assert_rule(rule, call=lambda: extract_page(index, page))


class ItemTest(ExtractCase):
    @staticmethod
    def found(items):
        return [(item.item_id.partition('#')[2], item.source_kind, item.block_indexes) for item in items]

    def test_exercises_by_small_headings(self):
        result = self.extract(
            '<h2 id="ex">8. 演習</h2><p>説明</p><h3 id="ready">演習の準備</h3><p>a</p>'
            '<h3 id="e1">演習1：並べる <span class="sec-core">★重点</span></h3><p>b</p><p>c</p>'
            '<h3 id="e2">発展課題2: 探す</h3><p>d</p>')
        self.assertEqual([('e1/exercise/1', 'heading', (0, 1)), ('e2/exercise/1', 'heading', (0,))],
                         self.found(result.exercises))

    def test_exercise_section_without_small_headings(self):
        result = self.extract('<h2 id="ex">実践課題（演習）</h2><p>a</p><h3 id="hint">手がかり</h3><p>b</p>')
        self.assertEqual([('ex/exercise/1', 'heading', (0,))], self.found(result.exercises))

    def test_exercise_body_in_small_heading(self):
        """見出しの直下に本文がなければ、同じ演習の小見出しの節を指す。"""
        cases = {
            '課題を優先': ('<h4 id="a">概要</h4><p>a</p><h4 id="b">課題</h4><p>b</p><p>c</p>', [('b/exercise/1', 'heading', (0, 1))]),
            '課題の下の節': ('<h4 id="a">概要</h4><p>a</p><h4 id="b">課題</h4><h5 id="c">手順</h5><p>c</p>',
                       [('c/exercise/1', 'heading', (0,))]),
            '課題がない': ('<h4 id="a">空</h4><h4 id="b">手順</h4><p>b</p><h4 id="c">確認</h4><p>c</p>',
                      [('b/exercise/1', 'heading', (0,))]),
            '解答とヒントは避ける': ('<h4 id="a">実装ヒント</h4><p>a</p><h5 id="b">補足</h5><p>b</p>'
                           '<h4 id="c">解答例</h4><p>c</p><h4 id="d">手順</h4><p>d</p>', [('d/exercise/1', 'heading', (0,))]),
            '囲みと重ねない': ('<h4 id="a">課題</h4><p>a</p><div class="write-first"><p>b</p></div>',
                        [('a/exercise/1', 'heading', (0, 1))]),
        }
        for name, (html, expected) in cases.items():
            with self.subTest(name):
                result = self.extract(f'<h3 id="e1">演習1：並べる</h3>{html}')
                self.assertEqual(expected, self.found(result.exercises))
                self.assertNotIn('exercise_without_body', result.notes)

    def test_exercise_without_body_is_counted(self):
        """ほかの演習・ヒント・問いの節は代わりにせず、候補に含めないで件数を残す。"""
        result = self.extract(
            '<h3 id="e1">演習1</h3><h4 id="hint">ヒント</h4><p>a</p>'
            '<h3 id="e2">演習2</h3><h4 id="e3">演習3</h4><h5 id="task">課題</h5><p>b</p>'
            '<h3 id="e4">演習4</h3><h4 id="q">考える</h4><form data-choice="q1"><legend>c</legend></form>'
            '<h3 id="e5">演習5</h3><h3 id="next">課題</h3><p>d</p>')
        self.assertEqual([('task/exercise/1', 'heading', (0,)), ('q/exercise/q1', 'choice', (0,))],
                         self.found(result.exercises))
        self.assertEqual(4, result.notes['exercise_without_body'])

    def test_questions(self):
        result = self.extract(
            '<h2 id="q">考える</h2><p>場面</p>'
            '<form class="choice" data-choice="q1"><fieldset><legend>どれですか</legend>'
            f'<label class="choice-option"><input type="radio" value="{SECRET}" checked /> <span>A</span></label>'
            '<label class="choice-option"><input type="radio" value="2" /> <span>B</span></label></fieldset>'
            f'<p class="choice-actions"><button>{SECRET}</button></p></form>'
            f'<div class="memo" data-memo="q2"><label>理由を書く</label><textarea>{SECRET}</textarea>'
            f'<p class="memo-note">{SECRET}</p></div>'
            '<form data-choice="q3"><fieldset><legend>次は</legend></fieldset></form>')
        self.assertEqual(('場面', 'どれですか\n\n- A\n- B', '理由を書く', f'次は\n\n{DYNAMIC_CHOICE_TEXT}'),
                         result.sections[0].blocks)
        self.assertEqual([('q/exercise/q1', 'choice', (1,)), ('q/exercise/q2', 'markup', (2,)),
                          ('q/exercise/q3', 'choice', (3,))], self.found(result.exercises))
        self.assertNotIn(SECRET, repr(result))

    def test_objectives_and_checks(self):
        points = '<div class="key-points"><p><span class="box-title">この日の要点</span></p><ol><li>a</li></ol></div>'
        done = '<div class="done-check"><p><span class="box-title">完了チェック</span></p><ul><li>b</li></ul></div>'
        result = self.extract(f'{points}<h2 id="goal">この日のゴール</h2><p>c</p>'
                              f'<h2 id="done">9. Day 1 の完了チェック</h2>{done}<h2 id="other">相関チェック</h2>{done}')
        self.assertEqual([('_lead/objective/1', 'markup', (0, 1)), ('goal/objective/1', 'heading', (0,))],
                         self.found(result.objectives))
        self.assertEqual([('done/check/1', 'heading', (0, 1)), ('other/check/1', 'markup', (0, 1))],
                         self.found(result.checks))

    def test_similar_headings_are_not_items(self):
        result = self.extract(''.join(f'<h2>{text}</h2><p>a</p>' for text in (
            '2. 相関チェック', 'チェック例外', '確認チェックリスト', '課題の舞台', '演習のファイルを手に入れる')))
        self.assertEqual(((), (), ()), (result.objectives, result.exercises, result.checks))
        self.assertEqual({'objective_not_found': 1, 'exercise_not_found': 1, 'check_not_found': 1}, result.notes)

    def test_duplicate_question(self):
        form = '<form data-choice="q"><legend>a</legend></form>'
        index, page = self.prepare(form * 2)
        self.assert_rule('問いの ID が重複', call=lambda: extract_page(index, page))


@unittest.skipUnless(os.environ.get('AI_CONTENT_SITE'), 'AI_CONTENT_SITE に、ビルドした _site を指定したときだけ確かめる')
class BuiltSiteTest(unittest.TestCase):
    """失敗したときも、除外した内容は表示せず、ページの ID だけを出す。"""

    @classmethod
    def setUpClass(cls):
        cls.site = Path(os.environ['AI_CONTENT_SITE'])
        cls.courses = discover_public(REPO, cls.site)
        cls.index = SiteIndex(cls.site, cls.courses)
        cls.pages = {page.page_id: extract_page(cls.index, page) for course in cls.courses for page in course.pages}

    @staticmethod
    def text(result):
        return '\n\n'.join(block for section in result.sections for block in section.blocks)

    def test_every_page(self):
        self.assertEqual(77, len(self.pages))
        ids = []
        for page_id, result in self.pages.items():
            with self.subTest(page_id):
                self.assertTrue(self.text(result).strip())
                sections = {section.section_id: section for section in result.sections}
                self.assertEqual(len(result.sections), len(sections))
                for item in result.objectives + result.exercises + result.checks:
                    ids.append(item.item_id)
                    self.assertTrue(item.item_id.startswith(f'{item.section_id}/'), item.item_id)
                    self.assertTrue(item.block_indexes, item.item_id)
                    self.assertTrue(set(item.block_indexes) <= set(range(len(sections[item.section_id].blocks))))
        self.assertEqual(len(ids), len(set(ids)))

    def test_exercises_point_to_task(self):
        """Java Day1 の演習は、見出しの直下に本文がなく、小見出し「課題」にある。"""
        result = self.pages['java_sql_spring_curriculum/phase1/day1']
        sections = {section.section_id: section for section in result.sections}
        paths = [sections[item.section_id].heading_path for item in result.exercises]
        self.assertEqual(['演習1', '演習2', '演習3', '発展演習1', '発展演習2'], [path[-2].split(':')[0] for path in paths])
        self.assertEqual({'課題'}, {path[-1] for path in paths})

    def test_private_links_in_sentences(self):
        self.assertIn('書けたら、該当資料で、', self.text(self.pages['app_runtime/day5']))
        self.assertIn('完成版のコードは、該当資料（', self.text(self.pages['java_sql_spring_curriculum/phase3/day17']))

    def test_public_files(self):
        files = {link.url for result in self.pages.values() for link in references(self.index, result.page).links
                 if link.kind == 'file'}
        self.assertEqual({f'/{file}' for file in PUBLIC_FILES}, files)

    def test_folded_text_does_not_leak(self):
        for page_id, result in self.pages.items():
            soup = _soup(self.site, result.page.file)
            body = soup.select_one('article#article')
            folded = {text.strip() for element in body.select('details, [data-after], [hidden]')
                      for text in element.find_all(string=True) if len(text.strip()) >= 15}
            for element in body.select('details, [data-after], [hidden]'):
                element.extract()
            # 折りたたみの外にも同じ文があるもの（図の代替文・ページの題名も含む）は、漏れたことにしない
            shown = '\n'.join([body.get_text(), result.page.title, *(img.get('alt') or '' for img in body.select('img'))])
            output = repr(result) + self.text(result)
            leaked = sum(1 for text in folded if text not in shown and text in output)
            self.assertEqual(0, leaked, page_id)

    def test_private_urls_do_not_leak(self):
        private = re.compile(r'\]\([^)\s]*/(answers|teacher|solutions|reference-app)(/|\))')
        leaked = [page_id for page_id, result in self.pages.items() if private.search(self.text(result))]
        self.assertEqual([], leaked)

    def test_features_of_each_course(self):
        for course in self.courses:
            with self.subTest(course.course_id):
                results = [self.pages[page.page_id] for page in course.pages]
                # AI秘書の教材には、図がない
                self.assertEqual(course.course_id != 'ai_secretary',
                                 any(section.images for result in results for section in result.sections))
                self.assertTrue(any(re.search(r'^\| ---', self.text(result), re.M) for result in results))
                self.assertTrue(any(result.objectives for result in results))
                # Java・SQL・Spring の教材には、完了チェックの節がない
                self.assertEqual(course.course_id != 'java_sql_spring_curriculum',
                                 any(result.checks for result in results))
        for course_id in ('java_sql_spring_curriculum', 'algorithms_data_structures', 'object_memory', 'app_runtime'):
            with self.subTest(course_id):
                self.assertTrue(any('```' in self.text(result) for page_id, result in self.pages.items()
                                    if page_id.startswith(f'{course_id}/')))
        self.assertGreaterEqual(self.pages['app_runtime/day5'].excluded.get('private_link', 0), 1)
        self.assertGreaterEqual(self.pages['java_sql_spring_curriculum/phase3/account'].excluded.get('private_link', 0), 1)
        for day in ('day2', 'day3', 'day4'):
            self.assertIn(SIM_TEXT, self.text(self.pages[f'ai_secretary/{day}']))
        questions = [item.item_id.rpartition('/')[2] for item in self.pages['ai_secretary/day1'].exercises]
        self.assertEqual({'day1-sent', 'day1-next-a', 'day1-next-b', 'day1-why', 'day1-place', 'day1-place-why'},
                         {name for name in questions if name.startswith('day1-')})
        self.assertIn('- 記録A だけ、渡っていた', self.text(self.pages['ai_secretary/day1']))


if __name__ == '__main__':
    unittest.main()
