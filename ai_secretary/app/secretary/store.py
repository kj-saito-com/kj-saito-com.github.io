"""秘書アプリの保存先（SQLite）。

- 確定した予定（State）：schedule 表。主催者が確定した、いまの予定の値。1つの集まりに1行
- 履歴（Memory）：conversations 表と messages 表。あとから読み返せる、会話の記録
- 実行記録：records 表。質問ごとに、検索した資料・送った文章・モデルの出力を残す
- 変更案：proposals 表。モデルが出した予定の変更案と、その結末（確認待ち・取り消し・保存成功・保存失敗）
- 操作履歴：operations 表。誰が、何をして、保存はどうなったか（第3回）

ファイル（標準は app/data/secretary.db）に保存するので、アプリを起動し直しても残る。
「演習開始状態に戻す」（reset）で、すべて消して最初の状態にする。
"""
import json
import secrets
import sqlite3
import threading
from datetime import datetime
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent.parent / 'data' / 'secretary.db'
EVENT = '土曜のボードゲーム会'
USER = 'あなた（主催者）'
MODEL = '秘書（モデル）'
APP = '秘書アプリ'

# 演習開始状態。第2回は未登録から、第3回は「15:00 で確定済み」から始める
STARTS = {
    'day2': None,
    'day3': {'meet_time': '15:00', 'evidence': 'change-notice'},
    # 第4回：同じ頼みごとを、3つの始まりの状態で試す
    'day4-15': {'meet_time': '15:00', 'evidence': 'change-notice'},
    'day4-none': None,
    'day4-16': {'meet_time': '16:00', 'evidence': '変更案 #1 の確定'},
}


class ProposalError(Exception):
    """変更案を確定・取り消しできないとき。画面には、この文をそのまま出す"""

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
CREATE TABLE IF NOT EXISTS proposals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  event TEXT NOT NULL,
  request TEXT NOT NULL,
  before_time TEXT NOT NULL,
  after_time TEXT NOT NULL,
  status TEXT NOT NULL,
  token TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS operations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  at TEXT NOT NULL,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  result TEXT NOT NULL,
  saved_time TEXT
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

    def _write_schedule(self, meet_time, evidence, confirmed_by, event=EVENT):
        self._db.execute(
            'INSERT INTO schedule (event, meet_time, evidence, confirmed_by, confirmed_at) VALUES (?, ?, ?, ?, ?) '
            'ON CONFLICT(event) DO UPDATE SET meet_time = excluded.meet_time, evidence = excluded.evidence, '
            'confirmed_by = excluded.confirmed_by, confirmed_at = excluded.confirmed_at',
            (event, meet_time, evidence, confirmed_by, now()))

    def _saved_time(self, event=EVENT):
        row = self._db.execute('SELECT meet_time FROM schedule WHERE event = ?', (event,)).fetchone()
        return row['meet_time'] if row else None

    def _log(self, actor, action, result):
        self._db.execute('INSERT INTO operations (at, actor, action, result, saved_time) VALUES (?, ?, ?, ?, ?)',
                         (now(), actor, action, result, self._saved_time()))

    def confirm(self, meet_time, evidence, confirmed_by=USER, event=EVENT):
        """主催者が予定を確定する（いまの値を置き換える）"""
        with self._lock, self._db:
            self._write_schedule(meet_time, evidence, confirmed_by, event)
            self._log(confirmed_by, f'予定を確定する（集合 {meet_time}）', '保存成功')
        return self.schedule(event)

    # ---------- 変更案と操作履歴（第3回） ----------
    def operations(self):
        with self._lock:
            return [dict(r) for r in self._db.execute('SELECT * FROM operations ORDER BY id')]

    def log(self, actor, action, result, generation=None):
        """操作履歴に1行足す。generation を渡したときは、その間に演習開始状態に戻していたら足さない"""
        with self._lock, self._db:
            if generation is not None and generation != self._generation:
                return False
            self._log(actor, action, result)
            return True

    def proposals(self):
        """変更案（新しいものが先）。確定に使う合言葉（token）は返さない"""
        with self._lock:
            rows = self._db.execute('SELECT * FROM proposals ORDER BY id DESC').fetchall()
        return [{k: r[k] for k in r.keys() if k != 'token'} for r in rows]

    def propose(self, request, after_time, generation=None, expected_before=None, actor=MODEL, action=None, event=EVENT):
        """モデルが出した変更案を「確認待ち」として残す。予定はまだ変えない。
        確定に使う合言葉（token）を作り、画面にだけ返す（モデルには渡さない）。
        generation：頼みごとを受けたときの世代。モデルを待つ間に演習開始状態に戻していたら、残さない"""
        with self._lock, self._db:
            if generation is not None and generation != self._generation:
                raise ProposalError('モデルの答えを待つ間に、演習開始状態に戻したので、この変更案は残しませんでした')
            before = self._saved_time(event)
            if expected_before is not None and before != expected_before:
                raise ProposalError(f'変更案を頼んだあとで、予定が {expected_before} から {before or "未登録"} に変わりました。'
                                    'もう一度頼んでください')
            if before is None:
                raise ProposalError('確定した予定がまだないので、変更案は出せません')
            if before == after_time:
                raise ProposalError(f'いまの予定も {before} なので、変える必要がありません')
            token = secrets.token_urlsafe(16)
            cur = self._db.execute(
                'INSERT INTO proposals (event, request, before_time, after_time, status, token, created_at) '
                'VALUES (?, ?, ?, ?, ?, ?, ?)', (event, request, before, after_time, '確認待ち', token, now()))
            # 第3回はモデルが変更案を出し、第4回はアプリが条件を確かめてから作る。作った主体を、そのまま残す
            self._log(actor, action or f'変更案を出す（集合 {before} → {after_time}）', '確認待ち。保存していない')
        return {'id': cur.lastrowid, 'event': event, 'request': request, 'before_time': before,
                'after_time': after_time, 'status': '確認待ち', 'token': token}

    def _pending(self, proposal_id, token):
        row = self._db.execute('SELECT * FROM proposals WHERE id = ?', (proposal_id,)).fetchone()
        if row is None:
            raise ProposalError('その変更案はありません')
        if not secrets.compare_digest(row['token'], token or ''):
            raise ProposalError('画面の確定ボタンからの操作ではないので、受け付けません')
        if row['status'] != '確認待ち':
            raise ProposalError(f'この変更案は、もう「{row["status"]}」です')
        return row

    def cancel(self, proposal_id, token):
        with self._lock, self._db:
            row = self._pending(proposal_id, token)
            self._db.execute("UPDATE proposals SET status = '取り消し' WHERE id = ?", (proposal_id,))
            self._log(USER, f'変更案を取り消す（集合 {row["before_time"]} → {row["after_time"]}）', '取り消し。保存していない')
        return dict(self._proposal(proposal_id))

    def approve(self, proposal_id, token, simulate_failure=False):
        """主催者の確定を確かめてから保存する。simulate_failure は教材用の再現：書き込んだあとで失敗させ、元に戻す"""
        with self._lock:
            try:
                with self._db:
                    row = self._pending(proposal_id, token)
                    if self._saved_time(row['event']) != row['before_time']:
                        raise ProposalError('変更案を出したあとで、予定が変わっています。もう一度、変更案を出してください')
                    self._log(USER, f'変更案を確定する（集合 {row["before_time"]} → {row["after_time"]}）', '確定の操作を受け付けた')
            except sqlite3.Error as e:
                # 確定の操作も残せなかった。保存もしていない
                return dict(self._proposal_unlocked(proposal_id), error=f'保存先に書き込めませんでした：{e}',
                            logged=False)
            error, logged = None, True
            try:
                # 予定の書き込み・変更案の状態・成功の履歴を、1つのトランザクションで行う（どれかだけが残らない）
                with self._db:
                    self._write_schedule(row['after_time'], f'変更案 #{proposal_id} の確定', USER, row['event'])
                    self._db.execute("UPDATE proposals SET status = '保存成功' WHERE id = ?", (proposal_id,))
                    self._log(APP, f'予定を保存する（集合 {row["after_time"]}）', '保存成功')
                    if simulate_failure:
                        raise sqlite3.OperationalError('教材用の再現：保存先に書き込めませんでした')
            except sqlite3.Error as e:
                error = str(e)
                try:
                    with self._db:  # 書き込みは元に戻った。失敗したことだけを残す
                        self._db.execute("UPDATE proposals SET status = '保存失敗' WHERE id = ?", (proposal_id,))
                        self._log(APP, f'予定を保存する（集合 {row["after_time"]}）', f'保存失敗：{error}')
                except sqlite3.Error:
                    logged = False  # 失敗したことも、履歴に残せなかった
            result = dict(self._proposal_unlocked(proposal_id), error=error, logged=logged)
            if error and not logged:
                result['status'] = '保存失敗（履歴にも残せなかった）'
        return result

    def _proposal_unlocked(self, proposal_id):
        r = self._db.execute('SELECT * FROM proposals WHERE id = ?', (proposal_id,)).fetchone()
        return {k: r[k] for k in r.keys() if k != 'token'}

    def _proposal(self, proposal_id):
        with self._lock:
            return self._proposal_unlocked(proposal_id)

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

    def save_exchange(self, generation, conversation_id, question, answer, record, operation=None):
        """質問と答えと実行記録（と操作履歴の1行）を、まとめて保存する。質問の途中で演習開始状態に戻していたら、保存しない（False）"""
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
            if operation:
                self._log(*operation)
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

    def add_record_if(self, generation, record, conversation_id=None):
        """世代が変わっていなければ（演習開始状態に戻していなければ）、実行記録を足す。戻していたら False"""
        with self._lock, self._db:
            if generation != self._generation:
                return False
            cur = self._db.execute('INSERT INTO records (conversation_id, body) VALUES (?, ?)',
                                   (conversation_id, json.dumps(record, ensure_ascii=False)))
        return cur.lastrowid

    def records(self):
        with self._lock:
            rows = self._db.execute('SELECT id, conversation_id, body FROM records ORDER BY id DESC').fetchall()
        return [dict(json.loads(r['body']), id=r['id'], conversation_id=r['conversation_id']) for r in rows]

    # ---------- 演習開始状態に戻す ----------
    def reset(self, start='day2'):
        """演習開始状態に戻す。start は STARTS の名前（第3回は「15:00 で確定済み」から）"""
        if start not in STARTS:
            raise ValueError(f'演習開始状態の指定が違います：{start}')
        with self._lock, self._db:
            for table in ('records', 'messages', 'conversations', 'schedule', 'proposals', 'operations'):
                self._db.execute(f'DELETE FROM {table}')
            self._db.execute("DELETE FROM sqlite_sequence")
            self._generation += 1
            seed = STARTS[start]
            if seed:
                self._write_schedule(seed['meet_time'], seed['evidence'], USER)
                self._log(USER, f'予定を確定する（集合 {seed["meet_time"]}。演習開始状態）', '保存成功')
