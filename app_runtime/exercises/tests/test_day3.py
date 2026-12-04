"""Day 3 のテスト：値がいつ読まれるかと、ブラウザに何が届くかを、ページに載せた記録と比べる。（Node.js が要る）"""
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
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


class Day3Test(unittest.TestCase):
    def setUp(self):
        # 演習のフォルダの web/dist を上書きしないように、一時フォルダへ写して動かす
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copy(ROOT / "start.py", self.root)
        for name in ("bihin", "web"):
            shutil.copytree(ROOT / name, self.root / name, ignore=shutil.ignore_patterns("dist", "__pycache__"))

    def build(self, *plan, **values):
        subprocess.run(["node", "web/build.mjs", *plan], cwd=self.root, env=env(**values),
                       stdout=subprocess.DEVNULL, check=True)

    def status(self, path):
        try:
            with self.opener.open(f"http://127.0.0.1:{self.port}{path}", timeout=10) as response:
                return response.status
        except urllib.error.HTTPError as error:
            error.close()
            return error.code

    def start(self, **values):
        """アプリを起動し、待ち受けと設定の行を読む。"""
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.process = subprocess.Popen([sys.executable, "-u", "start.py"], cwd=self.root,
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
        self.build(ENV_LABEL="TEST1")
        log = self.start(ENV_LABEL="TEST2")
        self.assertEqual(self.title(), pages["day3 title"])
        self.assertEqual(self.get("/assets/env-label.js").strip(), pages["day3 before"])
        log = normalize(log + self.read_log(2)).replace(f":{self.port} ", ":8000 ")
        self.assertEqual(log, pages["day3 log"])
        # 起動したまま、ビルドだけをやり直す
        self.build(ENV_LABEL="TEST2")
        self.assertEqual(self.title(), pages["day3 after-title"])
        self.assertEqual(self.get("/assets/env-label.js").strip(), pages["day3 after"])
        self.assertEqual(normalize(self.read_log(2)), pages["day3 after-log"])

    def test_what_reaches_the_browser(self):
        pages = dict(blocks("day3.md"))
        self.build("a", ENV_LABEL="TEST2", CATALOG_API_KEY=KEY)
        self.start(ENV_LABEL="TEST2", CATALOG_API_KEY=KEY)
        # 案A：配ったファイルに、キーが入っている
        self.assertTrue(self.get("/assets/suggest-a.js").startswith(pages["day3 key"]))
        self.assertIn(KEY, pages["day3 key"])
        self.assertEqual(self.status("/assets/suggest-b.js"), 404)
        # 案B：案Aのファイルは、もう配られない。キーはサーバーだけが持つ
        self.build("b", ENV_LABEL="TEST2")
        self.assertEqual(self.status("/assets/suggest-a.js"), 404)
        self.assertEqual([p.name for p in sorted((self.root / "web/dist").iterdir())], ["env-label.js", "suggest-b.js"])
        # ログインしていないと使えない。届くのは品名だけ
        path = "/item-names?" + urllib.parse.urlencode({"q": "モニター"})
        self.assertEqual(self.status(path), 401)
        self.get("/login", urllib.parse.urlencode({"user_id": "sato", "password": "demo"}).encode())
        names = self.get(path)
        self.assertEqual(names.strip(), pages["day3 names"])
        for text in (names, self.get("/suggest"), self.get("/assets/suggest-b.js"), self.get("/assets/env-label.js")):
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
