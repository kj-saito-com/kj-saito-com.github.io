"""第4回：同じ頼みごとでも、始まりの状態（確定した予定）で、処理と止まる所が変わることを確かめる。モデルの応答は固定"""

import yaml

from secretary import data, orchestrate
from secretary.llm import FixedClient
from tests.test_app import AppCase

REQUEST = '土曜の集合が15時で確定しているなら、16時に変えて'
READ = '{"condition_time": "15:00", "new_time": "16:00"}'
RUNS = yaml.safe_load((data.DATA / 'runs.yml').read_text(encoding='utf-8'))


class OrchestrateTest(AppCase):
    def run_from(self, start, output=READ):
        store = self.make_store()
        store.reset(start)
        api = self.make_api(FixedClient(output), store)
        r = api.post('/api/requests', json={'request': REQUEST})
        return store, r.json()['run']

    def test_15_makes_a_proposal_and_waits(self):
        store, run = self.run_from('day4-15')
        self.assertEqual(run['proposal']['status'], '確認待ち')
        self.assertEqual(store.schedule()['meet_time'], '15:00')
        self.assertEqual(run['steps'][-1]['actor'], '人（主催者）')
        self.assertIn('確認', run['stop_reason'])

    def test_unregistered_searches_and_stops(self):
        store, run = self.run_from('day4-none')
        self.assertIsNone(run['proposal'])
        self.assertIsNone(store.schedule())
        self.assertEqual([d['id'] for d in run['found']], ['change-notice', 'aoi'])
        self.assertIn('未登録', run['stop_reason'])
        self.assertEqual(store.proposals(), [])

    def test_other_time_stops_on_condition(self):
        store, run = self.run_from('day4-16')
        self.assertIsNone(run['proposal'])
        self.assertEqual(store.schedule()['meet_time'], '16:00')
        self.assertIn('条件', run['stop_reason'])
        self.assertEqual(store.operations()[-1]['result'], '止まった：条件（15:00）と違う。保存していない')

    def test_unreadable_request_stops(self):
        store, run = self.run_from('day4-15', '16時にしたいようです')
        self.assertIsNone(run['proposal'])
        self.assertEqual(store.schedule()['meet_time'], '15:00')

    def test_parse_request(self):
        self.assertEqual(orchestrate.parse_request(READ), ('15:00', '16:00'))
        self.assertEqual(orchestrate.parse_request('{"condition_time": null, "new_time": "16:00"}'), (None, '16:00'))
        self.assertIsNone(orchestrate.parse_request('{"condition_time": "3時", "new_time": "16:00"}'))

    def test_public_runs_match_local(self):
        """公開版の実行記録（_data/runs.yml）の段階は、ローカル版の処理と同じ"""
        for rid, r in RUNS.items():
            with self.subTest(rid):
                _, run = self.run_from(r['start'], r['output'])
                self.assertEqual(run['request'], r['request'])
                self.assertEqual([[s['actor'], s['what'], s['value'], s['decision']] for s in run['steps']],
                                 [[s['actor'], s['what'], s['value'], s['decision']] for s in r['steps']])
                self.assertEqual(run['stop_reason'], r['stop_reason'])


class Day4TipsTest(AppCase):
    def test_day4_tips_lines_are_in_the_app(self):
        """第4回の Tips に載せたコードの行（... を除く）は、orchestrate.py に同じ順で出てくる"""
        import inspect
        import re as re_
        page = (data.DATA.parent / 'day4.md').read_text(encoding='utf-8')
        block = re_.search(r'### 短いコード：確定した予定で分かれる所.*?```python\n(.*?)```', page, re_.S).group(1)
        source = inspect.getsource(orchestrate.run_request)
        pos = 0
        for line in block.splitlines():
            if not line.strip() or line.strip().startswith('...'):
                continue
            found = source.find(line + '\n', pos)
            self.assertNotEqual(found, -1, line)
            pos = found + len(line)


class OrchestrateReviewTest(AppCase):
    def test_missing_condition_field_is_unreadable(self):
        self.assertIsNone(orchestrate.parse_request('{"new_time": "16:00"}'))

    def test_reset_while_waiting_stops(self):
        store = self.make_store()
        store.reset('day4-15')

        class ResetInTheMiddle(FixedClient):
            def complete(self, prompt):
                store.reset('day4-none')
                return super().complete(prompt)

        api = self.make_api(ResetInTheMiddle(READ), store)
        r = api.post('/api/requests', json={'request': REQUEST})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(len(store.operations()), 0)

    def test_proposal_in_day4_is_made_by_the_app(self):
        store = self.make_store()
        store.reset('day4-15')
        self.make_api(FixedClient(READ), store).post('/api/requests', json={'request': REQUEST})
        actors = [o['actor'] for o in store.operations()]
        self.assertNotIn('秘書（モデル）', actors)
        self.assertIn('変更案を作る', store.operations()[-2]['action'])

    def test_model_error_is_logged_with_the_right_reason(self):
        from secretary.llm import ModelError
        store = self.make_store()
        store.reset('day4-15')
        r = self.make_api(FixedClient(ModelError('x', reached=None)), store).post('/api/requests', json={'request': REQUEST}).json()
        self.assertIn('答えを受け取れなかった', r['run']['stop_reason'])
        self.assertIn('止まった', store.operations()[-1]['result'])
        r = self.make_api(FixedClient(ModelError('x', reached=False)), store).post('/api/requests', json={'request': REQUEST}).json()
        self.assertIn('つながらない', r['run']['stop_reason'])

    def test_unregistered_reason_without_condition_or_documents(self):
        store = self.make_store()
        run = self.make_api(FixedClient('{"condition_time": null, "new_time": "16:00"}'), store).post(
            '/api/requests', json={'request': 'xyz'}).json()['run']
        self.assertNotIn('条件（', run['stop_reason'])
        self.assertIn('見つかりませんでした', run['stop_reason'])


class OrchestrateReview2Test(AppCase):
    def test_reset_while_waiting_stops_even_if_unreadable(self):
        from secretary.llm import ModelError
        for output in ('読めない答え', ModelError('x')):
            store = self.make_store(f'r{id(output)}.db')
            store.reset('day4-15')

            class ResetInTheMiddle(FixedClient):
                def complete(self, prompt):
                    store.reset('day4-none')
                    return super().complete(prompt)

            r = self.make_api(ResetInTheMiddle(output), store).post('/api/requests', json={'request': REQUEST})
            self.assertEqual(r.status_code, 409)
            self.assertEqual(store.records(), [])

    def test_no_condition_is_not_same_condition(self):
        store = self.make_store()
        store.reset('day4-15')
        run = self.make_api(FixedClient('{"condition_time": null, "new_time": "16:00"}'), store).post(
            '/api/requests', json={'request': '16時に変えて'}).json()['run']
        self.assertEqual(run['steps'][0]['value'], '条件：なし／変更後：16:00')
        self.assertEqual(run['steps'][1]['decision'], '分かれる：条件なし')

    def test_runs_are_kept_as_records_without_token(self):
        store = self.make_store()
        store.reset('day4-15')
        api = self.make_api(FixedClient(READ), store)
        api.post('/api/requests', json={'request': REQUEST})
        records = api.get('/api/records').json()
        self.assertEqual(records[0]['kind'], 'request')
        self.assertEqual(records[0]['steps'][1]['value'], '集合 15:00')
        self.assertNotIn('token', records[0]['proposal'])
