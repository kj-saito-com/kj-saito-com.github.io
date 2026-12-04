"""備品申請アプリを起動する。

使い方：python start.py（止めるときは Ctrl+C）
"""
import os
import sys

from waitress import create_server

from bihin import log
from bihin.web import create_app


def main():
    host = os.environ.get("HOST", "127.0.0.1")   # コンテナの外から届くようにするときは 0.0.0.0
    port = int(os.environ.get("PORT", "8000"))
    app = create_app()
    try:
        server = create_server(app, host=host, port=port)
    except OSError as error:
        log.start("ERROR", event="listen_failed", address=f"{host}:{port}", errno=error.errno)
        sys.exit(1)
    log.start("INFO", event="listening", address=f"{host}:{port}", pid=os.getpid(),
              session_store=app.config["SESSION_STORE"], request_list=app.config["REQUEST_LIST"])
    server.run()
    log.start("INFO", event="stopped")


if __name__ == "__main__":
    main()
