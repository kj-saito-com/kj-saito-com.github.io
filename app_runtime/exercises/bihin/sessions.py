"""ログイン状態（セッション）の置き場所。

ブラウザの Cookie に入れるのは、セッション ID だけ。
「そのセッション ID は誰のログインか」は、サーバー側のここに置く。
どちらのクラスも、save・find・delete の使い方は同じ。
"""
from . import db


class MemorySessionStore:
    """このアプリのプロセスのメモリに置く。"""

    def __init__(self):
        self._users = {}   # セッション ID → 利用者 ID

    def save(self, session_id, user_id):
        self._users[session_id] = user_id

    def find(self, session_id):
        return self._users.get(session_id)

    def delete(self, session_id):
        self._users.pop(session_id, None)


class PostgresSessionStore:
    """PostgreSQL の sessions テーブルに置く。"""

    def save(self, session_id, user_id):
        with db.connect() as conn:
            conn.execute("INSERT INTO sessions (session_id, user_id) VALUES (%s, %s)", (session_id, user_id))

    def find(self, session_id):
        with db.connect() as conn:
            row = conn.execute("SELECT user_id FROM sessions WHERE session_id = %s", (session_id,)).fetchone()
        return row[0] if row else None

    def delete(self, session_id):
        with db.connect() as conn:
            conn.execute("DELETE FROM sessions WHERE session_id = %s", (session_id,))


def create(name):
    stores = {"memory": MemorySessionStore, "postgres": PostgresSessionStore}
    if name not in stores:
        raise ValueError(f"SESSION_STORE は memory か postgres にしてください：{name}")
    return stores[name]()
