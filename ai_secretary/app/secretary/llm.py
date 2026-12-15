"""モデルへの接続。標準は Ollama（このパソコンで動かすモデル）。OpenAI API は、明示して選んだときだけ使う。

どちらかがつながらなくても、もう一方へ自動で切り替えない（送り先が知らないうちに変わらないように）。
API キーは、サーバー（このプログラム）の環境変数から読み、ブラウザには返さない。
"""
import http.client
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urlsplit

DEFAULT_OLLAMA_URL = 'http://localhost:11434'
DEFAULT_OLLAMA_MODEL = 'qwen3.5:4b'
DEFAULT_OPENAI_URL = 'https://api.openai.com/v1'
TIMEOUT = 300  # 秒。CPU だけで動かすと、1回の答えに数十秒かかることがある


class ModelError(Exception):
    """モデルにつながらない・答えが読めないとき。画面には、この文をそのまま出す。

    reached：送った文章がモデル側に届いたか。False＝届いていない（つながらなかった）、
    True＝届いたが、答えを受け取れなかった、None＝分からない（時間切れなど）
    """

    def __init__(self, message, reached=None):
        super().__init__(message)
        self.reached = reached


@dataclass
class Settings:
    provider: str   # 'ollama' か 'openai'
    model: str
    base_url: str

    def public(self):
        """画面に出してよい設定（API キーは含めない）"""
        return {'provider': self.provider, 'model': self.model, 'base_url': self.base_url}


LOOPBACK = ('localhost', '127.0.0.1', '::1')


def _url(value, what, default_scheme='http', secret=False):
    """接続先の URL を確かめる。Ollama の OLLAMA_HOST のように、スキームを省いた形も受け付ける。
    secret=True（API キーを送る）ときは、このパソコンの中（ループバック）以外は https だけにする"""
    value = value.strip().rstrip('/')
    if '://' not in value:
        value = f'{default_scheme}://' + value
    parts = urlsplit(value)
    if parts.scheme not in ('http', 'https') or not parts.netloc:
        raise ValueError(f'{what}の接続先が URL になっていません：{value}')
    if secret and parts.scheme != 'https' and parts.hostname not in LOOPBACK:
        raise ValueError(f'{what}には API キーを送るので、接続先は https にしてください：{value}')
    return value


def settings_from(provider=None, model=None, base_url=None, env=os.environ):
    """起動時の引数と環境変数から、接続先を決める。

    - OpenAI API は、引数で provider='openai' を指定したときだけ使う（環境変数だけでは切り替えない）
    - 接続先の環境変数は、接続先ごとに分ける（Ollama は OLLAMA_HOST、OpenAI API は OPENAI_BASE_URL）。
      Ollama 用の設定が、OpenAI API のキーの送り先にならないように
    """
    provider = (provider or 'ollama').lower()
    if provider == 'ollama':
        return Settings('ollama', model or env.get('SECRETARY_MODEL') or DEFAULT_OLLAMA_MODEL,
                        _url(base_url or env.get('OLLAMA_HOST') or DEFAULT_OLLAMA_URL, 'Ollama '))
    if provider == 'openai':
        if not model:
            raise ValueError('OpenAI API を使うときは、モデル名を --model で指定してください')
        if not env.get('OPENAI_API_KEY'):
            raise ValueError('OpenAI API を使うときは、環境変数 OPENAI_API_KEY に API キーを入れてから起動してください')
        return Settings('openai', model, _url(base_url or env.get('OPENAI_BASE_URL') or DEFAULT_OPENAI_URL, 'OpenAI API ', 'https', secret=True))
    raise ValueError(f'接続先は ollama か openai です（指定：{provider}）')


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """転送（リダイレクト）に従わない。API キーを、設定した接続先以外に送らないため"""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, f'転送には従いません（転送先：{newurl}）', headers, fp)


_OPENER = urllib.request.build_opener(_NoRedirect)
# このパソコンの中（ループバック）宛ては、プロキシの設定があっても、直接つなぐ（質問と資料を端末の外に出さない）
_DIRECT = urllib.request.build_opener(_NoRedirect, urllib.request.ProxyHandler({}))


def _open(request, timeout):
    direct = urlsplit(request.full_url).hostname in LOOPBACK
    return (_DIRECT if direct else _OPENER).open(request, timeout=timeout)


def _post(url, body, headers, what, show_body):
    """show_body=False のときは、エラーの本文を画面に出さない（キーなどが含まれることがあるため）"""
    request = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), method='POST',
                                     headers={'Content-Type': 'application/json', **headers})
    try:
        with _open(request, TIMEOUT) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        # 接続先が断った。モデルが文章を読んだかどうかは、ここからは分からない（reached=None）
        if 300 <= e.code < 400:
            raise ModelError(f'{what} が別の場所へ転送しようとしたので、送るのをやめました（{e.code}）', reached=None) from None
        detail = ''
        if show_body:
            try:
                detail = '：' + e.read().decode('utf-8', 'replace')[:300]
            except (OSError, http.client.HTTPException):
                detail = ''
            raise ModelError(f'{what} がエラーを返しました（{e.code}）{detail}', reached=None) from None
        raise ModelError(f'{what} がエラーを返しました（{e.code}）。キー・モデル名・料金の設定を確かめてください', reached=None) from None
    except urllib.error.URLError as e:
        reason = e.reason
        refused = isinstance(reason, (ConnectionRefusedError, OSError)) and not isinstance(reason, TimeoutError)
        raise ModelError(f'{what}（{url}）につながりませんでした：{reason}', reached=False if refused else None) from None
    except (http.client.HTTPException, json.JSONDecodeError, UnicodeDecodeError):
        raise ModelError(f'{what} の応答を、最後まで読めませんでした', reached=None) from None
    except (TimeoutError, OSError) as e:
        raise ModelError(f'{what}（{url}）の応答を待つ間に、接続が切れました：{e}', reached=None) from None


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
        }, {}, 'Ollama', show_body=True)
        try:
            content = data['message']['content']
        except (KeyError, TypeError):
            content = None
        if not isinstance(content, str) or not content.strip():
            raise ModelError('Ollama の応答に、答えの文がありませんでした（空の応答）', reached=True)
        return content


class OpenAIClient:
    def __init__(self, settings, env=os.environ):
        self.settings = settings
        self._key = env.get('OPENAI_API_KEY', '')

    def complete(self, prompt):
        data = _post(f'{self.settings.base_url}/chat/completions', {
            'model': self.settings.model,
            'messages': [{'role': 'user', 'content': prompt}],
        }, {'Authorization': f'Bearer {self._key}'}, 'OpenAI API', show_body=False)
        try:
            content = data['choices'][0]['message']['content']
        except (KeyError, IndexError, TypeError):
            content = None
        if not isinstance(content, str) or not content.strip():
            raise ModelError('OpenAI API の応答に、答えの文がありませんでした（断られたとき・空の応答など）', reached=True)
        return content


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
