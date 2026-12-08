"""ローカル版の画面の API を、固定の応答（FixedClient）で確かめる。実際のモデルは使わない"""
import http.client
import io
import json
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

from fastapi.testclient import TestClient

from secretary.app import create_app
from secretary.llm import FixedClient, ModelError, OllamaClient, OpenAIClient, Settings, settings_from
from secretary.store import Store


LOCAL = 'http://127.0.0.1'


class AppCase(unittest.TestCase):
    """テストごとに、一時フォルダの SQLite を使う（終わったら閉じて消す。Windows でも消せるように）"""

    def make_store(self, name='test.db'):
        if not hasattr(self, '_tmp'):
            tmp = tempfile.TemporaryDirectory()
            self.addCleanup(tmp.cleanup)
            self._tmp = Path(tmp.name)
        store = Store(self._tmp / name)
        self.addCleanup(store.close)
        return store

    def make_api(self, client, store=None):
        return TestClient(create_app(client, store or self.make_store()), base_url=LOCAL)


class AskTest(AppCase):
    def test_record_shows_what_was_searched_and_sent(self):
        model = FixedClient('15時集合です。[資料2]')
        api = self.make_api(model)
        res = api.post('/api/ask', json={'question': '土曜のボードゲーム会、何時集合？', 'index': 'latest'})
        self.assertEqual(res.status_code, 200)
        r = res.json()
        self.assertEqual([d['id'] for d in r['index']['documents'] if d['included']],
                         ['first-notice', 'change-notice', 'movie', 'aoi'])
        self.assertEqual([d['id'] for d in r['results']], ['first-notice', 'change-notice'])
        # モデルに送った文章が、そのまま記録に残る
        self.assertEqual(model.prompts, [r['prompt']])
        self.assertIn('[資料2] 真帆（共同幹事）・木曜 19:10', r['prompt'])
        # モデルの出力を、教材の例に置き換えない
        self.assertEqual(r['output'], '15時集合です。[資料2]')
        self.assertEqual(r['answer'], '15時集合です。')
        self.assertEqual([d['id'] for d in r['citations']], ['change-notice'])
        self.assertEqual(api.get('/api/records').json()[0]['id'], r['id'])

    def test_wednesday_index_leaves_out_change_notice(self):
        api = self.make_api(FixedClient('14時です。[資料1]'))
        r = api.post('/api/ask', json={'question': '土曜のボードゲーム会、何時集合？', 'index': 'wednesday'}).json()
        self.assertEqual([d['id'] for d in r['results']], ['first-notice'])
        self.assertNotIn('15時に変更', r['prompt'])

    def test_model_error_is_recorded_without_answer(self):
        api = self.make_api(FixedClient(ModelError('Ollama につながりませんでした')))
        res = api.post('/api/ask', json={'question': '何時集合？'})
        self.assertEqual(res.status_code, 502)
        r = res.json()
        self.assertEqual(r['error'], 'Ollama につながりませんでした')
        self.assertIsNone(r['output'])
        self.assertIsNone(r['answer'])

    def test_other_host_names_are_rejected(self):
        """このパソコンの中の名前（127.0.0.1・localhost）以外で呼ばれたら答えない"""
        app = create_app(FixedClient('x'), self.make_store())
        self.assertEqual(TestClient(app, base_url='http://localhost:8000').get('/api/records').status_code, 200)
        self.assertEqual(TestClient(app, base_url='http://evil.example').get('/api/records').status_code, 400)

    def test_bad_input(self):
        api = self.make_api(FixedClient('x'))
        self.assertEqual(api.post('/api/ask', json={'question': '  '}).status_code, 400)
        self.assertEqual(api.post('/api/ask', json={'question': 'a', 'index': 'x'}).status_code, 400)


class SettingsTest(AppCase):
    def test_default_is_ollama(self):
        s = settings_from(env={})
        self.assertEqual((s.provider, s.model, s.base_url), ('ollama', 'qwen3.5:4b', 'http://localhost:11434'))

    def test_model_and_url_can_be_set(self):
        s = settings_from(model='qwen3.5:2b', base_url='http://127.0.0.1:9999/', env={})
        self.assertEqual((s.model, s.base_url), ('qwen3.5:2b', 'http://127.0.0.1:9999'))
        s = settings_from(env={'SECRETARY_MODEL': 'm', 'OLLAMA_HOST': 'http://h:1'})
        self.assertEqual((s.model, s.base_url), ('m', 'http://h:1'))

    def test_openai_must_be_chosen_with_model_and_key(self):
        with self.assertRaises(ValueError):
            settings_from('openai', env={'OPENAI_API_KEY': 'sk-test'})
        with self.assertRaises(ValueError):
            settings_from('openai', 'some-model', env={})
        s = settings_from('openai', 'some-model', env={'OPENAI_API_KEY': 'sk-test-secret'})
        self.assertEqual(s.provider, 'openai')
        self.assertNotIn('sk-test-secret', str(s.public()))

    def test_config_does_not_return_key(self):
        settings = settings_from('openai', 'some-model', env={'OPENAI_API_KEY': 'sk-test-secret'})
        api = self.make_api(FixedClient('x', settings))
        self.assertNotIn('sk-test-secret', api.get('/api/config').text)

    def test_unreachable_ollama_raises_and_does_not_switch(self):
        """Ollama につながらないときは ModelError になり、ほかの接続先には送らない"""
        calls = []

        def refuse(request, timeout):
            calls.append(request.full_url)
            raise urllib.error.URLError(ConnectionRefusedError(61, 'Connection refused'))

        client = OllamaClient(Settings('ollama', 'qwen3.5:4b', 'http://localhost:11434'))
        with mock.patch('secretary.llm._open', refuse):
            with self.assertRaises(ModelError) as e:
                client.complete('こんにちは')
        self.assertIn('Ollama', str(e.exception))
        self.assertIs(e.exception.reached, False)
        self.assertEqual(calls, ['http://localhost:11434/api/chat'])

    def test_openai_key_is_not_sent_to_ollama_url(self):
        """Ollama 用の環境変数は、OpenAI API の送り先にならない。OpenAI は引数で選んだときだけ"""
        env = {'OLLAMA_HOST': 'http://shared-ollama:11434', 'SECRETARY_BASE_URL': 'http://shared-ollama:11434',
               'SECRETARY_PROVIDER': 'openai', 'OPENAI_API_KEY': 'sk-test-secret', 'SECRETARY_MODEL': 'm'}
        self.assertEqual(settings_from(env=env).provider, 'ollama')
        s = settings_from('openai', 'some-model', env=env)
        self.assertEqual(s.base_url, 'https://api.openai.com/v1')

    def test_openai_needs_https_except_loopback(self):
        env = {'OPENAI_API_KEY': 'k'}
        with self.assertRaises(ValueError):
            settings_from('openai', 'm', 'http://example.com/v1', env=env)
        self.assertEqual(settings_from('openai', 'm', 'example.com/v1', env=env).base_url, 'https://example.com/v1')
        self.assertEqual(settings_from('openai', 'm', 'http://127.0.0.1:9000/v1', env=env).base_url, 'http://127.0.0.1:9000/v1')

    def test_cut_response_is_model_error(self):
        client = OllamaClient(Settings('ollama', 'm', 'http://localhost:11434'))

        class Cut:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                raise http.client.IncompleteRead(b'{"mess')

        with mock.patch('secretary.llm._open', return_value=Cut()):
            with self.assertRaises(ModelError) as e:
                client.complete('x')
        self.assertIsNone(e.exception.reached)

    def test_redirect_is_not_followed(self):
        """転送（リダイレクト）には従わない。キーを付けたまま、別の場所に送らない"""
        from secretary.llm import _NoRedirect
        req = urllib.request.Request('https://api.openai.com/v1/chat/completions', headers={'Authorization': 'Bearer k'})
        with self.assertRaises(urllib.error.HTTPError):
            _NoRedirect().redirect_request(req, None, 302, 'Found', {}, 'http://evil.example/')
        client = OpenAIClient(settings_from('openai', 'm', env={'OPENAI_API_KEY': 'k'}), env={'OPENAI_API_KEY': 'k'})

        def moved(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 302, 'x', {}, None)

        with mock.patch('secretary.llm._open', moved):
            with self.assertRaises(ModelError) as e:
                client.complete('x')
        self.assertIn('転送', str(e.exception))

    def test_loopback_does_not_use_proxy(self):
        import secretary.llm as llm
        used = []
        with mock.patch.object(llm._DIRECT, 'open', lambda r, timeout: used.append('direct')), \
                mock.patch.object(llm._OPENER, 'open', lambda r, timeout: used.append('proxy')):
            llm._open(urllib.request.Request('http://localhost:11434/api/chat'), 1)
            llm._open(urllib.request.Request('http://127.0.0.1:11434/api/chat'), 1)
            llm._open(urllib.request.Request('https://api.openai.com/v1/chat/completions'), 1)
        self.assertEqual(used, ['direct', 'direct', 'proxy'])

    def test_blank_content_is_model_error(self):
        client = OllamaClient(Settings('ollama', 'm', 'http://localhost:11434'))
        body = io.BytesIO(json.dumps({'message': {'content': '  \n'}}).encode())
        with mock.patch('secretary.llm._open', return_value=mock.MagicMock(__enter__=lambda s: body, __exit__=lambda *a: None)):
            with self.assertRaises(ModelError) as e:
                client.complete('x')
        self.assertIs(e.exception.reached, True)

    def test_ollama_host_without_scheme(self):
        s = settings_from(env={'OLLAMA_HOST': '127.0.0.1:11434'})
        self.assertEqual(s.base_url, 'http://127.0.0.1:11434')
        with self.assertRaises(ValueError):
            settings_from(base_url='ftp://x', env={})

    def test_openai_error_body_is_not_shown(self):
        settings = settings_from('openai', 'm', env={'OPENAI_API_KEY': 'sk-test-secret'})
        client = OpenAIClient(settings, env={'OPENAI_API_KEY': 'sk-test-secret'})

        def reject(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 401, 'x', {}, io.BytesIO(b'{"error":"bad key sk-test-secret"}'))

        with mock.patch('secretary.llm._open', reject):
            with self.assertRaises(ModelError) as e:
                client.complete('x')
        self.assertIn('401', str(e.exception))
        self.assertNotIn('sk-test', str(e.exception))

    def test_empty_content_is_model_error(self):
        client = OpenAIClient(settings_from('openai', 'm', env={'OPENAI_API_KEY': 'k'}), env={'OPENAI_API_KEY': 'k'})
        body = io.BytesIO(json.dumps({'choices': [{'message': {'content': None}}]}).encode())
        with mock.patch('secretary.llm._open', return_value=mock.MagicMock(__enter__=lambda s: body, __exit__=lambda *a: None)):
            with self.assertRaises(ModelError):
                client.complete('x')


if __name__ == '__main__':
    unittest.main()
