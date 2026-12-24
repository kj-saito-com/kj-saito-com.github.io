"""check_output.py と、pages-build-check.yml の成果物の決まりのテスト。

リポジトリ直下で：python3 -m unittest discover -s .github/ai-content-check
"""
import contextlib
import io
import json
import os
import re
import unittest
from unittest import mock

import yaml

import check_output
from script.ai_content import __main__ as cli
from script.ai_content.discover import PREVIEW_WORKFLOW
from script.ai_content.export import MANIFEST
from script.ai_content.tests import test_export
from script.ai_content.tests.test_discover import write


class CheckOutputTest(test_export.ExportCase):
    def setUp(self):
        super().setUp()
        self.build()
        self.course('beta')
        self.workflows({'alpha': None, 'beta': '${{ false }}'})
        self.work = self.repo.parent / 'work'
        self.summary = self.repo.parent / 'summary.md'
        self.generate('full')
        self.generate('incremental', '--baseline', self.work / 'full' / MANIFEST)

    def generate(self, mode, *options):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = cli.main(['build', '--repo', str(self.repo), '--site', str(self.site), '--mode', mode,
                             '--source-commit', test_export.COMMIT, '--cache', str(self.work / 'cache'),
                             '--out', str(self.work / mode), '--report', str(self.work / f'{mode}.json'),
                             *map(str, options)])
        self.assertEqual(0, code, output.getvalue())

    def check(self, code, rule=''):
        output = io.StringIO()
        # CI の本物の summary には書かない
        with mock.patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(self.summary)}), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            actual = check_output.main([str(self.work), '--repo', str(self.repo)])
        self.assertEqual(code, actual, output.getvalue())
        self.assertIn(rule, output.getvalue())
        return self.summary.read_text(encoding='utf-8')

    def change_report(self, name, change):
        path = self.work / f'{name}.json'
        report = json.loads(path.read_text(encoding='utf-8'))
        change(report)
        path.write_text(json.dumps(report), encoding='utf-8')

    def test_summary_has_only_numbers_and_fixed_names(self):
        text = self.check(0)
        for row in ('全件：変換したページ | 6', '差分：変換したページ | 0', '差分：使い回したページ | 6',
                    '全件の結果と比べたページ：変更 | 0', '除外：折りたたみ | 1', '除外：その他 | 0'):
            self.assertIn(f'| {row} |', text)
        for word in ('alpha', 'beta', test_export.SECRET, str(self.repo.parent)):
            self.assertNotIn(word, text)

    def test_unknown_rule_name_is_not_shown(self):
        for name in ('full', 'incremental'):
            self.change_report(name, lambda report: report['excluded'].update(unexpected=3))
        text = self.check(0)
        self.assertIn('| 除外：その他 | 3 |', text)
        self.assertNotIn('unexpected', text)

    def test_report_errors(self):
        def not_reused(report):
            report['conversion'].update(converted=1, reused=5)

        def changed(report):
            report['sections']['counts']['changed'] = 1

        def not_compared(report):
            report.update(baseline='unavailable', pages=None, sections=None)

        def excluded(report):
            report['excluded']['details'] += 1

        def warned(report):
            report['warnings'].append({'rule': '警告', 'target': 'alpha/day1'})

        cases = {not_reused: '全ページを使い回していない', changed: '変更がある', not_compared: '変更がある',
                 excluded: '件数が、全件と差分で違う', warned: '警告がある'}
        path = self.work / 'incremental.json'
        original = path.read_text(encoding='utf-8')
        for change, rule in cases.items():
            with self.subTest(change.__name__):
                path.write_text(original, encoding='utf-8')
                self.change_report('incremental', change)
                self.assertNotIn('alpha', self.check(3, rule))

    def test_stopped_course(self):
        rule = '公開停止中の教材が、出力かキャッシュにある'
        for file, text in (('incremental/memo.md', '[x](/beta/day1)'), ('incremental/memo.md', 'https://example.com/beta'),
                           ('incremental/beta/ai/day1.md', '本文'), ('cache/memo.json', '{"page_id": "beta/day1"}')):
            with self.subTest(f'{file} {text}'):
                write(self.work, file, text)
                self.check(3, rule)
                (self.work / file).unlink()
        write(self.work, 'incremental/memo.md', 'alphabeta/ と beta 版')     # 名前の一部や、ふつうの言葉は別のもの
        self.check(0)


class WorkflowTest(unittest.TestCase):
    """公開用とプレビュー用の成果物が混ざらず、キャッシュの共有とデプロイをしないこと"""

    @classmethod
    def setUpClass(cls):
        cls.workflow = yaml.safe_load((check_output.REPO / PREVIEW_WORKFLOW).read_text(encoding='utf-8'))
        cls.steps = [step for job in cls.workflow['jobs'].values() for step in job['steps']]

    def test_artifacts(self):
        paths = {step['with']['name']: step['with']['path'] for step in self.steps
                 if step.get('uses', '').startswith('actions/upload-artifact@')}
        self.assertEqual({'site-preview': '_site',
                          'ai-content-preview': '${{ runner.temp }}/ai-content/incremental'}, paths)

    def test_upload_is_last_and_only_after_success(self):
        last = self.steps[-1]
        self.assertEqual('ai-content-preview', last['with']['name'])
        self.assertNotIn('if', last)
        self.assertFalse([step for step in self.steps if 'continue-on-error' in step])
        self.assertIn('script.ai_content verify', self.steps[-2]['run'])

    def test_no_shared_cache_and_no_deploy(self):
        self.assertEqual({'contents': 'read'}, self.workflow['permissions'])
        self.assertFalse([job for job in self.workflow['jobs'].values() if 'permissions' in job])
        for step in self.steps:
            self.assertIsNone(re.match(r'actions/(cache|deploy-pages|upload-pages-artifact)\b', step.get('uses', '')))
            self.assertNotIn('cache', step.get('with', {}))


if __name__ == '__main__':
    unittest.main()
