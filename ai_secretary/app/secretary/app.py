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
        ids = [d['id'] for d in data.load_documents()]
        if body.meet_time not in MEET_TIMES or body.evidence not in ids:
            return JSONResponse({'error': '時刻か根拠の資料の指定が違います'}, status_code=400)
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
        conversation_id = store.current_conversation()
        record = run_ask(client, question, body.index, store.schedule())
        store.add_message(conversation_id, 'user', question)
        if record['answer'] is not None:
            store.add_message(conversation_id, 'assistant', record['answer'])
        record['id'] = store.add_record(conversation_id, record)
        record['conversation_id'] = conversation_id
        return JSONResponse(record, status_code=502 if record['error'] else 200)

    @app.get('/api/records')
    def records():
        return store.records()

    app.mount('/static', StaticFiles(directory=STATIC), name='static')
    return app
