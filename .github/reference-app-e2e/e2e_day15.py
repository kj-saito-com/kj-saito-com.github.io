#!/usr/bin/env python3
"""CI 用：Day15 の時点（ログインなし）のアプリに HTTP でアクセスし、ToDo の作成・完了・削除を画面から確認する。"""
import re
import sys

import requests

BASE = 'http://localhost:8080/todo'
s = requests.Session()
s.trust_env = False
fails = []


def check(cond, msg):
    print(('OK  ' if cond else 'NG  ') + msg)
    if not cond:
        fails.append(msg)


def token(html):
    return re.search(r'name="_csrf" value="([^"]+)"', html).group(1)


def errors(html):
    return re.findall(r'\[E00\d\][^<]*', html)


r = s.get(BASE + '/todo/list')
check(r.status_code == 200 and 'Todo List' in r.text, 'ログインなしで一覧を表示できる（Day15 の時点）')

r = s.post(BASE + '/todo/create', data={'todoTitle': '牛乳を買う', '_csrf': token(r.text)})
check(r.url.endswith('/todo/list') and 'Created successfully!' in r.text and '牛乳を買う' in r.text,
      '作成すると一覧へリダイレクトし、成功メッセージと ToDo が表示される（PRG）')

r2 = s.post(BASE + '/todo/create', data={'todoTitle': 'x'}, allow_redirects=False)
check(r2.status_code == 403, 'CSRF トークンのない POST は 403')

r = s.post(BASE + '/todo/create', data={'todoTitle': '', '_csrf': token(r.text)})
check('size must be between 1 and 30' in r.text, '空のタイトルは入力エラー')

r = s.post(BASE + '/todo/create', data={'todoTitle': '<b>太字</b>', '_csrf': token(r.text)})
check('&lt;b&gt;太字&lt;/b&gt;' in r.text and '<b>太字</b>' not in r.text, 'タイトルは HTML エスケープして表示される（XSS 対策）')

todo_id = re.search(r'name="todoId" value="([^"]+)"', r.text).group(1)
r = s.post(BASE + '/todo/finish', data={'todoId': todo_id, '_csrf': token(r.text)})
check('Finished successfully!' in r.text and 'class="strike"' in r.text, '完了にすると取り消し線で表示される')
r = s.post(BASE + '/todo/finish', data={'todoId': todo_id, '_csrf': token(r.text)})
check(any(e.startswith('[E002]') for e in errors(r.text)), '完了済みを完了にすると [E002]（B02）')

r = s.post(BASE + '/todo/delete', data={'todoId': 'no-such-id', '_csrf': token(r.text)})
check(r.status_code == 404, '存在しない ToDo の削除は 404')

r = s.get(BASE + '/todo/list')
for i in range(5):
    r = s.post(BASE + '/todo/create', data={'todoTitle': f'ToDo{i}', '_csrf': token(r.text)})
r = s.post(BASE + '/todo/create', data={'todoTitle': '6件目', '_csrf': token(r.text)})
check(any(e.startswith('[E001]') for e in errors(r.text)), '未完了が5件あると [E001]（B01）')

DELETE_FORM = r'action="/todo/todo/delete" method="post"[^>]*>\s*<input id="todoId" name="todoId" value="([^"]+)"'
ids = re.findall(DELETE_FORM, r.text)
check(len(ids) == 6 and 'confirm(&#39;Delete this Todo?&#39;)' in r.text, '削除ボタンが ToDo ごとにあり、確認ダイアログが付いている')
r = s.post(BASE + '/todo/delete', data={'todoId': ids[0], '_csrf': token(r.text)})
check('Deleted successfully!' in r.text and len(re.findall(DELETE_FORM, r.text)) == 5, '削除できる')

if fails:
    print(f'\nFAILS: {len(fails)}')
    sys.exit(1)
print('\nFAILS: 0')
