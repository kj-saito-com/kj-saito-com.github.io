"""備品申請アプリを起動する。

使い方：python start.py（止めるときは Ctrl+C）
"""
import os
import socket
import sys

from waitress import create_server

from bihin import log
from bihin.web import create_app


def open_socket(host, port):
    """待ち受けるポートを取る。すでに使われていたら OSError になる。"""
    sock = socket.socket()
    # Windows では、何も指定しないと、使用中のポートでも二重に待ち受けられることがあるので、独り占めを指定する
    option = getattr(socket, "SO_EXCLUSIVEADDRUSE", socket.SO_REUSEADDR)
    sock.setsockopt(socket.SOL_SOCKET, option, 1)
    sock.bind((host, port))
    return sock


def main():
    host = os.environ.get("HOST", "127.0.0.1")   # コンテナの外から届くようにするときは 0.0.0.0
    port = int(os.environ.get("PORT", "8000"))
    app = create_app()
    try:
        sock = open_socket(host, port)
    except OSError as error:
        log.start("ERROR", event="listen_failed", address=f"{host}:{port}", errno=error.errno)
        sys.exit(1)
    server = create_server(app, sockets=[sock])
    log.start("INFO", event="listening", address=f"{host}:{port}", pid=os.getpid(),
              session_store=app.config["SESSION_STORE"], request_list=app.config["REQUEST_LIST"])
    if app.config["ENV_LABEL"]:
        log.start("INFO", event="setting", ENV_LABEL=app.config["ENV_LABEL"])
    server.run()
    log.start("INFO", event="stopped")


if __name__ == "__main__":
    main()
