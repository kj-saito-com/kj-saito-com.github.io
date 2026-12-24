"""キャッシュの使い回しと、前回の版との比較のテスト。小さな仮のサイトだけを使う。"""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from script.ai_content import __main__ as cli
from script.ai_content import cache
from script.ai_content.diff import compare, read_previous
from script.ai_content.discover import InputError, ScopeError
from script.ai_content.export import GENERATOR_VERSION, MANIFEST, _digest
from script.ai_content.tests.test_discover import CURRICULUM, FILES, PAGE, write
from script.ai_content.tests.test_export import COMMIT, DAY1, SECRET, ExportCase


def changed_curriculum(phase, item, **values):
    data = copy.deepcopy(CURRICULUM)
    data['phases'][phase]['items'][item].update(values)
    return data


class DeltaCase(ExportCase):
    def setUp(self):
        super().setUp()
        self.build()
        self.work = self.repo.parent / 'work'
        self.cache = self.work / 'cache'
        self.runs = 0

    def write_day1(self, body):
        write(self.site, 'alpha/day1.html', f'<article id="article">{body}</article>')

    def call(self, *options, code=0):
        """(出力したファイル, レポート)。失敗を期待するときは None"""
        self.runs += 1
        self.out, report = self.work / f'out{self.runs}', self.work / f'report{self.runs}.json'
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            actual = cli.main(['build', '--repo', str(self.repo), '--site', str(self.site), '--out', str(self.out),
                               '--source-commit', COMMIT, '--report', str(report), *map(str, options)])
        self.assertEqual(code, actual, output.getvalue())
        self.assertNotIn(str(self.repo.parent), output.getvalue())
        self.assertNotIn(SECRET, output.getvalue())
        if code:
            self.assertFalse(self.out.exists())
            return None
        text = report.read_text(encoding='utf-8')
        self.assertNotIn(SECRET, text)
        self.assertNotIn(str(self.repo.parent), text)
        return cli.read_output(self.out), json.loads(text)

    def incremental(self, *options, **expected):
        return self.call('--mode', 'incremental', '--cache', self.cache, *options, **expected)

    def assert_converted(self, converted, reused):
        """差分で作り、件数と、全件で作った結果との一致を確かめる。"""
        files, report = self.incremental()
        self.assertEqual({'mode': 'incremental', 'converted': converted, 'reused': reused}, report['conversion'])
        full, full_report = self.call()
        self.assertEqual(full, files)
        self.assertEqual((full_report['excluded'], full_report['notes']), (report['excluded'], report['notes']))
        return files, report

    def entry(self, page_id):
        return cache._entry_path(self.cache, page_id)


class ReuseTest(DeltaCase):
    def test_full_writes_but_does_not_read(self):
        for _ in range(2):
            _, report = self.call('--cache', self.cache)
            self.assertEqual({'mode': 'full', 'converted': 6, 'reused': 0}, report['conversion'])
        self.assertEqual(6, len(list(self.cache.glob('*.json'))))
        self.assert_converted(0, 6)

    def test_empty_cache(self):
        self.assert_converted(6, 0)
        self.assert_converted(0, 6)

    def test_changes(self):
        """変更 → 変換し直すページの数"""
        def image():
            write(self.site, 'alpha/a.svg', '<svg><g/></svg>')

        def course_title():
            write(self.repo, 'alpha/_config.yml', 'title: 新しい題名\ndescription: 説明\nbaseurl: /alpha\n')

        cases = {
            '本文': (1, lambda: self.write_day1(DAY1.replace('前書き', '序文'))),
            '折りたたみの中だけ': (0, lambda: self.write_day1(DAY1.replace(SECRET, '別の解答'))),
            '本文の外だけ': (0, lambda: write(self.site, 'alpha/guide.html', f'<style>a{{}}</style>{PAGE}')),
            '図の中身': (1, image),
            'リンク先の本文（リンク元は使い回す）': (1, lambda: write(self.site, 'alpha/guide.html', PAGE.replace('本文', '別の文'))),
            '教材の題名': (6, course_title),
        }
        for name, (converted, change) in cases.items():
            with self.subTest(name):
                self.build()
                write(self.site, 'alpha/a.svg', '<svg/>')
                self.incremental()
                change()
                self.assert_converted(converted, 6 - converted)

    def test_excluded_counts_are_current(self):
        _, before = self.incremental()
        self.write_day1(DAY1 + f'<details>{SECRET}</details>')
        _, after = self.assert_converted(0, 6)
        self.assertEqual(before['excluded']['details'] + 1, after['excluded']['details'])

    def test_page_settings(self):
        self.incremental()
        self.one_course(curriculum=changed_curriculum(0, 1, title='新しい題名'))
        self.write_day1(DAY1)
        self.assert_converted(1, 5)

    def test_unrelated_page_is_added(self):
        self.incremental()
        data = copy.deepcopy(CURRICULUM)
        data['pages'].append({'url': '/logs', 'title': '記録'})
        self.one_course(curriculum=data, files=FILES + ['logs'])
        self.write_day1(DAY1)
        self.assert_converted(1, 6)

    def test_link_target_is_withdrawn(self):
        body = DAY1 + '<p>次は<a href="extra">発展</a></p>'
        self.write_day1(body)
        files, _ = self.incremental()
        self.assertIn('[発展](/alpha/extra)', files['alpha/ai/day1.md'].decode())
        self.one_course(curriculum=changed_curriculum(1, 0, ready=False))
        self.write_day1(body)
        files, _ = self.assert_converted(1, 4)
        self.assertNotIn(b'alpha/extra', b''.join(files.values()))
        self.assertEqual(5, len(list(self.cache.glob('*.json'))))
        self.assertFalse(self.entry('alpha/extra').exists())

    def test_converter_change(self):
        self.incremental()
        with mock.patch.object(cache, 'converter_digest', return_value='別の版'):
            _, report = self.incremental()
        self.assertEqual((6, []), (report['conversion']['converted'], report['warnings']))


class BrokenCacheTest(DeltaCase):
    def setUp(self):
        super().setUp()
        self.incremental()
        self.path = self.entry('alpha/day1')

    def forge(self, change):
        """ハッシュのつじつまを合わせて書き換える。"""
        entry = json.loads(self.path.read_bytes())
        change(entry['result'])
        entry['result_hash'] = _digest(entry['result'])
        self.path.write_text(json.dumps(entry), encoding='utf-8')

    def test_broken_page_is_converted_again(self):
        good = self.path.read_bytes()
        cases = {
            '空': b'', '途中まで': good[:-20], 'UTF-8 でない': b'\xff\xfe\xff', '形が違う': b'[]',
            '本文の書き換え': good.replace('前書き'.encode(), '改変'.encode()),
            '別のページ': self.entry('alpha/guide').read_bytes(),
        }
        for name, content in cases.items():
            with self.subTest(name):
                self.path.write_bytes(content)
                _, report = self.assert_converted(1, 5)
                self.assertEqual(['alpha/day1'], [warning['target'] for warning in report['warnings']])
                self.assertEqual(good, self.path.read_bytes())

    def test_missing_page_is_not_a_warning(self):
        self.path.unlink()
        _, report = self.assert_converted(1, 5)
        self.assertEqual([], report['warnings'])

    def test_forged_type(self):
        self.forge(lambda result: result.pop('chunks'))
        _, report = self.assert_converted(1, 5)
        self.assertEqual(1, len(report['warnings']))

    def test_forged_content_fails_validation_and_everything_is_converted(self):
        good = self.path.read_bytes()
        self.forge(lambda result: result.update(markdown=result['markdown'] + f'\n{SECRET}\n'))
        _, report = self.assert_converted(6, 0)
        self.assertEqual(['cache'], [warning['target'] for warning in report['warnings']])
        self.assertEqual(good, self.path.read_bytes())

    def test_no_secret_in_cache(self):
        text = b''.join(path.read_bytes() for path in self.cache.iterdir()).decode()
        for word in (SECRET, '<article', '<details', 'answers/', 'teacher/', str(self.repo.parent)):
            self.assertNotIn(word, text)


class ProtectTest(DeltaCase):
    def symlink(self, link, target):
        link.parent.mkdir(parents=True, exist_ok=True)
        try:
            link.symlink_to(target)
        except OSError:
            self.skipTest('シンボリックリンクを作れない環境')

    def test_cache_is_required(self):
        self.call('--mode', 'incremental', code=2)

    def test_folder_with_other_files(self):
        write(self.cache, 'memo.txt', '残す')
        self.incremental(code=3)
        self.assertEqual({'memo.txt': '残す'.encode()}, cli.read_output(self.cache))

    def assert_cache_refused(self):
        """読む前の確認でも、保存の直前の確認でも止まり、フォルダの中身は変わらない。"""
        before = {path.name: path.read_bytes() for path in self.cache.iterdir()}
        self.incremental(code=3)
        self.call('--cache', self.cache, code=3)
        with self.assertRaises(ScopeError):
            cache.save_cache(self.cache, None, [], cache.Conversion())
        self.assertEqual(before, {path.name: path.read_bytes() for path in self.cache.iterdir()})

    def test_unrelated_files_with_the_same_name_pattern(self):
        write(self.cache, f'{"a" * 64}.json', '{"別の用途": "残す"}')
        self.assert_cache_refused()

    def test_empty_folder_gets_marker(self):
        self.cache.mkdir(parents=True)
        self.incremental()
        self.assertEqual(cache.MARKER_CONTENT, (self.cache / cache.MARKER).read_bytes())
        self.assert_converted(0, 6)

    def test_marker_is_missing_or_different(self):
        self.incremental()
        marker = self.cache / cache.MARKER
        for content in (b'', b'other\n', cache.MARKER_CONTENT + b'x'):
            with self.subTest(content):
                marker.write_bytes(content)
                self.assert_cache_refused()
        marker.unlink()
        self.assert_cache_refused()

    def test_links_in_marked_cache(self):
        self.incremental()
        target = self.repo.parent / 'marker'
        target.write_bytes(cache.MARKER_CONTENT)
        entry = self.cache / f'{"a" * 64}.json'
        self.symlink(entry, target)
        self.assert_cache_refused()
        entry.unlink()

        marker = self.cache / cache.MARKER
        marker.unlink()
        self.symlink(marker, target)        # 中身が正しくても、リンクは使わない
        self.assert_cache_refused()
        self.assertTrue(marker.is_symlink())
        self.assertEqual(cache.MARKER_CONTENT, target.read_bytes())

    def test_symlinks(self):
        target = self.repo.parent / 'target'
        target.mkdir()
        self.symlink(self.cache, target)
        self.incremental(code=3)
        self.assertEqual([], list(target.iterdir()))
        self.cache.unlink()

        write(target, 'memo.json', '残す')
        self.symlink(self.entry('alpha/day1'), target / 'memo.json')
        self.incremental(code=3)
        self.assertEqual('残す', (target / 'memo.json').read_text(encoding='utf-8'))

        self.symlink(self.work / 'manifest.json', target / 'memo.json')
        self.call('--baseline', self.work / 'manifest.json', code=3)

    def test_overlapping_places(self):
        for name in ('out1', 'out2/cache', 'OUT3', '.'):
            with self.subTest(name):
                self.call('--cache', self.work / name, code=3)
        for path in (self.site / 'cache', self.site):
            with self.subTest(path.name):
                self.call('--cache', path, code=3)
        self.call('--cache', self.cache, '--report', self.cache / 'report.json', code=3)
        self.call('--report', self.site / 'report.json', code=3)
        self.assertFalse((self.site / 'report.json').exists())

    def test_existing_report_is_kept(self):
        write(self.work, 'memo.json', '残す')
        self.call('--report', self.work / 'memo.json', code=3)
        self.assertEqual('残す', (self.work / 'memo.json').read_text(encoding='utf-8'))

    def test_failed_build_does_not_change_cache(self):
        self.incremental()
        before = cli.read_output(self.cache)
        self.write_day1(DAY1.replace('前書き', '序文'))
        write(self.site, 'llms.txt', '元のファイル')
        self.incremental(code=3)
        self.assertEqual(before, cli.read_output(self.cache))


def pages(**listed):
    """ページの名前 → 「節の名前＋ハッシュ」の一覧（'a1' は、節 a のハッシュが 1）"""
    return [{'page_id': f'alpha/{name}', 'content_hash': ' '.join(sections),
             'sections': [{'section_id': f'alpha/{name}#{text[0]}', 'content_hash': text[1:]} for text in sections]}
            for name, sections in listed.items()]


class CompareTest(unittest.TestCase):
    def check(self, old, new, pages=None, **sections):
        report = compare(old, new, lambda page_id: False)
        for key, expected in (('sections', sections), ('pages', pages)):
            if expected is not None:
                actual = {status: [name.partition('/')[2] for name in names]
                          for status, names in report[key].items() if status != 'counts' and names}
                self.assertEqual(expected, actual)
        return report

    def test_one_section(self):
        report = self.check(pages(x=['a1', 'b1', 'c1']), pages(x=['a1', 'b2', 'c1']), changed=['x#b'])
        self.assertEqual({'added': 0, 'changed': 1, 'reordered': 0, 'removed': 0, 'withdrawn': 0, 'unchanged': 2},
                         report['sections']['counts'])

    def test_order(self):
        old = pages(x=['a1', 'b1', 'c1'])
        self.check(old, pages(x=['b1', 'a1', 'c1']), reordered=['x#b', 'x#a'])
        # 追加・削除による位置のずれは、順序の変更ではない
        self.check(old, pages(x=['z1', 'a1', 'b1', 'c1']), added=['x#z'])
        self.check(old, pages(x=['b1', 'c1']), removed=['x#a'])
        # 内容も変わったときは、変更を優先する
        self.check(old, pages(x=['b2', 'a1', 'c1']), changed=['x#b'], reordered=['x#a'])

    def test_page_order_does_not_move_sections(self):
        self.check(pages(x=['a1'], y=['a1']), pages(y=['a1'], x=['a1']), pages={'reordered': ['y', 'x']})

    def test_removed_and_withdrawn(self):
        report = compare(pages(x=['a1'], y=['a1'], z=['a1']), pages(z=['a1']), lambda page_id: page_id == 'alpha/y')
        self.assertEqual((['alpha/x#a'], ['alpha/y#a']), (report['sections']['removed'], report['sections']['withdrawn']))
        self.assertEqual((['alpha/x'], ['alpha/y']), (report['pages']['removed'], report['pages']['withdrawn']))


class BaselineTest(DeltaCase):
    def test_compared(self):
        self.call()
        baseline = self.out / MANIFEST
        _, report = self.call('--baseline', baseline)
        self.assertEqual(('compared', None, False),
                         (report['baseline'], report['baseline_reason'], report['generator_changed']))
        self.assertEqual({'source_commit': COMMIT, 'generator_version': GENERATOR_VERSION}, report['previous'])
        self.assertEqual({'unchanged'}, {status for status, n in report['sections']['counts'].items() if n})

        self.write_day1(DAY1.replace('前書き', '序文'))
        files, report = self.incremental('--baseline', baseline)
        self.assertEqual(['alpha/day1#_lead'], report['sections']['changed'])
        self.assertEqual(['alpha/day1'], report['pages']['changed'])
        self.assertEqual(self.call()[0], files)     # 比較元があってもなくても、公開物は同じ

    def test_generator_change(self):
        self.call()
        manifest = json.loads((self.out / MANIFEST).read_bytes())
        write(self.work, 'old.json', json.dumps({**manifest, 'generator_version': '0.9'}))
        self.assertTrue(self.call('--baseline', self.work / 'old.json')[1]['generator_changed'])

    def test_initial(self):
        _, report = self.call('--initial')
        self.assertEqual(('initial', None, 6), (report['baseline'], report['previous'], len(report['pages']['added'])))
        self.assertEqual({'added'}, {status for status, n in report['sections']['counts'].items() if n})
        baseline = self.out / MANIFEST
        self.call('--initial', '--baseline', baseline, code=2)

    def test_unavailable_is_not_all_added(self):
        write(self.work, 'broken.json', '{')
        cases = {'not_given': (), 'missing': ('--baseline', self.work / 'none.json'),
                 'invalid': ('--baseline', self.work / 'broken.json')}
        for reason, options in cases.items():
            with self.subTest(reason):
                _, report = self.call(*options)
                self.assertEqual(('unavailable', reason, None, None),
                                 tuple(report[key] for key in ('baseline', 'baseline_reason', 'pages', 'sections')))

    def test_not_ready_and_deleted(self):
        self.call()
        baseline = self.out / MANIFEST
        self.one_course(curriculum=changed_curriculum(1, 0, ready=False))
        self.write_day1(DAY1)
        files, report = self.call('--baseline', baseline)
        self.assertEqual((['alpha/extra#_lead'], []), (report['sections']['withdrawn'], report['sections']['removed']))
        self.assertNotIn(b'alpha/extra', b''.join(files.values()))
        stopped = self.out / MANIFEST

        data = copy.deepcopy(CURRICULUM)
        data['phases'].pop()
        self.one_course(curriculum=data)
        self.write_day1(DAY1)
        (self.site / 'alpha/extra.html').unlink()
        _, report = self.call('--baseline', baseline)
        self.assertEqual(([], ['alpha/extra#_lead']), (report['sections']['withdrawn'], report['sections']['removed']))

        self.build()        # 再公開は、新しい追加として扱う
        _, report = self.call('--baseline', stopped)
        self.assertEqual(['alpha/extra#_lead'], report['sections']['added'])

    def test_missing_html_is_an_error(self):
        self.call()
        (self.site / 'alpha/extra.html').unlink()
        self.call('--baseline', self.out / MANIFEST, code=3)

    def test_stopped_course(self):
        self.course('beta')
        self.workflows({'alpha': None, 'beta': None})
        self.home('/alpha/', '/beta/')
        self.incremental()
        baseline = self.out / MANIFEST
        self.workflows({'alpha': None, 'beta': '${{ false }}'})
        self.home('/alpha/')
        files, report = self.incremental('--baseline', baseline)
        self.assertEqual({'mode': 'incremental', 'converted': 0, 'reused': 6}, report['conversion'])
        self.assertEqual(6, len(report['pages']['withdrawn']))
        self.assertEqual({'beta'}, {name.partition('/')[0] for name in report['sections']['withdrawn']})
        cached = [path.read_bytes() for path in self.cache.iterdir()]
        self.assertNotIn(b'beta', b''.join([*files.values(), *cached]))


class ReadPreviousTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'manifest.json'
        self.manifest = {
            'schema_version': '1.0', 'source_commit': COMMIT, 'generator_version': '1.0.0', 'files': [],
            'pages': [{'page_id': 'alpha/x', 'content_hash': 'a' * 64, 'sections': [
                {'section_id': f'alpha/x#{name}', 'content_hash': 'b' * 64, 'order': order}
                for order, name in enumerate('ab', 1)]}],
        }

    def read(self, manifest):
        self.path.write_text(json.dumps(manifest), encoding='utf-8')
        return read_previous(self.path)

    def test_valid(self):
        self.assertEqual(self.manifest, self.read(self.manifest).manifest)

    def test_invalid(self):
        def change(function):
            data = copy.deepcopy(self.manifest)
            function(data, data['pages'][0]['sections'])
            return data

        cases = {
            '別の主要版': change(lambda data, _: data.update(schema_version='2.0')),
            'コミットがない': change(lambda data, _: data.pop('source_commit')),
            'ページの重複': change(lambda data, _: data.update(pages=data['pages'] * 2)),
            '節の重複': change(lambda _, sections: sections[1].update(section_id='alpha/x#a')),
            '別のページの節': change(lambda _, sections: sections[1].update(section_id='alpha/y#b')),
            '順番': change(lambda _, sections: sections[1].update(order=5)),
            '書けない文字': change(lambda data, _: data.update(generator_version='\ud800')),
        }
        for name, data in cases.items():
            with self.subTest(name):
                previous = self.read(data)
                self.assertEqual(('unavailable', 'invalid', None),
                                 (previous.baseline, previous.reason, previous.manifest))

    def test_folder(self):
        self.path.mkdir()
        self.assertEqual('unavailable', read_previous(self.path).baseline)

    def test_initial_with_baseline(self):
        self.path.write_text('{}', encoding='utf-8')
        with self.assertRaises(InputError):
            read_previous(self.path, initial=True)

    def test_symlink(self):
        try:
            self.path.symlink_to(self.path.parent / 'none.json')
        except OSError:
            self.skipTest('シンボリックリンクを作れない環境')
        with self.assertRaises(ScopeError):
            read_previous(self.path)


if __name__ == '__main__':
    unittest.main()
