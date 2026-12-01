#!/usr/bin/env python3
"""CI 用：起動した reference-app/round1 に HTTP でアクセスし、JSP の表示まで含めて各画面の動きを確認する。"""
import re
import sys

import requests

BASE = 'http://localhost:8080/todo'
s = requests.Session()
s.trust_env = False
fails = []


def csrf(html):
    m = re.search(r'name="_csrf" value="([^"]+)"', html)
    return m.group(1) if m else None


def check(cond, msg):
    print(('OK  ' if cond else 'NG  ') + msg)
    if not cond:
        fails.append(msg)


def get(path):
    return s.get(BASE + path, allow_redirects=True)


def post(path, data, page_html):
    data = dict(data)
    data['_csrf'] = csrf(page_html)
    return s.post(BASE + path, data=data, allow_redirects=True)


def todo_ids(html):
    return re.findall(r'name="todoId"[^>]*value="([0-9a-f-]{36})"', html)


r = get('/todo/list')
check(r.url.endswith('/login/loginForm') and 'Login with Username and Password' in r.text, '未ログインはログイン画面へ')
r = post('/login', {'username': 'demo', 'password': 'wrong'}, r.text)
check(r.url.endswith('/login/loginForm?error=true') and 'alert-error' in r.text, 'ログイン失敗時に例外のメッセージを表示')
r = post('/login', {'username': 'demo', 'password': 'demo'}, r.text)
# ログイン前に開こうとした /todo/list に戻る（Spring Security がアクセスしようとした URL を覚えている）
check('/todo/list' in r.url and 'Todo List' in r.text, 'demoでログインすると、開こうとしていた画面に戻る')
r = get('/')
check('Hello Taro Yamada!' in r.text, 'ウェルカム画面に氏名を表示')

r = get('/account')
check('Account Information' in r.text and 'Yamada' in r.text, 'アカウント情報画面')

lst = get('/todo/list')
check('Todo List' in lst.text, '一覧画面')
for i in range(1, 6):
    lst = post('/todo/create', {'todoTitle': f'<b>ToDo{i}</b>'}, lst.text)
check('Created successfully!' in lst.text, '作成メッセージ')
check('&lt;b&gt;ToDo5&lt;/b&gt;' in lst.text and '<b>ToDo5</b>' not in lst.text, 'タイトルはHTMLエスケープされる')
r = post('/todo/create', {'todoTitle': '6件目'}, lst.text)
check('[E001]' in r.text, '6件目は作成できない(B01)')
r = post('/todo/create', {'todoTitle': 'a' * 31}, lst.text)
check('text-error' in r.text, '31文字は入力エラー')

lst = get('/todo/list')
ids = list(dict.fromkeys(todo_ids(lst.text)))
check(len(ids) == 5, '一覧に5件')
r = post('/todo/finish', {'todoId': ids[0]}, lst.text)
check('Finished successfully!' in r.text and 'class="strike"' in r.text, '完了にできる')
r = post('/todo/finish', {'todoId': ids[0]}, lst.text)
check('[E002]' in r.text, '完了済みは完了にできない(B02)')
r = post('/todo/delete', {'todoId': ids[1]}, lst.text)
check('Deleted successfully!' in r.text, '削除できる')
r = post('/todo/delete', {'todoId': '00000000-0000-0000-0000-000000000000'}, lst.text)
check(r.status_code == 404, '存在しないToDoは404')

home = get('/')
r = post('/logout', {}, home.text)
check(r.url.endswith('/login/loginForm'), 'ログアウトするとログイン画面に戻る')

print('\nFAILS:', len(fails))
for f_ in fails:
    print(' -', f_)
sys.exit(1 if fails else 0)
