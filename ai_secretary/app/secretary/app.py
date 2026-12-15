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

from . import data, operate, orchestrate, rag
from .llm import ModelError
from .store import MODEL, STARTS, ProposalError, Store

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


class Reset(BaseModel):
    start: str = 'day2'


class ProposalRequest(BaseModel):
    request: str


class RequestBody(BaseModel):
    request: str


class ProposalAction(BaseModel):
    token: str
    simulate_failure: bool = False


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
            'documents': [dict(doc_view(d), included=d in in_index) for d in data.listed_documents(index_id, documents)],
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
    if schedule is None and 'state' in cited:
        # 未登録なのに [確定した予定] を挙げた。出力はそのまま残し、引用元としては数えない
        cited = [c for c in cited if c != 'state']
        unknown = unknown + ['確定した予定']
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
                # 履歴と根拠の候補には、あとから届く資料（会場のお知らせ）を出さない。索引に入った記録でだけ読める
                'documents': [doc_view(d) for d in data.load_documents() if not d.get('arrives_late')],
                'db': str(store.path)}

    @app.get('/api/state')
    def state():
        """確定した予定（State）と、履歴（Memory：会話と資料）を、分けて返す"""
        return {'schedule': store.schedule(),
                'conversation_id': store.current_conversation(),
                'conversations': store.conversations(),
                'proposals': store.proposals(),
                'operations': store.operations()}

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
    def reset(body: Reset = Reset()):
        """演習開始状態に戻す（確定した予定・会話・実行記録・変更案・操作履歴を消し、その回の始まりの状態にする）"""
        if body.start not in STARTS:
            return JSONResponse({'error': f'演習開始状態の指定が違います：{body.start}'}, status_code=400)
        store.reset(body.start)
        return {'ok': True, 'schedule': store.schedule()}

    @app.post('/api/proposals')
    def propose(body: ProposalRequest):
        """主催者の頼みから、モデルに変更案だけを作ってもらう。予定はまだ変えない"""
        request = body.request.strip()
        if not request:
            return JSONResponse({'error': '頼みごとを入れてください'}, status_code=400)
        generation = store.generation()
        schedule = store.schedule()
        if schedule is None:
            return JSONResponse({'error': '確定した予定がまだないので、変更案は出せません'}, status_code=409)
        state_line = rag.schedule_line(schedule, data.load_documents())
        prompt = operate.build_proposal_prompt(data.load_prompt()['proposal_instructions'], request, state_line)
        record = {'kind': 'proposal', 'request': request, 'state_line': state_line, 'prompt': prompt,
                  'model': client.settings.public(), 'output': None, 'error': None}
        try:
            record['output'] = client.complete(prompt)
        except ModelError as e:
            record['error'] = str(e)
            return JSONResponse({'error': str(e), 'record': record}, status_code=502)
        after = operate.parse_proposal(record['output'])
        if after is None:
            store.log(MODEL, '変更案を出す', '読める形の案がなかった。保存していない', generation)
            return JSONResponse({'error': 'モデルの出力から、変更後の時刻を読み取れませんでした', 'record': record}, status_code=422)
        try:
            proposal = store.propose(request, after, generation, expected_before=schedule['meet_time'])
        except ProposalError as e:
            return JSONResponse({'error': str(e), 'record': record}, status_code=409)
        return {'proposal': proposal, 'record': record}

    @app.post('/api/requests')
    def run_request(body: RequestBody):
        """第4回：条件の付いた頼みごとを、順番に処理する。どこで止まったかと、その理由を返す"""
        request = body.request.strip()
        if not request:
            return JSONResponse({'error': '頼みごとを入れてください'}, status_code=400)
        generation = store.generation()
        run = orchestrate.run_request(client, store, request, generation=generation)
        if run.get('reset'):
            return JSONResponse({'error': run['stop_reason']}, status_code=409)
        # あとから見返せるように、実行記録として残す（確定に使う合言葉は残さない）
        saved = dict(run, kind='request', asked_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        if run['proposal']:
            saved['proposal'] = {k: v for k, v in run['proposal'].items() if k != 'token'}
        run['id'] = store.add_record_if(generation, saved)
        if run['id'] is False:
            return JSONResponse({'error': '処理の途中で、演習開始状態に戻したので、この頼みごとの記録は残しませんでした'}, status_code=409)
        return JSONResponse({'run': run, 'schedule': store.schedule()}, status_code=502 if run['error'] else 200)

    @app.post('/api/proposals/{proposal_id}/cancel')
    def cancel(proposal_id: int, body: ProposalAction):
        try:
            return {'proposal': store.cancel(proposal_id, body.token), 'schedule': store.schedule()}
        except ProposalError as e:
            return JSONResponse({'error': str(e)}, status_code=409)

    @app.post('/api/proposals/{proposal_id}/approve')
    def approve(proposal_id: int, body: ProposalAction):
        """主催者が画面で「確定する」を押したとき。画面にだけ渡した合言葉で、本人の操作かを確かめてから保存する"""
        try:
            result = store.approve(proposal_id, body.token, body.simulate_failure)
        except ProposalError as e:
            return JSONResponse({'error': str(e)}, status_code=409)
        return JSONResponse({'proposal': result, 'schedule': store.schedule()}, status_code=500 if result['error'] else 200)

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
        saved = store.save_exchange(generation, conversation_id, question, record['answer'], record,
                                    operation=(MODEL, f'質問に答える（{question}）', '予定の操作なし'))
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
