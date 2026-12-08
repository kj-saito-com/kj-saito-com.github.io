"""秘書アプリ（ローカル版）の Web サーバー。

画面（static/index.html）から質問を受け、資料を検索し、確定した予定と一緒にモデルに送り、実行記録を返す。
実行記録には、実際に検索した資料・モデルに送った文章・モデルの出力を、そのまま入れる
（教材の固定の例に置き換えない）。確定した予定・会話・実行記録は SQLite（store.py）に保存する。
"""
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import data, rag
from .llm import ModelError
from .store import Store

STATIC = Path(__file__).resolve().parent.parent / 'static'
MEET_TIMES = ['14:00', '15:00', '16:00']


def check_confirm(meet_time, evidence):
    """予定を確定してよい組み合わせか。だめなら理由を返す（公開版の操作画面と同じ理由）"""
    if meet_time not in MEET_TIMES:
        return '集合時刻の指定が違います'
    reasons = {
        'aoi': '葵の連絡は「16時なら合流できる」という相談です。共同幹事と決めた時刻ではないので、確定しません。',
        'movie': '直樹の連絡は、日曜の映画会の話です。ボードゲーム会の根拠にはなりません。',
        'first-notice': '最初の案内の14時は、木曜の変更連絡で変わっています。いちばん新しい、共同幹事の連絡を根拠にします。',
    }
    if evidence in reasons:
        return reasons[evidence]
    if evidence != 'change-notice':
        return '根拠にする連絡の指定が違います'
    if meet_time != '15:00':
        return '変更連絡に書いてある時刻と、選んだ時刻が違います。'
    return None


def same_origin_only(app_):
    """状態を変える操作（POST）は、この画面から送られたものだけ受け付ける。
    ほかのサイトのページから送られた POST は、ブラウザが付ける Origin・Sec-Fetch-Site で見分けて断る"""
    @app_.middleware('http')
    async def check(request, call_next):
        if request.method not in ('GET', 'HEAD', 'OPTIONS'):
            origin = request.headers.get('origin')
            site = request.headers.get('sec-fetch-site')
            host = request.headers.get('host', '')
            if site not in (None, 'same-origin', 'none') or (origin and origin.split('://', 1)[-1] != host):
                return JSONResponse({'error': 'この画面以外から送られた操作は受け付けません'}, status_code=403)
        return await call_next(request)


class Ask(BaseModel):
    question: str
    index: str = 'latest'


class Confirm(BaseModel):
    meet_time: str
    evidence: str


def doc_view(d):
    return {k: d[k] for k in ('id', 'title', 'sender', 'posted', 'body')}


def run_ask(client, question, index_id, schedule):
    """1回分の質問を処理し、実行記録（dict）を返す。モデルにつながらないときは、error に理由を入れる"""
    documents = data.load_documents()
    prompt_conf = data.load_prompt()
    in_index = data.index_documents(index_id, documents)
    results = rag.search(question, in_index, k=prompt_conf['k'])
    sent = [d for _, d in results]
    state_line = rag.schedule_line(schedule, documents)
    prompt = rag.build_prompt(prompt_conf['instructions'], question, sent, state_line)
    record = {
        'asked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'question': question,
        'schedule': schedule,
        'state_line': state_line,
        'index': {
            'id': index_id,
            'label': data.INDEXES[index_id]['label'],
            'built_at': data.INDEXES[index_id]['built_at'],
            'documents': [dict(doc_view(d), included=d in in_index) for d in documents],
        },
        'results': [dict(doc_view(d), score=score) for score, d in results],
        'prompt': prompt,
        'model': client.settings.public(),
        'output': None,
        'answer': None,
        'citations': [],
        'unknown_citations': [],
        'error': None,
        'reached': None,
    }
    try:
        output = client.complete(prompt)
    except ModelError as e:
        record['error'] = str(e)
        record['reached'] = e.reached
        return record
    answer, cited, unknown = rag.split_citations(output, sent)
    record.update(reached=True, output=output, answer=answer, unknown_citations=unknown,
                  citations=[{'id': 'state', 'title': '確定した予定'} if c == 'state' else doc_view(c) for c in cited])
    return record


LOCAL_HOSTS = ['127.0.0.1', 'localhost']


def create_app(client, store=None, allowed_hosts=LOCAL_HOSTS):
    store = store or Store()
    app = FastAPI(title='秘書アプリ（ローカル版）')
    # このパソコンの中の名前で開いたときだけ答える（ほかのサイトから、名前を付け替えて呼ばれないように）
    same_origin_only(app)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)
    app.state.client = client
    app.state.store = store

    @app.get('/')
    def index():
        return FileResponse(STATIC / 'index.html')

    @app.get('/api/config')
    def config():
        return {'model': client.settings.public(),
                'indexes': [{'id': k, **v} for k, v in data.INDEXES.items()],
                'meet_times': MEET_TIMES,
                'documents': [doc_view(d) for d in data.load_documents()],
                'db': str(store.path)}

    @app.get('/api/state')
    def state():
        """確定した予定（State）と、履歴（Memory：会話と資料）を、分けて返す"""
        return {'schedule': store.schedule(),
                'conversation_id': store.current_conversation(),
                'conversations': store.conversations()}

    @app.post('/api/schedule/confirm')
    def confirm(body: Confirm):
        """主催者が、画面のボタンで予定を確定する"""
        reason = check_confirm(body.meet_time, body.evidence)
        if reason:
            return JSONResponse({'error': reason}, status_code=400)
        return {'schedule': store.confirm(body.meet_time, body.evidence)}

    @app.post('/api/conversations/new')
    def new_conversation():
        return {'conversation_id': store.new_conversation()}

    @app.post('/api/reset')
    def reset():
        """演習開始状態に戻す（確定した予定・会話・実行記録をすべて消す）"""
        store.reset()
        return {'ok': True}

    @app.post('/api/ask')
    def ask(body: Ask):
        question = body.question.strip()
        if not question:
            return JSONResponse({'error': '質問を入れてください'}, status_code=400)
        if body.index not in data.INDEXES:
            return JSONResponse({'error': f'索引の指定が違います：{body.index}'}, status_code=400)
        generation = store.generation()
        conversation_id = store.current_conversation()
        record = run_ask(client, question, body.index, store.schedule())
        saved = store.save_exchange(generation, conversation_id, question, record['answer'], record)
        if saved is False:
            return JSONResponse({'error': 'モデルの答えを待つ間に、演習開始状態に戻したので、この質問の結果は保存しませんでした'},
                                status_code=409)
        record['id'] = saved
        record['conversation_id'] = conversation_id
        return JSONResponse(record, status_code=502 if record['error'] else 200)

    @app.get('/api/records')
    def records():
        return store.records()

    app.mount('/static', StaticFiles(directory=STATIC), name='static')
    return app
