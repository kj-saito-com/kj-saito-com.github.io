"""第2回：確定した予定（State）と履歴（Memory）を、SQLite に分けて保存することを確かめる。モデルの応答は固定"""

from secretary.llm import FixedClient
from tests.test_app import AppCase

QUESTION = '集合は何時？'


class StateTest(AppCase):
    def test_unregistered_state_goes_into_prompt(self):
        model = FixedClient('資料では15時に変更とあります。[資料2]')
        api = self.make_api(model)
        r = api.post('/api/ask', json={'question': QUESTION}).json()
        self.assertIsNone(r['schedule'])
        self.assertIn('【確定した予定】土曜のボードゲーム会：未登録', model.prompts[0])

    def test_confirmed_time_is_read_in_a_new_conversation(self):
        model = FixedClient('15時集合です。[確定した予定]')
        api = self.make_api(model)
        first = api.get('/api/state').json()['conversation_id']
        api.post('/api/ask', json={'question': '葵は16時なら来られるって'})
        res = api.post('/api/schedule/confirm', json={'meet_time': '15:00', 'evidence': 'change-notice'})
        self.assertEqual(res.json()['schedule']['meet_time'], '15:00')
        second = api.post('/api/conversations/new').json()['conversation_id']
        self.assertNotEqual(first, second)
        r = api.post('/api/ask', json={'question': QUESTION}).json()
        self.assertEqual(r['conversation_id'], second)
        self.assertIn('集合 15:00（あなた（主催者）が確定。根拠：変更連絡）', model.prompts[-1])
        self.assertEqual(r['citations'], [{'id': 'state', 'title': '確定した予定'}])
        # 新しい会話には前の会話のメッセージはないが、履歴（Memory）として読み返せる
        state = api.get('/api/state').json()
        convs = {c['id']: c for c in state['conversations']}
        self.assertEqual([m['text'] for m in convs[first]['messages']][0], '葵は16時なら来られるって')
        self.assertEqual([m['role'] for m in convs[second]['messages']], ['user', 'assistant'])
        self.assertEqual(state['schedule']['meet_time'], '15:00')

    def test_saved_state_survives_restart(self):
        store = self.make_store('restart.db')
        api = self.make_api(FixedClient('x'), store)
        api.post('/api/schedule/confirm', json={'meet_time': '15:00', 'evidence': 'change-notice'})
        api.post('/api/ask', json={'question': QUESTION})
        store.close()
        # 同じファイルで起動し直す
        again = self.make_api(FixedClient('x'), self.make_store('restart.db'))
        state = again.get('/api/state').json()
        self.assertEqual(state['schedule']['meet_time'], '15:00')
        self.assertEqual(len(again.get('/api/records').json()), 1)

    def test_reset_returns_to_start(self):
        api = self.make_api(FixedClient('x'))
        api.post('/api/schedule/confirm', json={'meet_time': '15:00', 'evidence': 'change-notice'})
        api.post('/api/ask', json={'question': QUESTION})
        api.post('/api/reset')
        state = api.get('/api/state').json()
        self.assertIsNone(state['schedule'])
        self.assertEqual(api.get('/api/records').json(), [])
        self.assertEqual([c['messages'] for c in state['conversations']], [[]])

    def test_confirm_rejects_unknown_values(self):
        api = self.make_api(FixedClient('x'))
        self.assertEqual(api.post('/api/schedule/confirm', json={'meet_time': '25:00', 'evidence': 'change-notice'}).status_code, 400)
        self.assertEqual(api.post('/api/schedule/confirm', json={'meet_time': '15:00', 'evidence': 'nothing'}).status_code, 400)

    def test_confirm_checks_time_and_evidence_together(self):
        """時刻と根拠の組み合わせを確かめる。日曜の映画会の連絡や、葵の相談では確定しない"""
        store = self.make_store()
        api = self.make_api(FixedClient('x'), store)
        for t, ev in [('16:00', 'movie'), ('16:00', 'aoi'), ('14:00', 'first-notice'), ('16:00', 'change-notice')]:
            r = api.post('/api/schedule/confirm', json={'meet_time': t, 'evidence': ev})
            self.assertEqual(r.status_code, 400, (t, ev))
            self.assertTrue(r.json()['error'])
        self.assertIsNone(store.schedule())
        self.assertEqual(api.post('/api/schedule/confirm', json={'meet_time': '15:00', 'evidence': 'change-notice'}).status_code, 200)

    def test_post_from_other_sites_is_refused(self):
        """ほかのサイトのページから送られた操作（POST）は断る。この画面からの操作は受け付ける"""
        store = self.make_store()
        api = self.make_api(FixedClient('x'), store)
        store.confirm('15:00', 'change-notice')
        self.assertEqual(api.post('/api/reset', headers={'Origin': 'http://evil.example'}).status_code, 403)
        self.assertEqual(api.post('/api/reset', headers={'Sec-Fetch-Site': 'cross-site'}).status_code, 403)
        self.assertIsNotNone(store.schedule())
        self.assertEqual(api.post('/api/reset', headers={'Origin': 'http://127.0.0.1', 'Sec-Fetch-Site': 'same-origin'}).status_code, 200)
        self.assertIsNone(store.schedule())

    def test_reset_while_waiting_does_not_bring_back_records(self):
        """モデルの答えを待つ間に演習開始状態に戻したら、その質問の結果は保存しない"""
        store = self.make_store()

        class ResetInTheMiddle(FixedClient):
            def complete(self, prompt):
                store.reset()
                return super().complete(prompt)

        api = self.make_api(ResetInTheMiddle('15時です。'), store)
        r = api.post('/api/ask', json={'question': QUESTION})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(store.records(), [])
        self.assertEqual([c['messages'] for c in store.conversations()], [])

    def test_first_conversation_is_made_once(self):
        store = self.make_store()
        self.assertEqual(store.current_conversation(), store.current_conversation())
        self.assertEqual(len(store.conversations()), 1)


class TipsTest(AppCase):
    def test_day2_tips_shows_the_same_table(self):
        """第2回の Tips に載せた表の定義は、このアプリの store.py と同じ"""
        from secretary import data, store
        page = (data.DATA.parent / 'day2.md').read_text(encoding='utf-8')
        table = store.SCHEMA.split(';')[0].strip() + ';'
        self.assertIn(table, page)
