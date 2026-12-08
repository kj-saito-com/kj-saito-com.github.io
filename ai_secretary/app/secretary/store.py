"""秘書アプリの保存先（SQLite）。

- 確定した予定（State）：schedule 表。主催者が確定した、いまの予定の値。1つの集まりに1行
- 履歴（Memory）：conversations 表と messages 表。あとから読み返せる、会話の記録
- 実行記録：records 表。質問ごとに、検索した資料・送った文章・モデルの出力を残す

ファイル（標準は app/data/secretary.db）に保存するので、アプリを起動し直しても残る。
「演習開始状態に戻す」（reset）で、すべて消して最初の状態にする。
"""
import json
import sqlite3
import threading
from datetime import datetime
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent.parent / 'data' / 'secretary.db'
EVENT = '土曜のボードゲーム会'

SCHEMA = """
CREATE TABLE IF NOT EXISTS schedule (
  event TEXT PRIMARY KEY,
  meet_time TEXT NOT NULL,
  evidence TEXT NOT NULL,
  confirmed_by TEXT NOT NULL,
  confirmed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS conversations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  started_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  conversation_id INTEGER NOT NULL REFERENCES conversations(id),
  role TEXT NOT NULL,
  text TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS records (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  conversation_id INTEGER,
  body TEXT NOT NULL
);
"""


def now():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


class Store:
    def __init__(self, path=DEFAULT_DB):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # FastAPI は別々のスレッドから呼ぶので、1つの接続を鍵で守って使う
        self._db = sqlite3.connect(self.path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        self._generation = 0
        with self._lock, self._db:
            self._db.executescript(SCHEMA)

    def close(self):
        self._db.close()

    # ---------- 確定した予定（State） ----------
    def schedule(self, event=EVENT):
        """確定した予定を返す。未登録なら None"""
        with self._lock:
            row = self._db.execute('SELECT * FROM schedule WHERE event = ?', (event,)).fetchone()
        return dict(row) if row else None

    def confirm(self, meet_time, evidence, confirmed_by='あなた（主催者）', event=EVENT):
        """主催者が予定を確定する（いまの値を置き換える）"""
        with self._lock, self._db:
            self._db.execute(
                'INSERT INTO schedule (event, meet_time, evidence, confirmed_by, confirmed_at) VALUES (?, ?, ?, ?, ?) '
                'ON CONFLICT(event) DO UPDATE SET meet_time = excluded.meet_time, evidence = excluded.evidence, '
                'confirmed_by = excluded.confirmed_by, confirmed_at = excluded.confirmed_at',
                (event, meet_time, evidence, confirmed_by, now()))
        return self.schedule(event)

    # ---------- 履歴（Memory） ----------
    def new_conversation(self):
        with self._lock, self._db:
            cur = self._db.execute('INSERT INTO conversations (started_at) VALUES (?)', (now(),))
        return cur.lastrowid

    def current_conversation(self):
        """いちばん新しい会話。まだなければ作る（探すのと作るのを、1つの鍵の中で行う）"""
        with self._lock, self._db:
            row = self._db.execute('SELECT id FROM conversations ORDER BY id DESC LIMIT 1').fetchone()
            if row:
                return row['id']
            return self._db.execute('INSERT INTO conversations (started_at) VALUES (?)', (now(),)).lastrowid

    def generation(self):
        """演習開始状態に戻した回数。質問の途中で戻されたかを見分けるのに使う"""
        return self._generation

    def save_exchange(self, generation, conversation_id, question, answer, record):
        """質問と答えと実行記録を、まとめて保存する。質問の途中で演習開始状態に戻していたら、保存しない（False）"""
        with self._lock, self._db:
            if generation != self._generation:
                return False
            ts = now()
            self._db.execute('INSERT INTO messages (conversation_id, role, text, created_at) VALUES (?, ?, ?, ?)',
                             (conversation_id, 'user', question, ts))
            if answer is not None:
                self._db.execute('INSERT INTO messages (conversation_id, role, text, created_at) VALUES (?, ?, ?, ?)',
                                 (conversation_id, 'assistant', answer, ts))
            cur = self._db.execute('INSERT INTO records (conversation_id, body) VALUES (?, ?)',
                                   (conversation_id, json.dumps(record, ensure_ascii=False)))
        return cur.lastrowid

    def add_message(self, conversation_id, role, text):
        with self._lock, self._db:
            self._db.execute('INSERT INTO messages (conversation_id, role, text, created_at) VALUES (?, ?, ?, ?)',
                             (conversation_id, role, text, now()))

    def conversations(self):
        """会話ごとに、メッセージを並べて返す（新しい会話が先）"""
        with self._lock:
            convs = [dict(r) for r in self._db.execute('SELECT * FROM conversations ORDER BY id DESC')]
            for c in convs:
                c['messages'] = [dict(m) for m in self._db.execute(
                    'SELECT role, text, created_at FROM messages WHERE conversation_id = ? ORDER BY id', (c['id'],))]
        return convs

    # ---------- 実行記録 ----------
    def add_record(self, conversation_id, record):
        with self._lock, self._db:
            cur = self._db.execute('INSERT INTO records (conversation_id, body) VALUES (?, ?)',
                                   (conversation_id, json.dumps(record, ensure_ascii=False)))
        return cur.lastrowid

    def records(self):
        with self._lock:
            rows = self._db.execute('SELECT id, conversation_id, body FROM records ORDER BY id DESC').fetchall()
        return [dict(json.loads(r['body']), id=r['id'], conversation_id=r['conversation_id']) for r in rows]

    # ---------- 演習開始状態に戻す ----------
    def reset(self):
        with self._lock, self._db:
            for table in ('records', 'messages', 'conversations', 'schedule'):
                self._db.execute(f'DELETE FROM {table}')
            self._db.execute("DELETE FROM sqlite_sequence")
            self._generation += 1
