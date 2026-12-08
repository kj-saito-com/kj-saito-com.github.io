"""検索（Retrieval）と、モデルに送る文章を作る。"""
import re

STRIP = re.compile(r'[\s、。，．？！?!「」（）()]')
# モデルは [資料 2] や［資料２］のように、空白や全角を混ぜて書くことがある
CITATION = re.compile(r'[\[［]\s*資料\s*([0-9０-９]+)\s*[\]］]')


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


def build_prompt(instructions, question, documents):
    """モデルに送る文章：指示、番号を付けた資料、質問の順につなぐ"""
    parts = [instructions]
    for i, d in enumerate(documents, 1):
        parts.append(f"[資料{i}] {d['sender']}・{d['posted']}\n{d['body']}")
    parts.append(f"質問：{question}")
    return "\n\n".join(parts)


def split_citations(output, documents):
    """モデルの出力から [資料N] を取り出し、答えの文と、引用元の資料に分ける。
    送っていない番号（[資料9] など）は、引用元にせず、unknown に入れて返す。"""
    cited, unknown = [], []
    for n in CITATION.findall(output):
        i = int(n)  # int は全角の数字も読める
        if 1 <= i <= len(documents):
            if documents[i - 1] not in cited:
                cited.append(documents[i - 1])
        elif n not in unknown:
            unknown.append(n)
    answer = CITATION.sub('', output).strip()
    return answer, cited, unknown
