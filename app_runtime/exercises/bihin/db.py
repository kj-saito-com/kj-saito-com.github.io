"""PostgreSQL への接続。接続先は環境変数で決める（Day 4・5 で使う）。"""
import os


def connect():
    import psycopg   # DB を使わない Day 1〜3 では入れなくてよいように、使うときに読み込む
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME", "bihin"),
        user=os.environ.get("DB_USER", "bihin"),
        password=os.environ.get("DB_PASSWORD", "bihin"),
        connect_timeout=3,
    )
