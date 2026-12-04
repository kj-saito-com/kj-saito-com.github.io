#!/usr/bin/env python3
"""Day 4 の2つの設定を、実際のコンテナで確かめる（Docker が必要。標準ライブラリだけで動く）。

使い方：python tests/check_day4.py [繰り返す回数]

同じ操作（ログイン → 一覧）を送り、接続先が localhost なら失敗し、db なら一覧が返ることを確かめる。
ページに載せたログは、時刻・ID を除いて、同じ行が同じ順に出ることを確かめる（「（途中を省略）」のところは飛ばす）。
終わったら、コンテナと DB の中身を消す。
"""
import http.cookiejar
import json
import sys
import urllib.request

import check_day5
from check_day5 import EXERCISES, NoRedirect, read_log, send
from pagelog import blocks, normalize

check_day5.COMPOSE_DIR = EXERCISES / "day4"
compose = check_day5.compose
OMITTED = "（途中を省略）"

# 設定の名前 → 一覧の応答コード
EXPECTED = {"1-localhost": 500, "2-changed": 200}


def run(name):
    compose("down", "--volumes")
    compose("--env-file", f"settings/{name}.env", "up", "--detach", "--build", "--wait")
    opener = urllib.request.build_opener(NoRedirect, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    send(opener, "/login")
    login = send(opener, "/login", {"user_id": "sato", "password": "demo"})
    assert login.status == 200 and "ログインしました" in login.read().decode(), f"{name}: ログインの応答 {login.status}"
    page = send(opener, "/requests")
    body = page.read().decode()
    assert page.status == EXPECTED[name], f"{name}: 一覧の応答 {page.status}"
    assert ("8件" if page.status == 200 else "画面を表示できませんでした") in body, f"{name}: 一覧の画面が違う"

    log = read_log("app")
    request_id = f"request_id={page.headers['X-Request-ID']} "
    assert log[-1].endswith(f"GET /requests {page.status}") and request_id in log[-1], f"{name}: {log[-1]}"
    failed = [line for line in log if "event=unhandled_error" in line]
    assert [request_id in line for line in failed] == ([True] if page.status == 500 else []), f"{name}: {failed}"

    # どちらの設定でも、DB のコンテナは正常に動いている
    states = [json.loads(line) for line in compose("ps", "--format", "json").splitlines() if line.startswith("{")]
    assert {s["Service"]: s["Health"] for s in states} == {"app": "healthy", "db": "healthy"}, states
    return normalize("\n".join(log)).splitlines()


def main():
    times = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    shown = dict(blocks("day4.md"))
    assert set(shown) == {f"day4 {name}" for name in EXPECTED}, set(shown)
    try:
        for name in list(EXPECTED) * times:
            actual = run(name)
            rest = iter(actual)
            page = shown[f"day4 {name}"].splitlines()
            for line in page:
                assert line.strip() == OMITTED or line in rest, f"{name}: ページのこの行が、この順に出ていない：{line}\n" + "\n".join(actual)
            assert OMITTED in "".join(page) or page == actual, f"{name}: ページのログと違う\n" + "\n".join(actual)
            print(f"OK  {name}：一覧は {EXPECTED[name]}。day4.md に載せたログと同じ", flush=True)
    finally:
        compose("down", "--volumes")


if __name__ == "__main__":
    main()
