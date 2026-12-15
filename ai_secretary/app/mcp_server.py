"""秘書アプリの確定した予定を、MCP で読むためのサーバー（MCP の回）。

MCP（Model Context Protocol）は、AI アプリが外のツールやデータを使うための、決まった形のやりとりです。
このサーバーは、秘書アプリと同じ SQLite のファイルを **読み取り専用** で開き、ツールを1つだけ出します。

- get_schedule：確定した予定（土曜のボードゲーム会の集合時刻）を読む。予定を変えるツールはない

使い方（MCP のクライアントが、このコマンドを起動して、標準入出力でやりとりする）:
    python mcp_server.py --db data/secretary.db

標準出力には、MCP のメッセージ（1行に1つの JSON）だけを書く。案内やエラーは標準エラー出力に書く。
外部のライブラリは使わない（標準ライブラリだけ）。
"""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_DB = HERE / 'data' / 'secretary.db'
EVENT = '土曜のボードゲーム会'
SERVER = {'name': 'secretary-schedule', 'version': '1.0.0'}
PROTOCOL_VERSIONS = ['2025-06-18', '2025-03-26', '2024-11-05']

TOOL = {
    'name': 'get_schedule',
    'title': '確定した予定を読む',
    'description': '秘書アプリに保存されている、確定した予定（集まりの集合時刻）を読みます。読むだけで、予定は変えません。',
    'inputSchema': {
        'type': 'object',
        'properties': {
            'event': {'type': 'string', 'description': '集まりの名前', 'enum': [EVENT], 'default': EVENT},
        },
        'additionalProperties': False,
    },
    'outputSchema': {
        'type': 'object',
        'properties': {
            'event': {'type': 'string'},
            'status': {'type': 'string', 'enum': ['確定済み', '未登録']},
            'meet_time': {'type': ['string', 'null']},
            'confirmed_by': {'type': ['string', 'null']},
            'evidence': {'type': ['string', 'null']},
            'confirmed_at': {'type': ['string', 'null']},
        },
        'required': ['event', 'status', 'meet_time'],
    },
    'annotations': {'readOnlyHint': True, 'destructiveHint': False, 'idempotentHint': True, 'openWorldHint': False},
}


def read_schedule(db_path, event=EVENT):
    """確定した予定を、読み取り専用で読む（mode=ro なので、このサーバーからは書き込めない）"""
    path = Path(db_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f'保存先のファイルがありません：{path}。秘書アプリを一度起動してください')
    db = sqlite3.connect(f'{path.as_uri()}?mode=ro', uri=True)
    try:
        db.row_factory = sqlite3.Row
        row = db.execute('SELECT * FROM schedule WHERE event = ?', (event,)).fetchone()
    finally:
        db.close()
    if row is None:
        return {'event': event, 'status': '未登録', 'meet_time': None, 'confirmed_by': None, 'evidence': None, 'confirmed_at': None}
    return {'event': event, 'status': '確定済み', 'meet_time': row['meet_time'], 'confirmed_by': row['confirmed_by'],
            'evidence': row['evidence'], 'confirmed_at': row['confirmed_at']}


def summary(s):
    if s['meet_time'] is None:
        return f"{s['event']}：未登録（秘書アプリで、まだ確定していない）"
    return f"{s['event']}：集合 {s['meet_time']}（{s['confirmed_by']}が確定。{s['confirmed_at']}）"


def handle(message, db_path):
    """1つのメッセージを処理し、返すメッセージ（通知なら None）を返す"""
    method, mid = message.get('method'), message.get('id')
    if mid is None:  # 通知（notifications/initialized など）には返事をしない
        return None

    def ok(result):
        return {'jsonrpc': '2.0', 'id': mid, 'result': result}

    def error(code, text):
        return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': code, 'message': text}}

    if method == 'initialize':
        params = message.get('params', {})
        if params is None:
            params = {}
        if not isinstance(params, dict):
            return error(-32602, 'params の形が違います（オブジェクトにします）')
        asked = params.get('protocolVersion')
        return ok({'protocolVersion': asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                   'capabilities': {'tools': {'listChanged': False}},
                   'serverInfo': SERVER,
                   'instructions': '秘書アプリの確定した予定を読むだけのサーバーです。予定を変えるツールはありません。'})
    if method == 'ping':
        return ok({})
    if method == 'tools/list':
        return ok({'tools': [TOOL]})
    if method == 'tools/call':
        params = message.get('params')
        if not isinstance(params, dict):
            return error(-32602, 'params の形が違います（オブジェクトにします）')
        if params.get('name') != TOOL['name']:
            return error(-32602, f"そのツールはありません：{params.get('name')}（このサーバーのツールは get_schedule だけです）")
        args = params.get('arguments', {})
        if args is None:
            args = {}
        if not isinstance(args, dict):
            return error(-32602, 'arguments の形が違います（オブジェクトにします）')
        event = args.get('event', EVENT)
        if set(args) - {'event'} or event != EVENT:
            return error(-32602, f'引数が違います：{json.dumps(args, ensure_ascii=False)}')
        try:
            s = read_schedule(db_path, event)
        except (OSError, sqlite3.Error) as e:
            return ok({'content': [{'type': 'text', 'text': f'予定を読めませんでした：{e}'}], 'isError': True})
        return ok({'content': [{'type': 'text', 'text': summary(s)}], 'structuredContent': s, 'isError': False})
    return error(-32601, f'その操作はありません：{method}')


def serve(db_path, stdin=sys.stdin, stdout=sys.stdout):
    for line in stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            reply = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'JSON として読めません'}}
        else:
            reply = handle(message, db_path) if isinstance(message, dict) else \
                {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'メッセージの形が違います'}}
        if reply is not None:
            stdout.write(json.dumps(reply, ensure_ascii=False) + '\n')
            stdout.flush()


def main(argv=None):
    parser = argparse.ArgumentParser(description='秘書アプリの確定した予定を、MCP で読むためのサーバー（読み取り専用）')
    parser.add_argument('--db', default=str(DEFAULT_DB), help='秘書アプリと同じ SQLite のファイル（省くと data/secretary.db）')
    args = parser.parse_args(argv)
    # 日本語を、どのパソコンでも UTF-8 でやりとりする（Windows の既定の文字コードに左右されない）
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8', newline='\n')
    print(f'[mcp] db={Path(args.db).resolve()}（読み取り専用）', file=sys.stderr, flush=True)
    serve(args.db)


if __name__ == '__main__':
    main()
