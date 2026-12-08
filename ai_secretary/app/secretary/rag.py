"""検索（Retrieval）と、モデルに送る文章を作る。"""
import re

STRIP = re.compile(r'[\s、。，．？！?!「」（）()]')
# モデルは [資料 2] や［資料２］のように、空白や全角を混ぜて書くことがある
CITATION = re.compile(r'[\[［]\s*資料\s*([0-9０-９]+)\s*[\]］]')
STATE_CITATION = re.compile(r'[\[［]\s*確定した予定\s*[\]］]')


def schedule_line(schedule, documents):
    """モデルに送る文章の【確定した予定】の行。schedule は保存した予定（未登録なら None）"""
    if schedule is None:
        return '【確定した予定】土曜のボードゲーム会：未登録（秘書アプリで、まだ確定していない）'
    titles = {d['id']: d['title'] for d in documents}
    evidence = titles.get(schedule['evidence'], schedule['evidence'])
    return f"【確定した予定】土曜のボードゲーム会：集合 {schedule['meet_time']}（{schedule['confirmed_by']}が確定。根拠：{evidence}）"


def bigrams(text):
    """記号と空白を除き、2文字ずつの並びの集まりにする（「土曜の」→ {「土曜」「曜の」}）"""
    text = STRIP.sub('', text)
    return {text[i:i + 2] for i in range(len(text) - 1)}


def search(question, documents, k=2):
    """質問と資料で、重なる2文字の並びの数を数え、多い順に上位 k 件を返す"""
    q = bigrams(question)
    scored = [(len(q & bigrams(d["body"])), d) for d in documents]
    scored = [s for s in scored if s[0] > 0]
    scored.sort(key=lambda s: s[0], reverse=True)
    return scored[:k]


def build_prompt(instructions, question, documents, state_line):
    """モデルに送る文章：指示、確定した予定、番号を付けた資料、質問の順につなぐ"""
    parts = [instructions, state_line]
    for i, d in enumerate(documents, 1):
        parts.append(f"[資料{i}] {d['sender']}・{d['posted']}\n{d['body']}")
    parts.append(f"質問：{question}")
    return "\n\n".join(parts)


def split_citations(output, documents):
    """モデルの出力から [資料N] と [確定した予定] を取り出し、答えの文と、引用元に分ける。
    送っていない番号（[資料9] など）は、引用元にせず、unknown に入れて返す。
    引用元は、資料（dict）か、確定した予定を表す文字列 'state' の並び。"""
    cited, unknown = [], []
    if STATE_CITATION.search(output):
        cited.append('state')
    for n in CITATION.findall(output):
        i = int(n)  # int は全角の数字も読める
        if 1 <= i <= len(documents):
            if documents[i - 1] not in cited:
                cited.append(documents[i - 1])
        elif n not in unknown:
            unknown.append(n)
    answer = STATE_CITATION.sub('', CITATION.sub('', output)).strip()
    return answer, cited, unknown
