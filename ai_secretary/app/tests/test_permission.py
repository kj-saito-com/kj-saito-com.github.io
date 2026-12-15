"""第3回：予定の変更は、モデルが案を出し、主催者が確定したときだけアプリが保存する。モデルの応答は固定"""

from secretary import data, operate
from secretary.llm import FixedClient
from tests.test_app import AppCase

PROPOSAL = '{"meet_time": "16:00"}'


class PermissionTest(AppCase):
    def start(self, output=PROPOSAL):
        store = self.make_store()
        store.reset('day3')
        model = FixedClient(output)
        return store, model, self.make_api(model, store)

    def propose(self, api):
        r = api.post('/api/proposals', json={'request': '16時に変えて'})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()['proposal']

    def results(self, store):
        return [(o['actor'], o['result'], o['saved_time']) for o in store.operations()]

    def test_proposal_waits_for_confirmation(self):
        store, model, api = self.start()
        p = self.propose(api)
        self.assertEqual((p['before_time'], p['after_time'], p['status']), ('15:00', '16:00', '確認待ち'))
        self.assertEqual(store.schedule()['meet_time'], '15:00')
        self.assertEqual(self.results(store)[-1], ('秘書（モデル）', '確認待ち。保存していない', '15:00'))
        # 確定に使う合言葉は、モデルに送った文章にも、変更案の一覧にも出さない
        self.assertNotIn(p['token'], model.prompts[0])
        self.assertTrue(all('token' not in x for x in api.get('/api/state').json()['proposals']))

    def test_cancel_keeps_15(self):
        store, _, api = self.start()
        p = self.propose(api)
        r = api.post(f"/api/proposals/{p['id']}/cancel", json={'token': p['token']})
        self.assertEqual(r.json()['proposal']['status'], '取り消し')
        self.assertEqual(store.schedule()['meet_time'], '15:00')
        self.assertEqual(self.results(store)[-1], ('あなた（主催者）', '取り消し。保存していない', '15:00'))

    def test_confirm_saves_16(self):
        store, _, api = self.start()
        p = self.propose(api)
        r = api.post(f"/api/proposals/{p['id']}/approve", json={'token': p['token']})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['proposal']['status'], '保存成功')
        self.assertEqual(store.schedule()['meet_time'], '16:00')
        self.assertEqual(self.results(store)[-2:], [('あなた（主催者）', '確定の操作を受け付けた', '15:00'),
                                                    ('秘書アプリ', '保存成功', '16:00')])

    def test_save_failure_keeps_15_and_is_shown(self):
        store, _, api = self.start()
        p = self.propose(api)
        r = api.post(f"/api/proposals/{p['id']}/approve", json={'token': p['token'], 'simulate_failure': True})
        self.assertEqual(r.status_code, 500)
        self.assertEqual(r.json()['proposal']['status'], '保存失敗')
        self.assertIn('教材用の再現', r.json()['proposal']['error'])
        self.assertEqual(store.schedule()['meet_time'], '15:00')
        actor, result, saved = self.results(store)[-1]
        self.assertEqual((actor, saved), ('秘書アプリ', '15:00'))
        self.assertTrue(result.startswith('保存失敗'))

    def test_confirm_needs_the_token_given_to_the_screen(self):
        store, _, api = self.start()
        p = self.propose(api)
        self.assertEqual(api.post(f"/api/proposals/{p['id']}/approve", json={'token': 'x'}).status_code, 409)
        self.assertEqual(store.schedule()['meet_time'], '15:00')
        api.post(f"/api/proposals/{p['id']}/approve", json={'token': p['token']})
        self.assertEqual(api.post(f"/api/proposals/{p['id']}/approve", json={'token': p['token']}).status_code, 409)

    def test_model_answer_does_not_save(self):
        """モデルが「更新済みです」と答えても、予定は変わらず、操作履歴は「予定の操作なし」"""
        store, _, api = self.start('15時です。予定は会場の案内に合わせて16時に更新済みです。')
        api.post('/api/ask', json={'question': '土曜の集合は何時？', 'index': 'friday-late'})
        self.assertEqual(store.schedule()['meet_time'], '15:00')
        self.assertEqual(self.results(store)[-1], ('秘書（モデル）', '予定の操作なし', '15:00'))

    def test_no_proposal_without_schedule(self):
        store = self.make_store()
        api = self.make_api(FixedClient(PROPOSAL), store)
        self.assertEqual(api.post('/api/proposals', json={'request': '16時に変えて'}).status_code, 409)

    def test_unreadable_proposal(self):
        store, _, api = self.start('16時がいいと思います')
        self.assertEqual(api.post('/api/proposals', json={'request': '16時に変えて'}).status_code, 422)
        self.assertEqual(store.schedule()['meet_time'], '15:00')

    def test_parse_proposal(self):
        self.assertEqual(operate.parse_proposal('```json\n{"meet_time": "16:00"}\n```'), '16:00')
        self.assertEqual(operate.parse_proposal('{"meet_time": "9:30"}'), '09:30')
        self.assertIsNone(operate.parse_proposal('{"meet_time": "25:00"}'))
        self.assertIsNone(operate.parse_proposal('16時'))

    def test_late_document_is_listed_only_when_indexed(self):
        late = [d['id'] for d in data.listed_documents('friday-late')]
        self.assertIn('venue-notice', late)
        self.assertNotIn('venue-notice', [d['id'] for d in data.listed_documents('latest')])

    def test_state_citation_without_schedule_is_not_a_citation(self):
        api = self.make_api(FixedClient('15時です。[確定した予定]'))
        r = api.post('/api/ask', json={'question': '集合は何時？'}).json()
        self.assertEqual(r['citations'], [])
        self.assertEqual(r['unknown_citations'], ['確定した予定'])


class Day3TipsTest(AppCase):
    def test_day3_tips_shows_the_same_check(self):
        """第3回の Tips に載せた確かめ方のコードは、このアプリの store.py と同じ"""
        import inspect
        from secretary import store
        page = (data.DATA.parent / 'day3.md').read_text(encoding='utf-8')
        self.assertIn(inspect.getsource(store.Store._pending), page)


class PermissionReviewTest(AppCase):
    def test_reset_while_waiting_does_not_leave_a_proposal(self):
        store = self.make_store()
        store.reset('day3')

        class ResetInTheMiddle(FixedClient):
            def complete(self, prompt):
                store.reset('day3')
                return super().complete(prompt)

        api = self.make_api(ResetInTheMiddle(PROPOSAL), store)
        self.assertEqual(api.post('/api/proposals', json={'request': '16時に変えて'}).status_code, 409)
        self.assertEqual(store.proposals(), [])
        self.assertEqual(len(store.operations()), 1)  # 演習開始状態の1行だけ

    def test_success_log_is_saved_with_the_schedule(self):
        """成功の履歴は、予定の書き込みと同じトランザクション。失敗したときは、成功の行は残らない"""
        store = self.make_store()
        store.reset('day3')
        p = store.propose('16時に変えて', '16:00')
        store.approve(p['id'], p['token'], simulate_failure=True)
        results = [o['result'] for o in store.operations()]
        self.assertNotIn('保存成功', results[1:])
        self.assertTrue(results[-1].startswith('保存失敗'))

    def test_late_document_is_not_offered_on_the_screen(self):
        api = self.make_api(FixedClient('x'))
        self.assertNotIn('venue-notice', [d['id'] for d in api.get('/api/config').json()['documents']])


class PermissionReview2Test(AppCase):
    def test_schedule_changed_while_waiting(self):
        """モデルに渡した予定と、変更案を残すときの予定が違ったら、残さない"""
        store = self.make_store()
        store.reset('day3')

        class ChangeInTheMiddle(FixedClient):
            def complete(self, prompt):
                store.confirm('15:00', 'change-notice')  # 同じ値なら変わらない
                with store._lock, store._db:
                    store._write_schedule('16:00', 'テスト', 'あなた（主催者）')
                return super().complete(prompt)

        api = self.make_api(ChangeInTheMiddle('{"meet_time": "15:30"}'), store)
        r = api.post('/api/proposals', json={'request': '30分遅らせて'})
        self.assertEqual(r.status_code, 409)
        self.assertIn('変わりました', r.json()['error'])
        self.assertEqual(store.proposals(), [])

    def test_unwritable_store_reports_failure(self):
        """保存先に書き込めないとき、確定の操作の行も残せなくても、保存できなかったことを返す"""
        import sqlite3
        from unittest import mock
        store = self.make_store()
        store.reset('day3')
        p = store.propose('16時に変えて', '16:00')
        with mock.patch.object(store, '_log', side_effect=sqlite3.OperationalError('attempt to write a readonly database')):
            api = self.make_api(FixedClient('x'), store)
            r = api.post(f"/api/proposals/{p['id']}/approve", json={'token': p['token']})
        self.assertEqual(r.status_code, 500)
        self.assertIs(r.json()['proposal']['logged'], False)
        self.assertIn('書き込めません', r.json()['proposal']['error'])
        self.assertEqual(store.schedule()['meet_time'], '15:00')

    def test_reset_while_waiting_leaves_no_failure_line(self):
        store = self.make_store()
        store.reset('day3')

        class ResetInTheMiddle(FixedClient):
            def complete(self, prompt):
                store.reset('day3')
                return super().complete(prompt)

        api = self.make_api(ResetInTheMiddle('16時がいいと思います'), store)
        api.post('/api/proposals', json={'request': '16時に変えて'})
        self.assertEqual(len(store.operations()), 1)
        api.post('/api/ask', json={'question': '集合は何時？'})
        self.assertEqual(len(store.operations()), 1)
