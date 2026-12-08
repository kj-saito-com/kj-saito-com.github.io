"""秘書アプリ（ローカル版）の Web サーバー。

画面（static/index.html）から質問を受け、資料を検索し、モデルに送り、実行記録を返す。
実行記録には、実際に検索した資料・モデルに送った文章・モデルの出力を、そのまま入れる
（教材の固定の例に置き換えない）。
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

STATIC = Path(__file__).resolve().parent.parent / 'static'


class Ask(BaseModel):
    question: str
    index: str = 'latest'


def doc_view(d):
    return {k: d[k] for k in ('id', 'title', 'sender', 'posted', 'body')}


def run_ask(client, question, index_id):
    """1回分の質問を処理し、実行記録（dict）を返す。モデルにつながらないときは、error に理由を入れる"""
    documents = data.load_documents()
    prompt_conf = data.load_prompt()
    in_index = data.index_documents(index_id, documents)
    results = rag.search(question, in_index, k=prompt_conf['k'])
    sent = [d for _, d in results]
    prompt = rag.build_prompt(prompt_conf['instructions'], question, sent)
    record = {
        'asked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'question': question,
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
    record.update(reached=True, output=output, answer=answer, citations=[doc_view(d) for d in cited], unknown_citations=unknown)
    return record


LOCAL_HOSTS = ['127.0.0.1', 'localhost']


def create_app(client, allowed_hosts=LOCAL_HOSTS):
    app = FastAPI(title='秘書アプリ（ローカル版）')
    # このパソコンの中の名前で開いたときだけ答える（ほかのサイトから、名前を付け替えて呼ばれないように）
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)
    app.state.client = client
    app.state.records = []

    @app.get('/')
    def index():
        return FileResponse(STATIC / 'index.html')

    @app.get('/api/config')
    def config():
        return {'model': client.settings.public(),
                'indexes': [{'id': k, **v} for k, v in data.INDEXES.items()]}

    @app.post('/api/ask')
    def ask(body: Ask):
        question = body.question.strip()
        if not question:
            return JSONResponse({'error': '質問を入れてください'}, status_code=400)
        if body.index not in data.INDEXES:
            return JSONResponse({'error': f'索引の指定が違います：{body.index}'}, status_code=400)
        record = run_ask(client, question, body.index)
        record['id'] = len(app.state.records) + 1
        app.state.records.append(record)
        return JSONResponse(record, status_code=502 if record['error'] else 200)

    @app.get('/api/records')
    def records():
        return list(reversed(app.state.records))

    app.mount('/static', StaticFiles(directory=STATIC), name='static')
    return app
