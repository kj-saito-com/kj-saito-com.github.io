"""出力・検証・コマンドのテスト。

- 小さな仮のサイトで、ファイルの中身・ハッシュ・検証の規則・書き出しの決まりを確かめる
- 環境変数 AI_CONTENT_SITE に、全教材をビルドした _site を渡すと、公開する全教材でも確かめる
"""
import contextlib
import io
import json
import os
import re
import unittest
from pathlib import Path

from script.ai_content import __main__ as cli
from script.ai_content.discover import ScopeError, discover_public
from script.ai_content.export import CHUNK_SIZE, MANIFEST, build_files, convert_page, sha256
from script.ai_content.extract import SiteIndex
from script.ai_content.tests.test_discover import BASELINE, REPO, SiteCase, write
from script.ai_content.validate import validate_files

COMMIT = '0123456789' * 4
SECRET = 'ここは折りたたみの中にだけ書いてある解答の文です'
HOST = 'https://kj-saito-com.github.io'
DAY1 = ('<p>前書き</p><h2 id="この日のゴール">この日のゴール</h2><p>目標</p>'
        '<h2 id="fig">図</h2><p><img src="a.svg" alt="配列の図"></p><p><a href="guide">進め方</a>と<code>a`[x](/none)</code></p>'
        f'<details><summary>解答</summary><p>{SECRET}</p></details><h2 id="empty">空の節</h2>'
        '<h2 id="q">考える</h2><form data-choice="q1"><legend>どれですか</legend><label>A</label></form>')


def convert(index, courses, backwards=False):
    pairs = [(course, page) for course in courses for page in course.pages]
    return {page.page_id: convert_page(index, course, page) for course, page in (pairs[::-1] if backwards else pairs)}


class ExportCase(SiteCase):
    def build(self, body=DAY1):
        self.one_course()
        write(self.site, 'alpha/day1.html', f'<article id="article">{body}</article>')
        if not (self.site / 'alpha/a.svg').exists():
            write(self.site, 'alpha/a.svg', '<svg/>')
        self.courses = self.public()
        self.index = SiteIndex(self.site, self.courses)
        self.results = convert(self.index, self.courses)
        return build_files(self.courses, self.results, COMMIT)

    def day1(self, body=DAY1):
        self.build(body)
        return self.results['alpha/day1']


class FilesTest(ExportCase):
    def test_file_set_and_references(self):
        files = self.build()
        names = ['index', 'guide', 'setup', 'day1', 'part/day2', 'extra']
        self.assertEqual({'llms.txt', 'ai/catalog.json', MANIFEST, 'alpha/llms.txt', 'alpha/ai/course.json',
                          'alpha/ai/chunks.jsonl', *(f'alpha/ai/{name}.md' for name in names)}, set(files))
        validate_files(self.index, self.courses, files)

        course = json.loads(files['alpha/ai/course.json'])
        self.assertEqual([f'alpha/{name}' for name in names], [page['page_id'] for page in course['pages']])
        self.assertEqual(['overview', 'guide', 'setup', 'lesson', 'lesson', 'lesson'],
                         [page['kind'] for page in course['pages']])
        self.assertEqual({'day': 1, 'core': True}, course['pages'][3]['metadata'])
        self.assertEqual({'id': 'p2', 'title': '発展', 'page_ids': ['alpha/extra']}, course['phases'][1])

        manifest = json.loads(files[MANIFEST])
        self.assertEqual(COMMIT, manifest['source_commit'])
        self.assertEqual(sorted(set(files) - {MANIFEST}), [record['path'] for record in manifest['files']])

    def test_llms(self):
        files = self.build()
        self.assertIn(f'- [alpha]({HOST}/alpha/llms.txt): 説明\n', files['llms.txt'].decode())
        text = files['alpha/llms.txt'].decode()
        self.assertEqual(['補助資料', '前半', '発展'], re.findall('^## (.+)$', text, re.M))
        self.assertIn(f'- [Day 1 1日目]({HOST}/alpha/ai/day1.md)\n', text)

    def test_markdown(self):
        self.assertEqual(
            f'> 教材：alpha  \n> 元ページ：[1日目]({HOST}/alpha/day1)\n\n# 1日目\n\n前書き\n\n## この日のゴール\n\n目標\n\n'
            '## 図\n\n![配列の図](/alpha/a.svg)\n\n[進め方](/alpha/guide)と``a`[x](/none)``\n\n'
            '## 空の節\n\n## 考える\n\nどれですか\n\n- A\n', self.day1()['markdown'])

    def test_no_secret_and_no_local_path(self):
        output = b''.join(self.build().values()).decode()
        for text in (SECRET, 'answers/', 'teacher/', str(self.repo.parent)):
            self.assertNotIn(text, output)

    def test_same_bytes_in_any_order_and_after_saving(self):
        files = self.build()
        # 逆の順に変換し、JSON で保存して読み直したものからでも、同じ結果になる（ページ単位で使い回すため）
        results = json.loads(json.dumps(convert(SiteIndex(self.site, self.courses), self.courses, backwards=True)))
        again = build_files(self.courses, results, COMMIT)
        self.assertEqual(list(files.items()), list(again.items()))


class ChunkTest(ExportCase):
    def test_ids_kinds_and_sources(self):
        result = self.day1()
        self.assertEqual([
            ('_lead~1', 'text', '/alpha/day1'),
            ('この日のゴール~1', 'objective', '/alpha/day1#%E3%81%93%E3%81%AE%E6%97%A5%E3%81%AE%E3%82%B4%E3%83%BC%E3%83%AB'),
            ('fig~1', 'text', '/alpha/day1#fig'),
            ('q~1', 'exercise', '/alpha/day1#q'),
        ], [(chunk['chunk_id'].partition('#')[2], chunk['kind'], chunk['source_url']) for chunk in result['chunks']])
        # 本文のない節も、節としては残す
        self.assertEqual([], result['page']['sections'][3]['chunk_ids'])
        self.assertEqual([{'exercise_id': 'alpha/day1#q/exercise/q1', 'section_id': 'alpha/day1#q',
                           'source_kind': 'choice', 'chunk_ids': ['alpha/day1#q~1']}], result['page']['exercises'])

    def test_split(self):
        half, long = 'あ' * (CHUNK_SIZE // 2 - 1), 'い' * (CHUNK_SIZE + 1)
        result = self.day1(f'<p>{half}</p><p>{half}</p><p>う</p><pre>{long}</pre><p>え</p>')
        self.assertEqual([f'{half}\n\n{half}', 'う', f'```\n{long}\n```', 'え'],
                         [chunk['content'] for chunk in result['chunks']])

    def test_mixed(self):
        result = self.day1('<h2 id="q">問い</h2><p>場面</p><form data-choice="q1"><legend>a</legend></form>')
        self.assertEqual(['mixed'], [chunk['kind'] for chunk in result['chunks']])


class HashTest(ExportCase):
    @staticmethod
    def sections(result):
        return {item['section_id']: item['content_hash'] for item in result['manifest']['sections']}

    def changed(self, before, after):
        old, new = self.sections(before), self.sections(after)
        return [name.partition('#')[2] for name in new if old.get(name) != new[name]]

    def test_image_bytes_change_only_its_section(self):
        before = self.day1()
        write(self.site, 'alpha/a.svg', '<svg><g/></svg>')
        after = self.day1()
        self.assertEqual(['fig'], self.changed(before, after))
        self.assertEqual(before['chunks'], after['chunks'])
        self.assertNotEqual(before['manifest']['content_hash'], after['manifest']['content_hash'])

    def test_text_change(self):
        before = self.day1()
        self.assertEqual(['fig'], self.changed(before, self.day1(DAY1.replace('配列の図', '別の図'))))
        self.assertEqual(before, self.day1(DAY1.replace(SECRET, '別の解答')))


class ValidateTest(ExportCase):
    COURSE = 'alpha/ai/course.json'
    CHUNKS = 'alpha/ai/chunks.jsonl'
    DAY1 = 'alpha/ai/day1.md'

    def assert_invalid(self, rule, files):
        with self.assertRaises(ScopeError) as caught:
            validate_files(self.index, self.courses, files)
        self.assertIn(rule, caught.exception.rule)
        self.assertNotIn(SECRET, str(caught.exception))

    def test_course_errors(self):
        def missing_id(course):
            del course['pages'][3]['exercises'][0]['exercise_id']

        def duplicate_id(course):
            course['pages'][3]['exercises'] *= 2

        def unknown_chunk(course):
            course['pages'][3]['exercises'][0]['chunk_ids'] = ['alpha/day1#fig~1']

        def unknown_version(course):
            course['schema_version'] = '2.0'

        def number_as_flag(course):
            course['pages'][0]['has_answer'] = 0

        def lost_chunk(course):
            course['pages'][3]['sections'][0]['chunk_ids'] = []

        def lost_page(course):
            course['pages'].pop()

        cases = {'必須の項目がない': missing_id, 'ID が重複': duplicate_id, '出典のチャンクがない': unknown_chunk,
                 '値の型が違う': unknown_version, '型が違う': number_as_flag, 'チャンクの参照': lost_chunk,
                 'ページの一覧': lost_page}
        files = self.build()
        for rule, change in cases.items():
            with self.subTest(change.__name__):
                course = json.loads(files[self.COURSE])
                change(course)
                self.assert_invalid(rule, {**files, self.COURSE: (json.dumps(course) + '\n').encode()})

    def test_file_errors(self):
        files = self.build()
        day1 = files[self.DAY1].decode()
        cases = {
            '余分なファイル': {'alpha/ai/old.md': b'a\n'},
            'ハッシュが一致しない': {self.CHUNKS: files[self.CHUNKS].replace('目標'.encode(), '目的'.encode())},
            'チャンクの本文が Markdown にない': {self.DAY1: day1.replace('目標', '目的').encode()},
            '除外した文が出力にある': {self.DAY1: f'{day1}\n{SECRET}\n'.encode()},
            'ファイルのハッシュが一致しない': {self.DAY1: f'{day1}\n追記\n'.encode()},
            '改行が LF でない': {self.DAY1: day1.replace('\n', '\r\n').encode()},
            'JSON を読み取れない': {self.COURSE: b'{\n'},
        }
        for rule, change in cases.items():
            with self.subTest(rule):
                self.assert_invalid(rule, {**files, **change})
        del files[self.DAY1]
        self.assert_invalid('ファイルが足りない', files)

    def test_link_errors(self):
        files = self.build()
        for url in ('/alpha/answers/day1', '/beta/', '/alpha/guide#none', f'{HOST}/alpha/teacher/day2'):
            with self.subTest(url):
                text = files[self.DAY1].decode() + f'\n[x]({url})\n'
                self.assert_invalid('リンク先が公開範囲にない', {**files, self.DAY1: text.encode()})


class CommandTest(ExportCase):
    def setUp(self):
        super().setUp()
        self.build()
        self.out = self.repo.parent / 'work/public'

    def call(self, command, out=None):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = cli.main([command, '--repo', str(self.repo), '--site', str(self.site),
                             '--out', str(out or self.out), '--source-commit', COMMIT])
        self.assertNotIn(str(self.repo.parent), output.getvalue())
        self.assertNotIn(SECRET, output.getvalue())
        return code

    def test_build_and_verify(self):
        before = cli.read_output(self.site)
        self.assertEqual(0, self.call('build'))
        self.assertEqual(0, self.call('verify'))
        self.assertEqual(before, cli.read_output(self.site))
        self.assertEqual([self.out], list(self.out.parent.iterdir()))   # 一時フォルダを残さない

        second = self.out.parent / 'second'
        second.mkdir()      # 空のフォルダなら使える
        self.assertEqual(0, self.call('build', second))
        self.assertEqual(cli.read_output(self.out), cli.read_output(second))

    def test_verify_finds_changes(self):
        self.assertEqual(2, self.call('verify'))
        self.assertEqual(0, self.call('build'))
        extra = self.out / 'alpha/ai/old.md'
        extra.write_text('a\n', encoding='utf-8')
        self.assertEqual(3, self.call('verify'))
        extra.unlink()
        write(self.site, 'alpha/a.svg', '<svg><g/></svg>')      # 図の中身だけが古い
        self.assertEqual(3, self.call('verify'))

    def test_existing_files_are_kept(self):
        write(self.out, 'memo.txt', '残す')
        self.assertEqual(3, self.call('build'))
        self.assertEqual({'memo.txt': '残す'.encode()}, cli.read_output(self.out))
        for out in (self.site, self.site / 'new', self.site.parent):
            with self.subTest(out.name):
                self.assertEqual(3, self.call('build', out))

    def test_collision_with_site(self):
        for file in ('llms.txt', 'alpha/ai'):
            with self.subTest(file):
                write(self.site, file, '元のファイル')
                self.assertEqual(3, self.call('build'))
                self.assertEqual('元のファイル', (self.site / file).read_text(encoding='utf-8'))
                self.assertFalse(self.out.exists())
                (self.site / file).unlink()

    def test_symlink(self):
        target = self.repo.parent / 'target'
        target.mkdir()
        self.out.parent.mkdir()
        try:
            self.out.symlink_to(target, target_is_directory=True)
        except OSError:
            self.skipTest('シンボリックリンクを作れない環境')
        self.assertEqual(3, self.call('build'))
        self.assertEqual([], list(target.iterdir()))


@unittest.skipUnless(os.environ.get('AI_CONTENT_SITE'), 'AI_CONTENT_SITE に、ビルドした _site を指定したときだけ確かめる')
class BuiltSiteTest(unittest.TestCase):
    def test_every_course(self):
        site = Path(os.environ['AI_CONTENT_SITE'])
        courses = discover_public(REPO, site)
        index = SiteIndex(site, courses)
        commit = cli.head_commit(REPO)
        files = build_files(courses, convert(index, courses), commit)
        validate_files(index, courses, files)
        cli.check_collisions(site, files)

        self.assertEqual(77, sum(path.endswith('.md') for path in files))
        self.assertEqual(7, sum(path.endswith('llms.txt') for path in files))
        self.assertEqual(77 + 7 + 2 * len(BASELINE) + 2, len(files))
        self.assertEqual([], [path for path in files if re.search(r'answers|teacher|code_design', path)])
        manifest = json.loads(files[MANIFEST])
        self.assertEqual(commit, manifest['source_commit'])
        self.assertTrue(all(record['sha256'] == sha256(files[record['path']]) for record in manifest['files']))

        again = build_files(courses, convert(SiteIndex(site, courses), courses, backwards=True), commit)
        self.assertEqual([], [path for path in files if files[path] != again.get(path)])
        self.assertEqual(list(files), list(again))


if __name__ == '__main__':
    unittest.main()
