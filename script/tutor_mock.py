#!/usr/bin/env python3
"""質問パネルの起動部品を手元で確かめるための、仮の質問画面（http://127.0.0.1:8765）。

使い方：python3 script/tutor_mock.py [プレビューの origin]（省くと http://localhost:4000）
届いたメッセージを画面に出し、引用への移動（goto）と閉じる（close）を送る。質問には答えず、何も保存しない。
"""
import http.server
import json
import re
import sys

PAGE = '''<!DOCTYPE html>
<html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>仮の質問画面</title>
<style>body{font:14px/1.6 sans-serif;margin:12px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f3f6;padding:8px}</style>
<p>仮の質問画面（動作の確認用）</p>
<p><label>見出しの id <input id="anchor"></label> <button id="goto">引用へ移動</button>
<button id="bad">違う nonce で移動（動かないのが正しい）</button> <button id="close">閉じる</button></p>
<pre id="log">教材からのメッセージを待っています</pre>
<script>
const PARENT = __PARENT__;
const nonce = crypto.randomUUID();
const $ = (id) => document.getElementById(id);
const post = (message) => { if (parent !== window) parent.postMessage({ v: 1, nonce, ...message }, PARENT); };
addEventListener('message', (e) => {
  if (e.origin !== PARENT || e.source !== parent || e.data?.nonce !== nonce || e.data.type !== 'tutor.context') return;
  $('log').textContent = JSON.stringify(e.data, null, 2);
  $('anchor').value = e.data.anchor;
});
$('goto').onclick = () => post({ type: 'tutor.goto', anchor: $('anchor').value });
$('bad').onclick = () => post({ type: 'tutor.goto', anchor: $('anchor').value, nonce: crypto.randomUUID() });
$('close').onclick = () => post({ type: 'tutor.close' });
post({ type: 'tutor.ready' });
</script></html>
'''


def main():
    parent = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4000'
    if len(sys.argv) > 2 or not re.fullmatch(r'http://(localhost|127\.0\.0\.1):\d+', parent):
        sys.exit('NG: プレビューの origin を、http://localhost:4000 のように書いてください')
    page = PAGE.replace('__PARENT__', json.dumps(parent)).encode()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ('/', '/frame'):
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(page)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(page)

    with http.server.ThreadingHTTPServer(('127.0.0.1', 8765), Handler) as server:
        print(f'OK  http://127.0.0.1:8765/ を開きました（プレビュー：{parent}。止めるときは Ctrl+C）', flush=True)
        server.serve_forever()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n止めました')
