"""教材の資料とモデルへの指示を読む。

公開版のページと同じファイル（ai_secretary/_data）を読むので、資料の文面は1か所だけで直せばよい。
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / '_data'
DAYS = ['月曜', '火曜', '水曜', '木曜', '金曜', '土曜', '日曜']


def load_documents():
    return json.loads((DATA / 'documents.json').read_text(encoding='utf-8'))


def load_prompt():
    return json.loads((DATA / 'prompt.json').read_text(encoding='utf-8'))


def time_key(label):
    """「水曜 18:00」を、並べられる値 (2, '18:00') にする"""
    day, clock = label.split()
    return DAYS.index(day), clock.zfill(5)


# 資料の取り込み（索引を作る）の条件。教材の記録A・B と同じ時点を選べる
INDEXES = {
    'wednesday': {'label': '水曜 21:00 の索引（木曜の取り込みが反映されていない）', 'built_at': '水曜 21:00'},
    'latest': {'label': '金曜 20:50 の索引（取り込み直したあと）', 'built_at': '金曜 20:50'},
    'friday-late': {'label': '金曜 22:00 の索引（会場のお知らせを取り込んだあと。第3回）', 'built_at': '金曜 22:00'},
}


def listed_documents(index_id, documents=None):
    """記録の「検索対象」に並べる資料。あとから届く資料（arrives_late）は、その索引に入っているときだけ並べる
    （まだ届いていない資料を「入っていない」と見せないため）"""
    documents = load_documents() if documents is None else documents
    inside = index_documents(index_id, documents)
    return [d for d in documents if d in inside or not d.get('arrives_late')]


def index_documents(index_id, documents=None):
    """その時点の索引に入っている資料（索引を作った時刻より前に届いたもの）を返す"""
    documents = load_documents() if documents is None else documents
    built = time_key(INDEXES[index_id]['built_at'])
    return [d for d in documents if time_key(d['posted']) <= built]
