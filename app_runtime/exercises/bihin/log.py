"""ログを1行ずつ、決まった形で出す。

形：時刻 [種類] 重さ instance=… request_id=… 続き
  [start]  起動ログ：どこで待ち受けているか
  [access] アクセスログ：どのリクエストを受け、何を返したか
  [app]    アプリケーションログ：処理の途中で、どんな判断や失敗があったか

Cookie・パスワード・セッション ID の値は、ログに書かない。
"""
import os
import sys
from datetime import datetime

from flask import g

INSTANCE = os.environ.get("INSTANCE", "local")


def _write(kind, level, parts, detail=""):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    line = " ".join([now, f"[{kind}]", level, f"instance={INSTANCE}", *parts])
    # 同時に動く処理の行が混ざらないように、改行まで1回で書く
    sys.stdout.write(line + "\n" + detail)
    sys.stdout.flush()


def _pairs(fields):
    return [f"{name}={value}" for name, value in fields.items()]


def start(level, **fields):
    _write("start", level, _pairs(fields))


def app(level, detail="", **fields):
    _write("app", level, [f"request_id={g.request_id}", *_pairs(fields)], detail)


def access(method, path, status, location):
    parts = [f"request_id={g.request_id}", method, path, str(status)]
    if location:
        parts.append(f"location={location}")
    _write("access", "INFO", parts)
