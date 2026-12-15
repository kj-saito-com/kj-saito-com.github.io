"""MCP のサーバー（mcp_server.py）を起動して、決まった順にやりとりし、送ったものと返ってきたものを、そのまま出す。

ほかの MCP のクライアントがなくても、ツールの一覧・引数・返り値を確かめられる。
    python mcp_check.py --db data/secretary.db
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

STEPS = [
    {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
     'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'mcp-check', 'version': '1.0.0'}}},
    {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
    {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
    {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'get_schedule', 'arguments': {'event': '土曜のボードゲーム会'}}},
]


def exchange(db, steps=STEPS):
    """サーバーを起動して steps を順に送り、(送ったもの, 返ってきたもの または None) の並びを返す"""
    proc = subprocess.Popen([sys.executable, str(HERE / 'mcp_server.py'), '--db', str(db)],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    pairs = []
    try:
        for message in steps:
            # 1行に1つの JSON を、UTF-8 で送る（どのパソコンでも同じ文字コードにする）
            proc.stdin.write((json.dumps(message, ensure_ascii=False) + '\n').encode('utf-8'))
            proc.stdin.flush()
            reply = json.loads(proc.stdout.readline().decode('utf-8')) if 'id' in message else None
            pairs.append((message, reply))
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)
    return pairs


def main(argv=None):
    parser = argparse.ArgumentParser(description='MCP のサーバーと、決まった順にやりとりして、中身を出す')
    parser.add_argument('--db', default=str(HERE / 'data' / 'secretary.db'))
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding='utf-8')
    for sent, got in exchange(args.db):
        print('>>> 送った：' + json.dumps(sent, ensure_ascii=False))
        print('<<< 返ってきた：' + (json.dumps(got, ensure_ascii=False, indent=2) if got else '（通知なので、返事はない）'))
        print()


if __name__ == '__main__':
    main()
