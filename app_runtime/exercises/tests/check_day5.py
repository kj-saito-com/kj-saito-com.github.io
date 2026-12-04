#!/usr/bin/env python3
"""Day 5 の3つの条件を、実際のコンテナで確かめる（Docker が必要。標準ライブラリだけで動く）。

使い方：python tests/check_day5.py [繰り返す回数]

どの条件でも、同じ入口 URL に、ログイン → 一覧 の順で送る。
ページに載せたログと、時刻・ID を除いて同じ記録になることも確かめる（pagelog.py）。
終わったら、コンテナと DB の中身を消す。
"""
import http.cookiejar
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from pagelog import blocks, normalize

EXERCISES = Path(__file__).resolve().parent.parent
COMPOSE_DIR = EXERCISES / "day5"   # check_day4.py からは day4 に替えて使う
ENTRY = "http://localhost:8090"

# 条件の名前 → 一覧を処理するインスタンス、照会の結果、応答コード、転送先
EXPECTED = {
    "1-a-b-memory": ("B", "not_found", 302, "/login"),
    "2-a-a-memory": ("A", "found", 200, None),
    "3-a-b-postgres": ("B", "found", 200, None),
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


# シェルに同じ名前の変数があると、--env-file の値より優先されるので、取り除いて動かす
ENV = {k: v for k, v in os.environ.items() if k not in ("LIST_APP", "SESSION_STORE", "DB_HOST")}


def compose(*args):
    result = subprocess.run(["docker", "compose", *args], cwd=COMPOSE_DIR, env=ENV, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, encoding="utf-8")
    if result.returncode:
        sys.exit(f"NG: docker compose {' '.join(args)}\n{result.stdout}")
    return result.stdout


def send(opener, path, form=None):
    data = urllib.parse.urlencode(form).encode() if form else None
    try:
        return opener.open(ENTRY + path, data, timeout=20)
    except urllib.error.HTTPError as error:   # 302 も、転送せずにここへ来る
        return error


def read_log(service):
    return compose("logs", "--no-log-prefix", service).splitlines()


def run(name):
    instance, lookup, status, location = EXPECTED[name]
    compose("down", "--volumes")
    compose("--env-file", f"settings/{name}.env", "up", "--detach", "--build", "--wait")
    # 新しいブラウザ状態（Cookie なし）から始める
    opener = urllib.request.build_opener(NoRedirect, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    send(opener, "/login")
    login = send(opener, "/login", {"user_id": "sato", "password": "demo"})
    body = login.read().decode()
    assert login.status == 200 and "ログインしました" in body, f"{name}: ログインの応答 {login.status}"
    page = send(opener, "/requests")
    assert (page.status, page.headers["Location"]) == (status, location), f"{name}: 一覧の応答 {page.status} {page.headers['Location']}"
    if location:   # ブラウザと同じように、転送先を続けて開く
        assert "<h1>ログイン</h1>" in send(opener, location).read().decode(), f"{name}: ログイン画面に戻っていない"
    else:
        assert "8件" in page.read().decode(), f"{name}: 一覧に8件が出ていない"

    logs = {"A": read_log("app-a"), "B": read_log("app-b")}
    login_log, page_log = ([line for line in logs["A"] + logs["B"] if f"request_id={r.headers['X-Request-ID']} " in line]
                           for r in (login, page))
    assert all("instance=A " in line for line in login_log) and len(login_log) == 2, f"{name}: {login_log}"
    assert all(f"instance={instance} " in line for line in page_log) and len(page_log) == 2, f"{name}: {page_log}"
    assert f"cookie=present result={lookup}" in page_log[0], f"{name}: {page_log}"

    saved = compose("exec", "-T", "db", "psql", "-U", "bihin", "-At", "-c", "SELECT count(*) FROM sessions").strip()
    assert saved == ("1" if "postgres" in name else "0"), f"{name}: sessions テーブルが {saved} 行"
    return {f"{name} {i}": normalize("\n".join(lines)) for i, lines in logs.items()}


def main():
    times = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    try:
        records = {}
        for name in list(EXPECTED) * times:
            for key, record in run(name).items():
                assert records.setdefault(key, record) == record, f"{key}: 前の回と記録が違う"
                print(f"OK  {key}\n{record}", flush=True)
    finally:
        compose("down", "--volumes")
    shown = dict(blocks("day5.md"))
    assert shown == records, f"day5.md に載せたログが、実行結果と違う\n--- ページ\n{shown}\n--- 実行結果\n{records}"
    print(f"OK  day5.md に載せたログ {len(shown)} か所が、実行結果と同じ（時刻と ID を除く）")


if __name__ == "__main__":
    main()
