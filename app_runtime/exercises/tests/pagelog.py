"""ページに載せたログを、実行結果と比べるための部品。

ページでは、<!-- log-check: 条件の名前 インスタンス --> の次のコードブロックに、ログを載せる。
毎回変わる時刻・リクエスト ID・プロセスの番号・スレッドの名前・部品の番号は、比べる前に、出てきた順の番号に置き換える。
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent.parent


def normalize(text):
    def number(pattern):
        """同じ値は同じ番号に、違う値は違う番号にする。"""
        nonlocal text
        found = {}
        text = re.sub(pattern, lambda m: f"{m[1]}{found.setdefault(m[2], len(found) + 1)}", text)

    text = re.sub(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}", "TIME", text)
    text = re.sub(r"pid=\d+", "pid=N", text)
    number(r"(request_id=|リクエスト ID：)([0-9a-f]{8})")
    number(r"(thread=)(\S+)")
    number(r"(counter=)(\S+)")
    return text.strip()


def blocks(page):
    """ページの中の (名前, 置き換えたログ) を返す。"""
    text = (SITE / page).read_text(encoding="utf-8")
    found = re.findall(r"<!-- log-check: (.+?) -->\s*```\w*\n(.*?)```", text, re.S)
    assert len(found) == text.count("log-check:"), f"{page}: log-check の次に、コードブロックがない"
    return [(name, normalize(block)) for name, block in found]
