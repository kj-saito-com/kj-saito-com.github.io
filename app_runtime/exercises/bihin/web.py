"""備品申請アプリの画面。リクエストごとに、URL に対応する関数が Flask から呼ばれる。"""
import os
import secrets
import traceback
from pathlib import Path

from flask import Flask, g, jsonify, redirect, render_template, request, send_from_directory
from werkzeug.exceptions import HTTPException

from . import catalog, log, request_list, sessions

# 教材用のデモ利用者。実際のアプリでは、パスワードをそのままコードに書かない
DEMO_USERS = {"sato": {"password": "demo", "name": "佐藤"}}

COOKIE_NAME = "session_id"

# ブラウザに配るファイルの置き場所。web/build.mjs で作る（Day 3）
DIST = Path(__file__).resolve().parent.parent / "web/dist"


def create_app():
    app = Flask(__name__)
    app.config["SESSION_STORE"] = os.environ.get("SESSION_STORE", "memory")
    app.config["REQUEST_LIST"] = "postgres" if os.environ.get("DB_HOST") else "fixed"
    session_store = sessions.create(app.config["SESSION_STORE"])
    requests_source = (request_list.PostgresRequestList() if app.config["REQUEST_LIST"] == "postgres"
                       else request_list.FixedRequestList())

    # 環境の表示名（Day 3）。アプリの起動時に1回だけ読む
    env_label = os.environ.get("ENV_LABEL", "")
    app.config["ENV_LABEL"] = env_label
    app.json.ensure_ascii = False   # 日本語を、そのまま読める形で返す

    @app.context_processor
    def template_values():
        return {"env_label": env_label}

    @app.get("/assets/<path:name>")
    def assets(name):
        # 種類を決めておく（Windows の設定によっては、.js が JavaScript として返らないことがある）
        response = send_from_directory(DIST, name, mimetype="text/javascript", conditional=False)
        response.cache_control.no_store = True   # ブラウザに取っておかせず、開くたびに配る
        return response

    @app.before_request
    def assign_request_id():
        g.request_id = secrets.token_hex(4)   # リクエストごとに新しく付ける

    @app.after_request
    def record_access(response):
        response.headers["X-Request-ID"] = g.request_id
        response.headers["Cache-Control"] = "no-store"   # 開き直したら、必ずサーバーに問い合わせる
        log.access(request.method, request.path, response.status_code, response.headers.get("Location"))
        return response

    def current_user():
        """Cookie のセッション ID から、ログイン中の利用者 ID を調べる。ログインしていなければ None。"""
        session_id = request.cookies.get(COOKIE_NAME)
        user_id = session_store.find(session_id) if session_id else None
        log.app("INFO", event="session_lookup", cookie="present" if session_id else "absent",
                result="found" if user_id else "not_found")
        return user_id

    @app.get("/")
    def index():
        return redirect("/requests")

    @app.get("/login")
    def login_form():
        return render_template("login.html")

    @app.post("/login")
    def login():
        user_id = request.form.get("user_id", "")
        user = DEMO_USERS.get(user_id)
        if user is None or user["password"] != request.form.get("password", ""):
            log.app("WARN", event="login_failed")
            return render_template("login.html", error="利用者 ID かパスワードが違います。"), 401
        session_id = secrets.token_urlsafe(32)
        session_store.save(session_id, user_id)
        log.app("INFO", event="login_succeeded", user=user_id)
        response = app.make_response(render_template("logged_in.html", name=user["name"]))
        response.set_cookie(COOKIE_NAME, session_id, httponly=True, samesite="Lax")
        return response

    @app.get("/requests")
    def show_requests():
        user_id = current_user()
        if user_id is None:
            return redirect("/login")
        status = request.args.get("status", "")
        rows = requests_source.search(status)
        return render_template("requests.html", name=DEMO_USERS[user_id]["name"], rows=rows,
                               status=status, statuses=request_list.STATUSES)

    @app.get("/suggest")
    def suggest():
        return redirect("/login") if current_user() is None else render_template("suggest.html")

    @app.get("/item-names")
    def item_names():
        if current_user() is None:
            return jsonify(error="login_required"), 401
        items = catalog.find_items(request.args.get("q", ""))
        return jsonify([item["name"] for item in items])

    @app.post("/logout")
    def logout():
        session_id = request.cookies.get(COOKIE_NAME)
        if session_id:
            session_store.delete(session_id)
        response = redirect("/login", code=303)
        response.delete_cookie(COOKIE_NAME)
        return response

    @app.errorhandler(Exception)
    def handle_error(error):
        if isinstance(error, HTTPException):
            return error
        log.app("ERROR", detail=traceback.format_exc(), event="unhandled_error", error=type(error).__name__)
        return render_template("error.html"), 500

    return app
