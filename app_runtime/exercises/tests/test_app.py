"""備品申請アプリのテスト（Day 1〜3 の動かし方：1プロセス・固定データ・セッションはメモリ）。

使い方：exercises フォルダで python -m unittest discover tests
"""
import contextlib
import io
import json
import os
import re
import socket
import subprocess
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for name in ("DB_HOST", "SESSION_STORE", "INSTANCE", "ENV_LABEL", "CATALOG_API_KEY"):
    os.environ.pop(name, None)

from bihin.web import create_app  # noqa: E402
from pagelog import blocks, normalize  # noqa: E402


class AppTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def send(self, method, path, **kwargs):
        """リクエストを1つ送り、応答と、そのとき出たログの行を返す。"""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            response = self.client.open(path, method=method, **kwargs)
        return response, out.getvalue().splitlines()

    def login(self, password="demo"):
        return self.send("POST", "/login", data={"user_id": "sato", "password": password})

    def test_login_then_list(self):
        login, login_log = self.login()
        self.assertEqual(login.status_code, 200)
        self.assertIn("ログインしました", login.text)
        page, list_log = self.send("GET", "/requests")
        self.assertEqual(page.status_code, 200)
        self.assertIn("8件", page.text)
        # ログインと一覧は別のリクエスト。応答の ID で、それぞれのログを探せる
        ids = [r.headers["X-Request-ID"] for r in (login, page)]
        self.assertNotEqual(*ids)
        for request_id, lines in zip(ids, (login_log, list_log)):
            self.assertTrue(all(f"request_id={request_id}" in line for line in lines), lines)
        self.assertRegex(list_log[0], r"\[app\] INFO instance=local \S+ event=session_lookup cookie=present result=found$")
        self.assertRegex(list_log[1], r"\[access\] INFO instance=local \S+ GET /requests 200$")

    def test_list_without_login(self):
        page, lines = self.send("GET", "/requests")
        self.assertEqual((page.status_code, page.headers["Location"]), (302, "/login"))
        self.assertIn("cookie=absent result=not_found", lines[0])
        self.assertTrue(lines[1].endswith("GET /requests 302 location=/login"))

    def test_wrong_password(self):
        page, lines = self.login("wrong")
        self.assertEqual(page.status_code, 401)
        self.assertIn("event=login_failed", lines[0])
        self.assertNotIn("Set-Cookie", page.headers)

    def test_filter_and_logout(self):
        self.login()
        for status, count in (("承認待ち", 5), ("承認済み", 2), ("差し戻し", 1)):
            page, _ = self.send("GET", "/requests", query_string={"status": status})
            self.assertIn(f"<strong>{count}件</strong>", page.text)
        self.assertEqual(self.send("POST", "/logout")[0].status_code, 303)
        self.assertEqual(self.send("GET", "/requests")[0].status_code, 302)

    def test_secret_values_are_not_logged(self):
        login, lines = self.login()
        session_id = re.search(r"session_id=([^;]+)", login.headers["Set-Cookie"]).group(1)
        lines += self.send("GET", "/requests")[1]
        self.assertFalse([line for line in lines if session_id in line or "demo" in line])

    def test_init_sql_has_the_same_data(self):
        fixed = [tuple(str(v) for v in row.values())
                 for row in json.loads((ROOT / "bihin/requests.json").read_text(encoding="utf-8"))]
        sql = (ROOT / "db/init.sql").read_text(encoding="utf-8")
        rows = re.findall(r"^    \((\d+), '(.+?)', '(.+?)', '(.+?)', '(.+?)'\)", sql, re.M)
        self.assertEqual(rows, fixed)


class StartTest(unittest.TestCase):
    """start.py を別のプロセスとして起動し、ブラウザと同じように操作する。"""

    def start(self, port):
        process = subprocess.Popen([sys.executable, "-u", "start.py"], cwd=ROOT, env={**os.environ, "PORT": str(port)},
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        self.addCleanup(process.stdout.close)
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        return process

    def test_same_log_as_the_page(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        process = self.start(port)
        lines = [process.stdout.readline()]   # 待ち受けを始めた行が出るまで待つ
        self.assertIn("event=listening", lines[0])
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        url = f"http://127.0.0.1:{port}"
        form = urllib.parse.urlencode({"user_id": "sato", "password": "demo"}).encode()
        for path, data in (("/login", None), ("/login", form), ("/requests", None)):
            with opener.open(url + path, data, timeout=10) as response:
                self.assertEqual(response.status, 200)
        lines += [process.stdout.readline() for _ in range(5)]
        log = normalize("".join(lines)).replace(f":{port} ", ":8000 ")
        self.assertEqual(blocks("day1.md"), [("day1 local", log)])

        # 同じポートでもう1つ起動すると、待ち受けられずに終わる（演習の準備の「うまくいかないとき」）
        second = self.start(port)
        self.assertIn("event=listen_failed", second.stdout.readline())
        self.assertEqual(second.wait(timeout=10), 1)

        # 止めたら、ブラウザの接続が残っていても、同じポートで起動し直せる
        with socket.create_connection(("127.0.0.1", port)) as browser:
            browser.sendall(b"GET /login HTTP/1.1\r\nHost: localhost\r\n\r\n")
            self.assertTrue(browser.recv(100).startswith(b"HTTP/1.1 200"))
            process.kill()
            process.wait()
            self.assertIn("event=listening", self.start(port).stdout.readline())


if __name__ == "__main__":
    unittest.main()
