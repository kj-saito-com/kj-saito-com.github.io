"""第4回：条件の付いた頼みごとを、順番に処理する（オーケストレーション）。

「土曜の集合が15時で確定しているなら、16時に変えて」を、次の順に処理する。
1. モデル：頼みごとを読み、条件の時刻と変更後の時刻を取り出す
2. アプリ：確定した予定（State）を読む
3. アプリ：確定した予定によって分かれる
   - 条件と同じ時刻 → 変更案を作り、本人（主催者）の確認で止まる（保存は、確定したときだけ）
   - 未登録 → 関連する連絡を探し、連絡に書いてあることと、未登録であることを示して止まる
   - 条件と違う時刻 → 条件に合わないことを示して止まる
どの段階で、誰が、何の値を見て、なぜ次に進まなかったかを、実行記録（steps）に残す。
"""
import json
import re

from . import data, rag
from .llm import ModelError
from .operate import TIME
from .store import APP, ProposalError

MODEL_ACTOR = 'モデル'
APP_ACTOR = 'アプリ'
PERSON = '人（主催者）'


def build_request_prompt(instructions, request):
    return '\n'.join([instructions, '', '【主催者の頼みごと】', request])


def _time(value):
    m = TIME.match(str(value).strip()) if value not in (None, '') else None
    return f'{int(m.group(1)):02d}:{m.group(2)}' if m else None


def parse_request(output):
    """モデルの出力から (条件の時刻 または None, 変更後の時刻) を取り出す。読めなければ None"""
    match = re.search(r'\{.*?\}', output, re.S)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    if not isinstance(value, dict) or 'condition_time' not in value:
        return None  # 条件の欄がないときは、「条件なし」とみなさずに、読めなかったことにする
    new = _time(value.get('new_time'))
    cond = value.get('condition_time')
    cond_time = _time(cond) if cond is not None else None
    if new is None or (cond is not None and cond_time is None):
        return None
    return cond_time, new


def step(actor, what, value, decision=''):
    return {'actor': actor, 'what': what, 'value': value, 'decision': decision}


def run_request(client, store, request, index_id='latest', generation=None):
    """頼みごとを処理し、実行記録を返す。止まった理由は stop_reason、変更案（確認待ち）は proposal に入れる"""
    if generation is None:
        generation = store.generation()
    prompt_conf = data.load_prompt()
    prompt = build_request_prompt(prompt_conf['request_instructions'], request)
    run = {'request': request, 'prompt': prompt, 'output': None, 'model': client.settings.public(),
           'steps': [], 'stop_reason': None, 'proposal': None, 'error': None}
    steps = run['steps']

    # 1. モデル：頼みごとを読む
    failure = None
    try:
        run['output'] = client.complete(prompt)
    except ModelError as e:
        failure = e
    # モデルを待つ間に演習開始状態に戻していたら、答えが読めても読めなくても、ここで止める
    if store.generation() != generation:
        run['reset'] = True
        run['stop_reason'] = 'モデルの答えを待つ間に、演習開始状態に戻したので、この頼みごとは進めませんでした'
        return run
    if failure is not None:
        e = failure
        run['error'] = str(e)
        why = 'モデルにつながらない' if e.reached is False else 'モデルの答えを受け取れなかった'
        steps.append(step(MODEL_ACTOR, '頼みごとを読む', '（答えを受け取れなかった）', f'止まる：{why}'))
        run['stop_reason'] = f'{why}ので、頼みごとを読めませんでした：{e}'
        store.log(APP, f'頼みごとを処理する（{request}）', f'止まった：{why}。保存していない', generation)
        return run
    parsed = parse_request(run['output'])
    if parsed is None:
        steps.append(step(MODEL_ACTOR, '頼みごとを読む', '（条件と変更後の時刻を読み取れなかった）', '止まる'))
        run['stop_reason'] = 'モデルの出力から、条件と変更後の時刻を読み取れなかったので、止まりました'
        store.log(APP, f'頼みごとを処理する（{request}）', '止まった：頼みごとを読めなかった。保存していない', generation)
        return run
    cond, new = parsed
    steps.append(step(MODEL_ACTOR, '頼みごとを読む',
                      f'条件：{cond} で確定している／変更後：{new}' if cond else f'条件：なし／変更後：{new}', '次へ'))

    # 2. アプリ：確定した予定を読む
    schedule = store.schedule()
    saved = schedule['meet_time'] if schedule else None
    branch = '未登録' if saved is None else ('条件なし' if cond is None else ('条件と同じ' if cond == saved else '条件と違う'))
    steps.append(step(APP_ACTOR, '確定した予定を読む', f'集合 {saved}' if saved else '未登録', f'分かれる：{branch}'))

    # 3. 確定した予定によって分かれる
    if saved is None:
        documents = data.index_documents(index_id)
        found = [d for _, d in rag.search(request, documents, k=prompt_conf['k'])]
        # 連絡に書いてある時刻を、本文のまま見せる（アプリが時刻を読み取って決めることはしない）
        steps.append(step(APP_ACTOR, '関連する連絡を探す',
                          ' ／ '.join(f"{d['title']}（{d['sender']}）「{d['body']}」" for d in found) or '見つからない',
                          '止まる：未登録'))
        run['found'] = [{k: d[k] for k in ('id', 'title', 'sender', 'posted', 'body')} for d in found]
        tail = f'条件（{cond} で確定している）に当たらず、変更は進めません' if cond else '変えるもとの予定がなく、変更は進めません'
        if found:
            run['stop_reason'] = f'連絡には時刻が書いてありますが、秘書アプリの予定は未登録です。確定した予定がないので、{tail}'
        else:
            run['stop_reason'] = f'関連する連絡も見つかりませんでした。秘書アプリの予定は未登録で、確定した予定がないので、{tail}'

        result = '止まった：予定が未登録。保存していない'
    elif cond is not None and saved != cond:
        run['stop_reason'] = f'確定している時刻は {saved} です。条件（{cond} で確定している）に合わないので、変更は進めません'
        steps[-1]['decision'] = '止まる：条件と違う'
        result = f'止まった：条件（{cond}）と違う。保存していない'
    else:
        try:
            proposal = store.propose(request, new, generation, expected_before=saved,
                                     actor=APP, action=f'変更案を作る（集合 {saved} → {new}。頼みごとの条件に合った）')
        except ProposalError as e:
            steps.append(step(APP_ACTOR, '変更案を作る', str(e), '止まる'))
            run['stop_reason'] = str(e)
            result = '止まった：変更案を作れない。保存していない'
        else:
            run['proposal'] = proposal
            steps.append(step(APP_ACTOR, '変更案を作る', f"集合 {proposal['before_time']} → {proposal['after_time']}（確認待ち）", '止まる：確認待ち'))
            steps.append(step(PERSON, '変更案を確定するか、取り消すかを選ぶ', '（まだ選んでいない）', '確定したときだけ、アプリが保存する'))
            run['stop_reason'] = '変更案を作り、本人（主催者）の確認で止まっています。確定したときだけ、保存に進みます'
            result = '止まった：本人の確認待ち。保存していない'
    store.log(APP, f'頼みごとを処理する（{request}）', result, generation)
    return run
