"""ページに載せたログを、実行結果と比べるための部品。

ページでは、<!-- log-check: 条件の名前 インスタンス --> の次のコードブロックに、ログを載せる。
毎回変わる時刻・リクエスト ID・プロセスの番号は、比べる前に置き換える。
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent.parent


def normalize(text):
    ids = {}
    text = re.sub(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}", "TIME", text)
    text = re.sub(r"pid=\d+", "pid=N", text)
    return re.sub(r"request_id=([0-9a-f]{8})",
                  lambda m: f"request_id={ids.setdefault(m[1], len(ids) + 1)}", text).strip()


def blocks(page):
    """ページの中の (名前, 置き換えたログ) を返す。"""
    text = (SITE / page).read_text(encoding="utf-8")
    found = re.findall(r"<!-- log-check: (.+?) -->\s*```\w*\n(.*?)```", text, re.S)
    assert len(found) == text.count("log-check:"), f"{page}: log-check の次に、コードブロックがない"
    return [(name, normalize(block)) for name, block in found]
