"""公開対象の検出のテスト。

- 小さな仮のサイトで、公開・除外・エラーの規則を確かめる
- リポジトリの教材の一覧から仮の HTML を作り、件数が BASELINE と同じことを確かめる
- 環境変数 AI_CONTENT_SITE に、全教材をビルドした _site を渡すと、本物の HTML でも確かめる
"""
import contextlib
import copy
import io
import os
import re
import tempfile
import unittest
from html import escape
from pathlib import Path

import yaml

from script.ai_content import discover
from script.ai_content.discover import InputError, ScopeError, check_preview, discover_public, link_path

REPO = Path(__file__).resolve().parents[3]

# 教材 → 学習用・解答・講師用のページ数（公開する順）。教材を足したり減らしたりしたら、理由を確かめて直す
BASELINE = {
    'java_sql_spring_curriculum': (26, 22, 0),
    'algorithms_data_structures': (14, 10, 0),
    'object_memory': (11, 8, 0),
    'engineering_work_basics': (10, 0, 9),
    'app_runtime': (8, 5, 0),
    'ai_secretary': (8, 5, 0),
}
STOPPED_BASELINE = {'code_design': (5, 0, 0)}

CURRICULUM = {
    'pages': [{'url': '/setup', 'title': '準備'}],
    'phases': [
        {'id': 'p1', 'title': '前半', 'items': [
            {'day': 1, 'url': '/day1', 'answer': '/answers/day1', 'title': '1日目', 'core': True},
            {'day': 2, 'url': '/part/day2', 'teacher': '/teacher/day2', 'title': '2日目'},
        ]},
        {'id': 'p2', 'title': '発展', 'optional': True, 'items': [{'url': '/extra', 'title': '発展課題', 'uses': '1日目'}]},
    ],
}
SIDEBAR = [('/', '概要'), ('/guide', '進め方'), ('/setup', '準備')]
FILES = ['index', 'guide', 'setup', 'day1', 'part/day2', 'extra', 'answers/day1', 'teacher/day2']
PAGE = '<main><article class="markdown-body" id="article"><p>本文</p></article></main>'


def write(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def workflow(courses, job_condition=None):
    """courses は、教材 → if の値（None なら if を書かない）"""
    steps = [{'uses': 'actions/checkout@v4'},
             {'uses': 'actions/jekyll-build-pages@v1', 'with': {'source': './', 'destination': './_site'}}]
    for name, condition in courses.items():
        step = {'uses': 'actions/jekyll-build-pages@v1',
                'with': {'source': f'./{name}', 'destination': f'./_site/{name}'}}
        if condition is not None:
            step['if'] = condition
        steps.append(step)
    job = {'steps': steps}
    if job_condition is not None:
        job['if'] = job_condition
    return yaml.safe_dump({'jobs': {'build': job, 'deploy': {'steps': [{'uses': 'actions/deploy-pages@v4'}]}}})


def top_html(course, curriculum, sidebar, header=(), nav_extra=''):
    """レイアウト（_layouts/default.html）が TOP に出すリンク。nav_extra はサイドバーの中に足す"""
    def link(name, url, text=''):
        return f'<a class="{name}" href="/{course}{url}">{escape(text)}</a>'

    links = [link('sidebar-top is-current', url, text) for url, text in sidebar]
    for phase in curriculum['phases']:
        for item in phase['items']:
            if phase.get('ready') is False or item.get('ready') is False:
                links.append('<span class="sidebar-link">準備中</span>')
                continue
            links.append(link('sidebar-link', item['url'], item['title']))
            links += [link(f'sidebar-{kind}', item[kind]) for kind in ('answer', 'teacher') if kind in item]
    nav = ''.join(f'<a href="{href}">{escape(text)}</a>' for href, text in header)
    return f'<nav class="header-nav">{nav}</nav><nav class="sidebar">{"".join(links)}{nav_extra}</nav>{PAGE}'


class SiteCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name) / 'repo'
        self.site = Path(folder.name) / 'site'

    def course(self, name, curriculum=CURRICULUM, sidebar=SIDEBAR, files=FILES, header=(), nav_extra='', body_extra=''):
        write(self.repo, f'{name}/_config.yml',
              yaml.safe_dump({'title': name, 'description': '説明', 'baseurl': f'/{name}'}))
        write(self.repo, f'{name}/_data/curriculum.yml', yaml.safe_dump(curriculum, sort_keys=False))
        for file in files:
            write(self.site, f'{name}/{file}.html', PAGE)
        top = top_html(name, curriculum, sidebar, header, nav_extra)
        write(self.site, f'{name}/index.html', top.replace('</article>', f'{body_extra}</article>'))

    def workflows(self, production, preview=None):
        write(self.repo, discover.PRODUCTION_WORKFLOW, workflow(production))
        write(self.repo, discover.PREVIEW_WORKFLOW,
              workflow(preview or dict.fromkeys(production), '${{ !github.event.pull_request.draft }}'))

    def home(self, *hrefs):
        write(self.site, 'index.html', ''.join(f'<a href="{href}">教材</a>' for href in hrefs))

    def one_course(self, **options):
        self.course('alpha', **options)
        self.workflows({'alpha': None})
        self.home('https://kj-saito-com.github.io/alpha/')

    def public(self):
        return discover_public(self.repo, self.site)

    def assert_rule(self, rule, error=ScopeError, call=None):
        with self.assertRaises(error) as caught:
            (call or self.public)()
        self.assertIn(rule, caught.exception.rule)


class PublicPagesTest(SiteCase):
    def test_order_and_metadata(self):
        self.one_course()
        course, = self.public()
        self.assertEqual(['alpha/index', 'alpha/guide', 'alpha/setup', 'alpha/day1', 'alpha/part/day2', 'alpha/extra'],
                         [p.page_id for p in course.pages])
        self.assertEqual(['/alpha/', '/alpha/guide', '/alpha/setup', '/alpha/day1', '/alpha/part/day2', '/alpha/extra'],
                         [p.url for p in course.pages])
        self.assertEqual([('p1', ('alpha/day1', 'alpha/part/day2')), ('p2', ('alpha/extra',))],
                         [(p.phase_id, p.page_ids) for p in course.phases])
        pages = {p.page_id: p for p in course.pages}
        self.assertEqual({'day': 1, 'core': True}, pages['alpha/day1'].metadata)
        self.assertEqual({'optional': True, 'uses': '1日目'}, pages['alpha/extra'].metadata)
        self.assertEqual('進め方', pages['alpha/guide'].title)
        self.assertEqual((True, False), (pages['alpha/day1'].has_answer, pages['alpha/day1'].has_teacher_guide))
        self.assertEqual((False, True), (pages['alpha/part/day2'].has_answer, pages['alpha/part/day2'].has_teacher_guide))
        self.assertEqual((6, 1, 1), (course.counts.learning, course.counts.answers, course.counts.teachers))

    def test_url_forms_resolve_to_real_files(self):
        sidebar = [('/index.html', '概要'), ('/guide.html', '進め方'), ('/setup/', '準備')]
        files = ['setup/index' if f == 'setup' else f for f in FILES]
        self.one_course(sidebar=sidebar, files=files)
        pages = self.public()[0].pages
        self.assertEqual(['alpha/index', 'alpha/guide', 'alpha/setup/index'], [p.page_id for p in pages[:3]])
        self.assertEqual('/alpha/setup/', pages[2].url)

    def test_header_supplements_missing_page(self):
        header = [('/alpha/', 'TOP'), ('/alpha/logs', '記録'), ('https://github.com/example', 'GitHub')]
        self.one_course(files=FILES + ['logs'], header=header)
        self.assertEqual('alpha/logs', self.public()[0].pages[-1].page_id)

    def test_not_ready_is_excluded_even_if_linked(self):
        data = copy.deepcopy(CURRICULUM)
        data['phases'][0]['items'][1]['ready'] = False
        data['phases'][1]['ready'] = False
        self.one_course(curriculum=data, sidebar=SIDEBAR + [('/extra', '発展'), ('/answers/day1', '解答')],
                        nav_extra='<a class="sidebar-link" href="/alpha/part/day2">2日目</a>')
        course, = self.public()
        self.assertEqual(['alpha/index', 'alpha/guide', 'alpha/setup', 'alpha/day1'], [p.page_id for p in course.pages])
        self.assertEqual(['p1'], [p.phase_id for p in course.phases])
        self.assertEqual((4, 1, 0), (course.counts.learning, course.counts.answers, course.counts.teachers))

    def test_body_links_with_sidebar_classes_are_ignored(self):
        """本文の一覧（phase-cards）は、サイドバーと同じ class のリンクを重ねて出す。"""
        links = {'sidebar-top': '/guide', 'sidebar-link': '/day1',
                 'sidebar-answer': '/answers/day1', 'sidebar-teacher': '/teacher/day2'}
        self.one_course()
        expected = self.public()
        for name, url in links.items():
            with self.subTest(name):
                self.one_course(body_extra=f'<div class="phase-cards"><a class="{name}" href="/alpha{url}">x</a></div>')
                self.assertEqual(expected, self.public())

    def test_not_ready_page_may_not_exist(self):
        data = copy.deepcopy(CURRICULUM)
        data['phases'][1]['items'][0]['ready'] = False
        self.one_course(curriculum=data, files=[f for f in FILES if f != 'extra'])
        self.assertEqual(5, len(self.public()[0].pages))


class InvalidPagesTest(SiteCase):
    def test_missing_page(self):
        for missing in ('day1', 'guide', 'answers/day1', 'teacher/day2'):
            with self.subTest(missing), tempfile.TemporaryDirectory() as folder:
                self.repo, self.site = Path(folder) / 'repo', Path(folder) / 'site'
                self.one_course(files=[f for f in FILES if f != missing])
                self.assert_rule('ページがない')

    def test_unknown_page(self):
        self.one_course(files=FILES + ['memo'])
        self.assert_rule('目次にないページがある')

    def test_curriculum_errors(self):
        def change(**values):
            data = copy.deepcopy(CURRICULUM)
            data['phases'][1]['items'][0].update(values)
            return data

        cases = {
            '目次でページが重複': (change(url='/day1.html'), ScopeError),
            '除外するページが学習用にも登録': (change(url='/answers/day1.html'), ScopeError),
            '除外するページが重複': (change(answer='/answers/day1'), ScopeError),
            '教材の範囲外': (change(url='/../beta/day1'), ScopeError),
            '範囲外のパス': (change(url='/%2e%2e/../day1'), ScopeError),
            '使えない文字': (change(url='/%252e%252e/day1'), ScopeError),
            'url の書き方': (change(url='https://example.com/day1'), InputError),
            'ready が true / false でない': (change(ready='false'), InputError),
            'title が文字列でない': (change(title=''), InputError),
        }
        for rule, (data, error) in cases.items():
            with self.subTest(rule):
                self.one_course()
                write(self.repo, 'alpha/_data/curriculum.yml', yaml.safe_dump(data))
                self.assert_rule(rule, error)

    def test_undeclared_answer_is_not_learning(self):
        self.one_course(files=FILES + ['answers/day9'], sidebar=SIDEBAR + [('/answers/day9', '解答')])
        self.assert_rule('解答・講師用のページが学習用に登録')

    def test_sidebar_errors(self):
        cases = {
            'サイドバーと curriculum.yml が一致しない': {'nav_extra': '<a class="sidebar-link" href="/alpha/guide">x</a>'},
            'サイドバーでページが重複': {'sidebar': SIDEBAR + [('/guide.html', '進め方')]},
            '教材の範囲外': {'nav_extra': '<a class="sidebar-top" href="/beta/">x</a>'},
        }
        for rule, options in cases.items():
            with self.subTest(rule):
                self.one_course(**options)
                self.assert_rule(rule)

    def test_two_files_for_one_url(self):
        self.one_course(files=FILES + ['guide/index'])
        self.assert_rule('URL に対応するページが複数ある')

    def test_article_must_be_single(self):
        self.one_course()
        write(self.site, 'alpha/day1.html', PAGE + PAGE)
        self.assert_rule('本文（article#article）が1つでない')

    def test_baseurl(self):
        self.one_course()
        write(self.repo, 'alpha/_config.yml', yaml.safe_dump({'title': 'a', 'description': 'b', 'baseurl': '/beta'}))
        self.assert_rule('baseurl')

    def test_duplicate_yaml_key(self):
        self.one_course()
        write(self.repo, 'alpha/_config.yml', 'title: a\ntitle: b\ndescription: c\nbaseurl: /alpha\n')
        self.assert_rule('YAML を読み取れない', InputError)

    def test_symlink(self):
        self.one_course()
        outside = self.repo / 'outside.html'
        write(self.repo, 'outside.html', PAGE)
        try:
            (self.site / 'alpha/linked.html').symlink_to(outside)
        except OSError:
            self.skipTest('シンボリックリンクを作れない環境')
        self.assert_rule('シンボリックリンク')


class ScopeTest(SiteCase):
    def two_courses(self, condition='${{ false }}'):
        self.course('alpha')
        self.course('beta')
        self.workflows({'alpha': None, 'beta': condition}, {'alpha': None, 'beta': None})
        self.home('/alpha/')

    def test_preview_does_not_change_public(self):
        self.two_courses()
        self.assertEqual(['alpha'], [c.course_id for c in self.public()])
        preview = check_preview(self.repo, self.site)
        self.assertEqual(['alpha', 'beta'], [c.course_id for c in preview])
        self.assertFalse(hasattr(preview[1], 'pages'))

    def test_order_follows_home(self):
        self.two_courses(condition=None)
        self.home('/', '/beta/', '/progress/', '/alpha/day1', '/alpha', 'https://example.com/gamma/', '#top')
        self.assertEqual(['beta', 'alpha'], [c.course_id for c in self.public()])

    def test_home_and_build_must_match(self):
        self.two_courses(condition=None)
        self.assert_rule('トップページのリンクが一致しない')
        self.home('/alpha/', '/beta/', '/gamma/')
        self.assert_rule('トップページのリンクが一致しない')

    def test_stopped_course_must_not_be_linked(self):
        self.two_courses()
        self.home('/alpha/', '/beta/day1')
        self.assert_rule('公開停止中の教材へのリンク')

    def test_unknown_condition(self):
        for condition in ("${{ github.ref == 'refs/heads/main' }}", '${{ true }}', ''):
            with self.subTest(condition):
                self.two_courses(condition=condition)
                self.assert_rule('公開条件を判定できない')

    def test_invalid_builds(self):
        self.one_course()
        two = workflow({'alpha': None, 'beta': None})
        cases = {
            'source と destination が対応しない': two.replace('./_site/beta', './_site/other'),
            'ビルドが重複': two.replace('beta', 'alpha'),
            'トップページのビルドが1つでない': yaml.safe_dump({'jobs': {'build': {'steps': []}}}),
        }
        for rule, content in cases.items():
            with self.subTest(rule):
                write(self.repo, discover.PRODUCTION_WORKFLOW, content)
                self.assert_rule(rule)

    def test_preview_requires_every_course(self):
        self.two_courses()
        self.workflows({'alpha': None}, {'alpha': None})
        self.assert_rule('PR のビルドと教材のフォルダが一致しない', call=lambda: check_preview(self.repo, self.site))

    def test_exit_codes(self):
        def run():
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                code = discover.main(['--repo', str(self.repo), '--site', str(self.site)])
            self.assertNotIn(str(self.repo.parent), errors.getvalue())
            return code

        self.one_course()
        self.assertEqual(0, run())
        self.home('/alpha/', '/gamma/')
        self.assertEqual(3, run())
        (self.site / 'index.html').unlink()
        self.assertEqual(2, run())


class LinkPathTest(unittest.TestCase):
    def test_normalize(self):
        cases = {
            'day1': '/a/day1', './day1?x=1#y': '/a/day1', '../b/': '/b/', '..': '/', '#top': '/a/index',
            'https://KJ-SAITO-COM.github.io/a/': '/a/', 'https://kj-saito-com.github.io': '/',
            '//kj-saito-com.github.io/a': '/a', '/a/%64ay1': '/a/day1', '/a/Day1': '/a/Day1',
            'https://example.com/a/': None, 'mailto:someone': None,
        }
        for href, expected in cases.items():
            with self.subTest(href):
                self.assertEqual(expected, link_path(href, '/a/index', 'x'))

    def test_reject(self):
        for href in ('/../a', '/a/%2e%2e/%2e%2e/b', '/a//b', '/a\\b', '/%252e%252e/a'):
            with self.subTest(href), self.assertRaises(ScopeError):
                link_path(href, '/', 'x')


class BaselineTest(SiteCase):
    def check(self, site):
        public = discover_public(REPO, site)
        counts = {c.course_id: (c.counts.learning, c.counts.answers, c.counts.teachers) for c in public}
        self.assertEqual(list(BASELINE.items()), list(counts.items()))
        self.assertEqual((77, 50, 9), tuple(map(sum, zip(*counts.values()))))
        page_ids = [p.page_id for c in public for p in c.pages]
        self.assertEqual(len(page_ids), len(set(page_ids)))
        self.assertFalse([p for p in page_ids if re.search(r'/(answers|teacher)/|^code_design/', p)])
        preview = {c.course_id: (c.learning, c.answers, c.teachers) for c in check_preview(REPO, site)}
        self.assertEqual({**BASELINE, **STOPPED_BASELINE}, preview)

    def test_repository_sources(self):
        """教材の Markdown の置き場所と、レイアウト・curriculum.yml から作った仮の HTML で確かめる。"""
        readme = (REPO / 'README.md').read_text(encoding='utf-8')
        self.home(*re.findall(r'\]\((https?://[^)\s]+)\)', readme))
        for name in {**BASELINE, **STOPPED_BASELINE}:
            root = REPO / name
            config = yaml.safe_load((root / '_config.yml').read_text(encoding='utf-8'))
            curriculum = yaml.safe_load((root / '_data/curriculum.yml').read_text(encoding='utf-8'))
            layout = (root / '_layouts/default.html').read_text(encoding='utf-8')
            sidebar = re.findall(r'class="sidebar-top[^>]*href="\{\{ \'([^\']+)\' \| relative_url \}\}">([^<]+)<', layout)
            if 'site.data.curriculum.pages' in layout:
                sidebar += [(page['url'], page['title']) for page in curriculum['pages']]
            for path in root.rglob('*.md'):
                relative = path.relative_to(root)
                if relative.parts[0] not in config.get('exclude', []) and not relative.parts[0].startswith('_'):
                    write(self.site, f'{name}/{relative.with_suffix(".html").as_posix()}', PAGE)
            write(self.site, f'{name}/index.html', top_html(name, curriculum, sidebar))
        self.check(self.site)

    @unittest.skipUnless(os.environ.get('AI_CONTENT_SITE'), 'AI_CONTENT_SITE に、ビルドした _site を指定したときだけ確かめる')
    def test_built_site(self):
        self.check(Path(os.environ['AI_CONTENT_SITE']))


if __name__ == '__main__':
    unittest.main()
