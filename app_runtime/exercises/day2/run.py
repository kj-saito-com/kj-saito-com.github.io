"""2人が同時に件数を見たときの動きを、いつも同じ順で再現する。

使い方（演習のフォルダで）：
  python day2/run.py field      条件を、共有の部品のフィールドに入れる案
  python day2/run.py argument   条件を、引数で渡す案

このプログラムの中でアプリを起動し、佐藤さんと鈴木さんの役として、2つのリクエストを送る。
実際には、2つの処理がどの順に進むかは、そのときしだい。ここでは、次の順になるように待ち合わせる。
  1 佐藤さんの処理が条件を受け取る → 2 鈴木さんの処理が条件を受け取る → 3 佐藤さんが数える → 4 鈴木さんが数える
"""
import os
import secrets
import sys
import threading
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, g, request  # noqa: E402
from waitress import create_server  # noqa: E402

import counter_argument  # noqa: E402
import counter_field  # noqa: E402
from status import LABELS  # noqa: E402
from bihin import log  # noqa: E402
from bihin.request_list import FixedRequestList  # noqa: E402

USERS = {"sato": ("佐藤さん", "pending"), "suzuki": ("鈴木さん", "approved")}


class Turns:
    """決めた順に1つずつ進める。順番が来るまで、その処理のスレッドを待たせる。"""

    ORDER = [("sato", "receive"), ("suzuki", "receive"), ("sato", "count"), ("suzuki", "count")]

    def __init__(self):
        self._next = 0
        self._changed = threading.Condition()

    def begin(self, user, step):
        mine = self.ORDER.index((user, step))
        with self._changed:
            if not self._changed.wait_for(lambda: self._next == mine, timeout=10):
                raise TimeoutError(f"{user} の {step} の順番が来ない")

    def end(self):
        with self._changed:
            self._next += 1
            self._changed.notify_all()


def create_app(mode):
    app = Flask(__name__)
    turns = Turns()
    # 部品は、ここで1つだけ作る。どのリクエストの処理からも、同じものを使う
    module = counter_field if mode == "field" else counter_argument
    counter = module.RequestCounter(FixedRequestList())

    def record(event, **fields):
        log.app("INFO", event=event, thread=threading.current_thread().name, counter=hex(id(counter)), **fields)

    @app.before_request
    def assign_request_id():
        g.request_id = secrets.token_hex(4)

    @app.after_request
    def record_access(response):
        response.headers["X-Request-ID"] = g.request_id
        log.access(request.method, request.path, response.status_code, None)
        turns.end()   # 「数える」の順番は、アクセスログを出すまでを1つとする
        return response

    @app.get("/count")
    def show_count():
        status = request.args["status"]
        user = request.headers["X-Demo-User"]   # 待ち合わせの順番を決めるためだけに使う

        turns.begin(user, "receive")
        if mode == "field":
            counter.set_status(status)            # 部品のフィールドに入れる
        record("status_received", status=status)
        turns.end()

        turns.begin(user, "count")
        if mode == "field":
            used, number = counter.status, counter.count()     # フィールドから読んで数える
        else:
            used, number = status, counter.count(status)       # 引数で渡して数える
        record("counted", status=used, number=number)
        return str(number)

    return app


# このパソコンの中だけの通信なので、会社のプロキシの設定があっても使わない
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def send(url, user, answers):
    http_request = urllib.request.Request(f"{url}/count?status={USERS[user][1]}", headers={"X-Demo-User": user})
    with opener.open(http_request, timeout=30) as response:
        answers[user] = (response.headers["X-Request-ID"], response.read().decode())


def main():
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")   # 結果をファイルに書き出しても、文字化けしないように
    if sys.argv[1:] not in (["field"], ["argument"]):
        sys.exit("使い方：python day2/run.py field または python day2/run.py argument")
    server = create_server(create_app(sys.argv[1]), host="127.0.0.1", port=0)   # 空いているポートを使う
    threading.Thread(target=server.run, daemon=True).start()
    url = f"http://127.0.0.1:{server.effective_port}"
    log.start("INFO", event="listening", pid=os.getpid())

    answers = {}
    clients = [threading.Thread(target=send, args=(url, user, answers)) for user in USERS]
    for client in clients:
        client.start()
    for client in clients:
        client.join()

    print("\n画面に出た結果")
    for user, (name, status) in USERS.items():
        request_id, number = answers[user]
        print(f"  {name}（リクエスト ID：{request_id}）：{status}（{LABELS[status]}）を選んだ → {number}件")


if __name__ == "__main__":
    main()
