"""備品申請の一覧を取り出す。Day 1〜3 は固定データ、Day 4・5 は PostgreSQL から読む。"""
import json
from pathlib import Path

from . import db

STATUSES = ["承認待ち", "承認済み", "差し戻し"]


class FixedRequestList:
    """アプリに付いている requests.json から読む。"""

    def __init__(self):
        path = Path(__file__).with_name("requests.json")
        self._rows = json.loads(path.read_text(encoding="utf-8"))

    def search(self, status):
        return [row for row in self._rows if status in ("", row["status"])]


class PostgresRequestList:
    """PostgreSQL の requests テーブルから読む。"""

    def search(self, status):
        with db.connect() as conn:
            rows = conn.execute(
                "SELECT request_no, item_name, applicant, status, requested_on FROM requests"
                " WHERE %(status)s = '' OR status = %(status)s ORDER BY request_no",
                {"status": status}).fetchall()
        return [{"no": no, "item": item, "applicant": applicant, "status": st, "date": date.isoformat()}
                for no, item, applicant, st, date in rows]
