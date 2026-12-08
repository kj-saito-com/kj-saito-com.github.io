"""モデルへの接続。標準は Ollama（このパソコンで動かすモデル）。OpenAI API は、明示して選んだときだけ使う。

どちらかがつながらなくても、もう一方へ自動で切り替えない（送り先が知らないうちに変わらないように）。
API キーは、サーバー（このプログラム）の環境変数から読み、ブラウザには返さない。
"""
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass

DEFAULT_OLLAMA_URL = 'http://localhost:11434'
DEFAULT_OLLAMA_MODEL = 'qwen3.5:4b'
DEFAULT_OPENAI_URL = 'https://api.openai.com/v1'
TIMEOUT = 300  # 秒。CPU だけで動かすと、1回の答えに数十秒かかることがある


class ModelError(Exception):
    """モデルにつながらない・答えが読めないとき。画面には、この文をそのまま出す"""


@dataclass
class Settings:
    provider: str   # 'ollama' か 'openai'
    model: str
    base_url: str

    def public(self):
        """画面に出してよい設定（API キーは含めない）"""
        return {'provider': self.provider, 'model': self.model, 'base_url': self.base_url}


def settings_from(provider=None, model=None, base_url=None, env=os.environ):
    """起動時の引数と環境変数から、接続先を決める。引数が優先。"""
    provider = (provider or env.get('SECRETARY_PROVIDER') or 'ollama').lower()
    model = model or env.get('SECRETARY_MODEL')
    base_url = base_url or env.get('SECRETARY_BASE_URL')
    if provider == 'ollama':
        return Settings('ollama', model or DEFAULT_OLLAMA_MODEL, (base_url or env.get('OLLAMA_HOST') or DEFAULT_OLLAMA_URL).rstrip('/'))
    if provider == 'openai':
        if not model:
            raise ValueError('OpenAI API を使うときは、モデル名を --model か SECRETARY_MODEL で指定してください')
        if not env.get('OPENAI_API_KEY'):
            raise ValueError('OpenAI API を使うときは、環境変数 OPENAI_API_KEY に API キーを入れてから起動してください')
        return Settings('openai', model, (base_url or DEFAULT_OPENAI_URL).rstrip('/'))
    raise ValueError(f'接続先は ollama か openai です（指定：{provider}）')


def _post(url, body, headers, what):
    request = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), method='POST',
                                     headers={'Content-Type': 'application/json', **headers})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        detail = e.read().decode('utf-8', 'replace')[:300]
        raise ModelError(f'{what} がエラーを返しました（{e.code}）：{detail}') from None
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        reason = getattr(e, 'reason', e)
        raise ModelError(f'{what}（{url}）につながりませんでした：{reason}') from None
    except json.JSONDecodeError:
        raise ModelError(f'{what} の応答を読めませんでした') from None


class OllamaClient:
    def __init__(self, settings):
        self.settings = settings

    def complete(self, prompt):
        data = _post(f'{self.settings.base_url}/api/chat', {
            'model': self.settings.model,
            'messages': [{'role': 'user', 'content': prompt}],
            'stream': False,
            # 考える過程を出すモデル（Qwen3.5 など）でも、答えだけを返してもらう
            'think': False,
            'options': {'temperature': 0},
        }, {}, 'Ollama')
        try:
            return data['message']['content'].strip()
        except (KeyError, TypeError):
            raise ModelError(f'Ollama の応答に答えがありませんでした：{str(data)[:200]}') from None


class OpenAIClient:
    def __init__(self, settings, env=os.environ):
        self.settings = settings
        self._key = env.get('OPENAI_API_KEY', '')

    def complete(self, prompt):
        data = _post(f'{self.settings.base_url}/chat/completions', {
            'model': self.settings.model,
            'messages': [{'role': 'user', 'content': prompt}],
        }, {'Authorization': f'Bearer {self._key}'}, 'OpenAI API')
        try:
            return data['choices'][0]['message']['content'].strip()
        except (KeyError, IndexError, TypeError):
            raise ModelError(f'OpenAI API の応答に答えがありませんでした：{str(data)[:200]}') from None


def client_for(settings):
    return OllamaClient(settings) if settings.provider == 'ollama' else OpenAIClient(settings)


class FixedClient:
    """テスト用：決まった出力を返す（モデルを動かさずに、記録の作り方を確かめる）"""

    def __init__(self, output, settings=None):
        self.output = output
        self.settings = settings or Settings('fixed', 'fixed', '-')
        self.prompts = []

    def complete(self, prompt):
        self.prompts.append(prompt)
        if isinstance(self.output, Exception):
            raise self.output
        return self.output
