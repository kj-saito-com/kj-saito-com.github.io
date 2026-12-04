"""Day 3 のテスト：値がいつ読まれるかと、ブラウザに何が届くかを、ページに載せた記録と比べる。（Node.js が要る）"""
import os
import re
import socket
import subprocess
import sys
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))

from pagelog import blocks, normalize  # noqa: E402

KEY = "demo-catalog-key"
NAMES = ("DB_HOST", "SESSION_STORE", "INSTANCE", "ENV_LABEL", "CATALOG_API_KEY")


def env(**values):
    return {**{k: v for k, v in os.environ.items() if k not in NAMES}, **values}


def build(**values):
    subprocess.run(["node", "web/build.mjs"], cwd=ROOT, env=env(**values), stdout=subprocess.DEVNULL, check=True)


class Day3Test(unittest.TestCase):
    def start(self, **values):
        """アプリを起動し、待ち受けと設定の行を読む。"""
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.process = subprocess.Popen([sys.executable, "-u", "start.py"], cwd=ROOT,
                                        env=env(PORT=str(self.port), **values),
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        self.addCleanup(self.process.stdout.close)
        self.addCleanup(self.process.wait)
        self.addCleanup(self.process.kill)
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        return self.read_log(2)

    def read_log(self, count):
        return "".join(self.process.stdout.readline() for _ in range(count))

    def get(self, path, data=None):
        with self.opener.open(f"http://127.0.0.1:{self.port}{path}", data, timeout=10) as response:
            return response.read().decode("utf-8")

    def title(self):
        return re.search(r"<title>.*</title>", self.get("/login"))[0]

    def test_when_the_label_is_read(self):
        pages = dict(blocks("day3.md"))
        build(ENV_LABEL="TEST1")
        log = self.start(ENV_LABEL="TEST2")
        self.assertEqual(self.title(), pages["day3 title"])
        self.assertEqual(self.get("/assets/env-label.js").strip(), pages["day3 before"])
        log = normalize(log + self.read_log(2)).replace(f":{self.port} ", ":8000 ")
        self.assertEqual(log, pages["day3 log"])
        # 起動したまま、ビルドだけをやり直す
        build(ENV_LABEL="TEST2")
        self.assertEqual(self.get("/assets/env-label.js").strip(), pages["day3 after"])
        self.assertIn("TEST2", self.title())

    def test_what_reaches_the_browser(self):
        pages = dict(blocks("day3.md"))
        build(ENV_LABEL="TEST2", CATALOG_API_KEY=KEY)
        self.start(ENV_LABEL="TEST2", CATALOG_API_KEY=KEY)
        # 案A：配ったファイルに、キーが入っている
        self.assertTrue(self.get("/assets/suggest-a.js").startswith(pages["day3 key"]))
        self.assertIn(KEY, pages["day3 key"])
        # 案B：ログインしていないと使えない。届くのは品名だけ
        path = "/item-names?" + urllib.parse.urlencode({"q": "モニター"})
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.get(path)
        self.assertEqual(error.exception.code, 401)
        error.exception.close()
        self.get("/login", urllib.parse.urlencode({"user_id": "sato", "password": "demo"}).encode())
        names = self.get(path)
        self.assertEqual(names.strip(), pages["day3 names"])
        for text in (names, self.get("/suggest"), self.get("/assets/suggest-b.js")):
            self.assertNotIn(KEY, text)
            self.assertNotIn("21800", text)

    def test_code_on_the_page(self):
        """ページに載せたコードが、演習のファイルと同じ。"""
        page = (ROOT.parent / "day3.md").read_text(encoding="utf-8")
        shown = [line.strip() for block in re.findall(r"(?<!-->\n)```(?:js|python)\n(.*?)```", page, re.S)
                 for line in block.splitlines() if line.strip() not in ("", "...")]
        files = [ROOT / "bihin/web.py", ROOT / "bihin/catalog.py", *(ROOT / "web/src").iterdir()]
        code = {line.strip() for file in files for line in file.read_text(encoding="utf-8").splitlines()}
        self.assertGreater(len(shown), 15)
        self.assertEqual([line for line in shown if line not in code], [])


if __name__ == "__main__":
    unittest.main()
