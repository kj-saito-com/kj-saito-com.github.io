"""配信の前後の処理と、公開用ワークフローの決まりのテスト。公開サイトには通信しない。"""
import contextlib
import http.server
import io
import json
import os
import re
import threading
import unittest
from unittest import mock

import yaml

from script import preview
from script.ai_content import __main__ as cli
from script.ai_content import publish
from script.ai_content.discover import PRODUCTION_WORKFLOW, read_builds
from script.ai_content.export import MANIFEST, _json
from script.ai_content.tests.test_discover import BASELINE, REPO, STOPPED_BASELINE, write
from script.ai_content.tests.test_export import COMMIT, DAY1, SECRET, ExportCase


class FakeSite:
    """公開サイトの代わり。responses は、パス → (状態コード, 本文)。書いていないパスは 404"""

    def __init__(self, files=(), tops=('', 'alpha/')):
        self.responses = {path: (200, content) for path, content in dict(files).items()}
        self.responses.update({path: (200, b'<html>') for path in tops})
        self.requests = []
        self.after_wait = {}    # 待ったあとに変わる応答

    def get(self, path):
        self.requests.append(path)
        return self.responses.get(path, (404, b''))

    def sleep(self, seconds):
        self.responses.update(self.after_wait)


class PublishCase(ExportCase):
    def setUp(self):
        super().setUp()
        self.files = self.build()
        self.work = self.repo.parent / 'work'
        self.work.mkdir()
        self.runs = 0

    def call(self, *args, web=None, code=0):
        web = web or FakeSite()
        output = io.StringIO()
        # CI の本物の summary には書かない
        with mock.patch.object(publish, 'get', web.get), mock.patch.object(publish.time, 'sleep', web.sleep), \
                mock.patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(self.work / 'summary.md')}), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            actual = publish.main(list(map(str, args)))
        text = output.getvalue()
        self.assertEqual(code, actual, text)
        for word in (SECRET, str(self.repo.parent)):
            self.assertNotIn(word, text)
        return text

    def generate(self, *options):
        self.runs += 1
        out, report = self.work / f'out{self.runs}', self.work / f'report{self.runs}.json'
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = cli.main(['build', '--repo', str(self.repo), '--site', str(self.site), '--source-commit', COMMIT,
                             '--out', str(out), '--report', str(report), *map(str, options)])
        self.assertEqual(0, code, output.getvalue())
        return out, report

    def fetch(self, web, copy=None):
        """(比較元のバイト列か None, 前の版のファイルの一覧, 表示)"""
        self.runs += 1
        last, out, known = (self.work / f'{name}{self.runs}.json' for name in ('last', 'previous', 'known'))
        if copy is not None:
            last.write_bytes(copy)
        text = self.call('fetch', '--last', last, '--out', out, '--known', known, web=web)
        self.previous = out
        return out.read_bytes() if out.exists() else None, json.loads(known.read_bytes()), text


class FetchTest(PublishCase):
    def test_same_as_copy(self):
        manifest = self.files[MANIFEST]
        previous, known, text = self.fetch(FakeSite(self.files), manifest)
        self.assertEqual(manifest, previous)
        self.assertEqual(sorted(set(self.files) - {MANIFEST}), known)
        self.assertIn('控えと一致', text)

    def test_unavailable(self):
        manifest = self.files[MANIFEST]
        listed = sorted(set(self.files) - {MANIFEST})
        other = json.loads(manifest)
        other['source_commit'] = 'f' * 40
        other['files'] = [{'path': 'alpha/ai/old.md', 'sha256': 'a' * 64, 'bytes': 1}]
        outside = json.loads(manifest)
        outside['files'][0]['path'] = 'alpha/ai/../../index.html'
        cases = {   # 理由 → (応答, 控え, 前の版のファイル)
            '公開中の版がない': ((404, b''), None, []),
            '取得できない（状態 0）': ((0, b''), manifest, listed),
            '取得できない（状態 503）': ((503, b''), manifest, listed),
            '取得できない（状態 302）': ((302, b''), manifest, listed),
            '正しい manifest.json でない': ((200, b'<html>'), manifest, listed),
            '控えがない': ((200, manifest), None, listed),
            '控えと違う': ((200, _json(other).encode()), manifest, sorted([*listed, 'alpha/ai/old.md'])),
            # 範囲外のパスが1つでもあれば、その版の一覧は使わない
            '正しい manifest.json でない ': ((200, _json(outside).encode()), None, []),
        }
        for reason, (response, copy, expected) in cases.items():
            with self.subTest(reason):
                web = FakeSite()
                web.responses[MANIFEST] = response
                previous, known, text = self.fetch(web, copy)
                self.assertIsNone(previous)
                self.assertEqual(expected, known)
                self.assertIn('比較不能', text)
                self.assertIn(reason.strip(), text)
                self.assertEqual({MANIFEST}, set(web.requests))
                # 比較不能でも作れる。全件の追加・削除とは扱わない
                _, report = self.generate('--baseline', self.previous)
                report = json.loads(report.read_bytes())
                self.assertEqual(('unavailable', 'missing', None),
                                 (report['baseline'], report['baseline_reason'], report['pages']))

    def test_retry(self):
        web = FakeSite()
        web.responses[MANIFEST] = (503, b'')
        web.after_wait = {MANIFEST: (200, self.files[MANIFEST])}
        self.assertIsNotNone(self.fetch(web, self.files[MANIFEST])[0])

    def test_failed_delivery_is_not_a_baseline(self):
        """A を確認 → B の配信の確認に失敗 → C では比較不能 → C を確認できたら、D は C と比べる"""
        first = self.files
        self.write_day1('A のあとの変更')
        second_out, _ = self.generate()
        second = cli.read_output(second_out)
        previous, known, _ = self.fetch(FakeSite(second), first[MANIFEST])
        self.assertIsNone(previous)
        self.assertEqual(sorted(set(first) - {MANIFEST}), known)
        previous, _, _ = self.fetch(FakeSite(second), second[MANIFEST])
        self.assertEqual(second[MANIFEST], previous)
        self.write_day1('B のあとの変更')
        _, report = self.generate('--baseline', self.previous)
        self.assertEqual(['alpha/day1'], json.loads(report.read_bytes())['pages']['changed'])

    def write_day1(self, text):
        write(self.site, 'alpha/day1.html', f'<article id="article">{DAY1.replace("前書き", text)}</article>')


class PlaceTest(PublishCase):
    def place(self, code=0):
        return self.call('place', '--site', self.site, '--out', self.out, '--report', self.report, code=code)

    def setUp(self):
        super().setUp()
        self.out, self.report = self.generate()
        self.before = cli.read_output(self.site)

    def test_only_adds_verified_files(self):
        text = self.place()
        self.assertEqual({**self.before, **self.files}, cli.read_output(self.site))
        self.assertIn(COMMIT, text)
        self.assertEqual(text.strip(), (self.work / 'summary.md').read_text(encoding='utf-8').strip())

    def test_stops_without_changes(self):
        def changed():
            write(self.out, 'alpha/ai/day1.md', '書き換え')

        def extra():
            write(self.out, 'memo.txt', '余分')

        def missing():
            (self.out / 'alpha/llms.txt').unlink()

        for change in (changed, extra, missing):
            with self.subTest(change.__name__):
                self.out, self.report = self.generate()
                change()
                self.place(code=3)
                self.assertEqual(self.before, cli.read_output(self.site))

    def test_collision(self):
        write(self.site, 'llms.txt', '元のファイル')
        self.place(code=3)
        self.assertEqual({**self.before, 'llms.txt': '元のファイル'.encode()}, cli.read_output(self.site))

    def test_symlink(self):
        target = self.repo.parent / 'target'
        target.mkdir()
        try:
            (self.site / 'ai').symlink_to(target)
        except OSError:
            self.skipTest('シンボリックリンクを作れない環境')
        self.place(code=3)
        self.assertEqual([], list(target.iterdir()))


class CheckTest(PublishCase):
    OLD = 'alpha/ai/old.md'

    def setUp(self):
        super().setUp()
        self.workflows({'alpha': None, 'beta': '${{ false }}'})
        write(self.repo, 'beta/_data/curriculum.yml', 'phases: []\n')
        (self.work / 'manifest.json').write_bytes(self.files[MANIFEST])
        write(self.work, 'known.json', json.dumps([self.OLD, 'alpha/llms.txt', '../outside']))
        self.web = FakeSite(self.files)

    def check(self, code=0, commit=COMMIT, withdrawn=False):
        mode = ['--withdrawn'] if withdrawn else ['--manifest', self.work / 'manifest.json']
        return self.call('check', '--repo', self.repo, '--known', self.work / 'known.json',
                         '--source-commit', commit, *mode, web=self.web, code=code)

    def test_everything_is_checked_once(self):
        self.check()
        self.assertEqual(sorted([*self.files, '', 'alpha/', self.OLD, 'beta/', 'beta/llms.txt', 'beta/ai/course.json',
                                 'beta/ai/chunks.jsonl']), sorted(self.web.requests))

    def test_wrong_responses(self):
        cases = {
            MANIFEST: (200, self.files[MANIFEST] + b' '),   # ビルドしたものと、1バイトでも違う
            'alpha/ai/day1.md': (200, b'old'),
            'alpha/llms.txt': (404, b''),
            'ai/catalog.json': (301, b''),
            'alpha/': (404, b''),
            '': (0, b''),
            self.OLD: (200, b'old'),
            'beta/': (200, b'<html>'),
            'beta/ai/course.json': (200, b'{}'),
        }
        for path, response in cases.items():
            with self.subTest(path):
                self.web = FakeSite(self.files)
                self.web.responses[path] = response
                text = self.check(code=3)
                self.assertIn(f'：/{path}\n', text)
                self.assertIn('1 件', text)
                self.assertEqual(publish.CHECK_ROUNDS, self.web.requests.count(path))

    def test_slow_delivery(self):
        self.web.responses.update({MANIFEST: (200, b'old'), self.OLD: (200, b'old')})
        self.web.after_wait = {MANIFEST: (200, self.files[MANIFEST]), self.OLD: (404, b'')}
        self.check()
        self.assertEqual(1, self.web.requests.count('alpha/llms.txt'))      # 合ったものは確かめ直さない

    def test_other_commit(self):
        self.check(code=3, commit='f' * 40)
        self.assertEqual([], self.web.requests)

    def test_withdrawn(self):
        self.assertIn(f'：/{MANIFEST}\n', self.check(code=3, withdrawn=True))
        self.web = FakeSite()
        self.check(withdrawn=True)
        self.assertLessEqual({'llms.txt', 'ai/catalog.json', MANIFEST, 'alpha/llms.txt', 'alpha/ai/course.json',
                              'alpha/ai/chunks.jsonl', self.OLD, 'alpha/'}, set(self.web.requests))


class HttpTest(unittest.TestCase):
    """転送に従わないことなどを、手元のサーバーで確かめる。"""

    def setUp(self):
        requests = self.requests = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)
                status = {'/ok': 200, '/move': 302}.get(self.path, 404)
                self.send_response(status)
                if status == 302:
                    self.send_header('Location', '/ok')
                self.end_headers()
                self.wfile.write(b'body')

            def log_message(self, *args):
                pass

        self.server = http.server.HTTPServer(('127.0.0.1', 0), Handler)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def test_responses(self):
        self.assertEqual((200, b'body'), publish.open_url(f'{self.base}/ok'))
        self.assertEqual((404, b''), publish.open_url(f'{self.base}/none'))
        self.requests.clear()
        self.assertEqual((302, b''), publish.open_url(f'{self.base}/move'))
        self.assertEqual(['/move'], self.requests)

    def test_no_connection(self):
        with mock.patch.object(publish.OPENER, 'open', side_effect=TimeoutError):
            self.assertEqual((0, b''), publish.open_url(self.base))

    def test_origin_is_fixed(self):
        with mock.patch.object(publish, 'open_url', return_value=(200, b'')) as opened:
            publish.get('//example.com/日本語')
        self.assertRegex(opened.call_args[0][0],
                         r'^https://kj-saito-com\.github\.io///example\.com/%E6[%0-9A-F]+\?check=[0-9a-f]{16}$')


class WorkflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = yaml.safe_load((REPO / PRODUCTION_WORKFLOW).read_text(encoding='utf-8'))
        cls.build, cls.deploy = (cls.workflow['jobs'][name]['steps'] for name in ('build', 'deploy'))

    def position(self, steps, text):
        """uses か run に text がある、ただ1つの手順の番号"""
        found = [number for number, step in enumerate(steps) if text in step.get('uses', '') + step.get('run', '')]
        self.assertEqual(1, len(found), text)
        return found[0]

    def assert_order(self, steps, *texts):
        positions = [self.position(steps, text) for text in texts]
        self.assertEqual(sorted(positions), positions)

    def test_courses_are_read_by_both_tools(self):
        builds = read_builds(REPO, PRODUCTION_WORKFLOW)
        self.assertEqual({**dict.fromkeys(BASELINE, True), **dict.fromkeys(STOPPED_BASELINE, False)}, builds)
        self.assertEqual([('', ''), *((name, name) for name in builds)], preview.read_builds())

    def test_manual_run_does_not_deploy_by_default(self):
        # YAML 1.1 では、on が true と読まれる
        inputs = self.workflow[True]['workflow_dispatch']['inputs']
        self.assertEqual({'force_full': False, 'deploy': False}, {name: item['default'] for name, item in inputs.items()})
        condition = "github.ref == 'refs/heads/main' && (github.event_name == 'push' || inputs.deploy)"
        self.assertIn(condition, self.workflow['jobs']['deploy']['if'])
        self.assertIn(condition, self.workflow['concurrency']['group'])
        self.assertNotIn('if', self.workflow['jobs']['build'])
        self.assertIn('refs/heads/main', self.build[0]['run'])

    def test_only_verified_output_is_uploaded(self):
        last_course = max(n for n, step in enumerate(self.build) if 'jekyll-build-pages@' in step.get('uses', ''))
        self.assertLess(last_course, self.position(self.build, 'publish fetch'))
        self.assert_order(self.build, 'publish fetch', 'script.ai_content build', 'script.ai_content verify',
                          'publish place', 'upload-artifact@', 'upload-pages-artifact@')
        self.assertFalse([step for step in self.build + self.deploy if 'continue-on-error' in step])
        # 失敗したあとにも動く条件を使わない
        for step in self.build + self.deploy:
            self.assertIsNone(re.search(r'always\(|failure\(|cancelled\(', str(step.get('if', ''))))

    def test_copy_is_saved_only_after_check(self):
        self.assert_order(self.deploy, 'git ls-remote', 'download-artifact@', 'deploy-pages@', 'publish check',
                          'cache/save@', 'upload-artifact@')

    def test_caches(self):
        def options(steps, action):
            return [step['with'] for step in steps if step.get('uses', '').startswith(f'actions/cache/{action}@')]

        copy, pages = options(self.build, 'restore')
        for restored, saved in ((copy, options(self.deploy, 'save')), (pages, options(self.build, 'save'))):
            self.assertEqual([{'path': restored['path'], 'key': restored['key']}], saved)
            self.assertTrue(restored['key'].startswith(restored['restore-keys']))
            self.assertIn('-main-', restored['restore-keys'])
            self.assertIn('github.run_attempt', restored['key'])
            self.assertTrue(restored['path'].startswith('${{ runner.temp }}/'))
        self.assertNotEqual(copy['path'], pages['path'])


if __name__ == '__main__':
    unittest.main()
