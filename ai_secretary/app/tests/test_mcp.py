"""MCP の回：別の経路（MCP）からも、秘書アプリと同じ予定が読めること。ツールは読み取り専用の1つだけであること"""

import hashlib
import sys
from pathlib import Path

from tests.test_app import AppCase

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mcp_check  # noqa: E402
import mcp_server  # noqa: E402


class McpTest(AppCase):
    def call(self, store):
        store.close()  # 秘書アプリの接続を閉じてから、別のプロセスで読む（Windows でもファイルを開けるように）
        return dict((s['method'], r) for s, r in mcp_check.exchange(store.path) if r)

    def test_tool_list_is_read_only(self):
        store = self.make_store()
        replies = self.call(store)
        tools = replies['tools/list']['result']['tools']
        self.assertEqual([t['name'] for t in tools], ['get_schedule'])
        self.assertIs(tools[0]['annotations']['readOnlyHint'], True)
        self.assertEqual(replies['initialize']['result']['capabilities'], {'tools': {'listChanged': False}})

    def test_reads_the_same_schedule_as_the_app(self):
        store = self.make_store()
        store.reset('day3')
        expected = store.schedule()
        before = hashlib.sha256(Path(store.path).read_bytes()).hexdigest()
        result = self.call(store)['tools/call']['result']
        self.assertFalse(result['isError'])
        s = result['structuredContent']
        self.assertEqual((s['status'], s['meet_time'], s['confirmed_by']), ('確定済み', expected['meet_time'], expected['confirmed_by']))
        self.assertIn('集合 15:00', result['content'][0]['text'])
        self.assertEqual(hashlib.sha256(Path(store.path).read_bytes()).hexdigest(), before)  # 読んだだけで、変わっていない

    def test_unregistered(self):
        store = self.make_store()
        s = self.call(store)['tools/call']['result']['structuredContent']
        self.assertEqual((s['status'], s['meet_time']), ('未登録', None))

    def test_cannot_write_through_the_server_connection(self):
        """サーバーは、保存先を読み取り専用で開く。同じ開き方では書き込めない"""
        import sqlite3
        store = self.make_store()
        store.close()
        db = sqlite3.connect(f'{Path(store.path).resolve().as_uri()}?mode=ro', uri=True)
        self.addCleanup(db.close)
        with self.assertRaises(sqlite3.OperationalError):
            db.execute("DELETE FROM schedule")

    def test_unknown_tool_and_method(self):
        self.assertEqual(mcp_server.handle({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                                            'params': {'name': 'set_schedule', 'arguments': {}}}, 'x')['error']['code'], -32602)
        self.assertEqual(mcp_server.handle({'jsonrpc': '2.0', 'id': 1, 'method': 'resources/list'}, 'x')['error']['code'], -32601)
        self.assertIsNone(mcp_server.handle({'jsonrpc': '2.0', 'method': 'notifications/initialized'}, 'x'))

    def test_missing_db_is_a_tool_error(self):
        result = mcp_server.handle({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                                    'params': {'name': 'get_schedule', 'arguments': {}}}, '/nonexistent/x.db')['result']
        self.assertTrue(result['isError'])


class McpPageTest(AppCase):
    def test_page_exchange_matches_the_server(self):
        """公開版のやりとり（_data/mcp.yml）は、ローカル版のサーバーと同じ（確定した日時だけ、話の時刻に置き換えてある）"""
        import json
        import re
        import yaml
        from secretary import data
        page = yaml.safe_load((data.DATA / 'mcp.yml').read_text(encoding='utf-8'))['steps']
        store = self.make_store()
        store.reset('day3')
        store.close()
        live = mcp_check.exchange(store.path)
        self.assertEqual(len(page), len(live))
        for p, (sent, got) in zip(page, live):
            self.assertEqual(json.loads(p['sent']), sent)
            if got is None:
                self.assertNotIn('reply', p)
                continue
            text = re.sub(r'20\d\d-\d\d-\d\d \d\d:\d\d:\d\d', '金曜 21:35', json.dumps(got, ensure_ascii=False))
            self.assertEqual(json.loads(p['reply']), json.loads(text))


class McpTipsTest(AppCase):
    def test_mcp_tips_shows_the_same_code(self):
        import inspect
        from secretary import data
        page = (data.DATA.parent / 'mcp.md').read_text(encoding='utf-8')
        line = "    db = sqlite3.connect(f'{path.as_uri()}?mode=ro', uri=True)\n"
        self.assertIn(line, page)
        self.assertIn(line, inspect.getsource(mcp_server.read_schedule))


class McpReviewTest(AppCase):
    def test_wrong_argument_types_are_errors(self):
        for params in ([], {'name': 'get_schedule', 'arguments': []}, {'name': 'get_schedule', 'arguments': 'x'}):
            r = mcp_server.handle({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': params}, 'x')
            self.assertEqual(r['error']['code'], -32602, params)

    def test_run_record_is_not_saved_after_reset(self):
        from unittest import mock
        from secretary.llm import FixedClient
        store = self.make_store()
        store.reset('day4-15')
        api = self.make_api(FixedClient('{"condition_time": "15:00", "new_time": "16:00"}'), store)
        real = store.add_record_if

        def reset_then_add(generation, record, conversation_id=None):
            store.reset('day4-15')
            return real(generation, record, conversation_id)

        with mock.patch.object(store, 'add_record_if', reset_then_add):
            r = api.post('/api/requests', json={'request': '土曜の集合が15時で確定しているなら、16時に変えて'})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(store.records(), [])


class McpReview2Test(AppCase):
    def test_initialize_with_wrong_params_is_error(self):
        for params in ([1], 'x', 3):
            r = mcp_server.handle({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': params}, 'x')
            self.assertEqual(r['error']['code'], -32602, params)

    def test_reset_right_after_entry_keeps_nothing(self):
        from unittest import mock
        from secretary.llm import FixedClient
        from secretary import orchestrate
        store = self.make_store()
        store.reset('day4-15')
        api = self.make_api(FixedClient('{"condition_time": "15:00", "new_time": "16:00"}'), store)
        real = orchestrate.run_request

        def reset_first(*a, **k):
            store.reset('day4-15')  # 入口で世代を取ったあと、処理が世代を見る前に戻す
            return real(*a, **k)

        with mock.patch.object(orchestrate, 'run_request', reset_first):
            r = api.post('/api/requests', json={'request': '土曜の集合が15時で確定しているなら、16時に変えて'})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(store.records(), [])
        self.assertEqual(store.proposals(), [])
