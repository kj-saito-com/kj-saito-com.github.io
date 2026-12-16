#!/usr/bin/env python3
"""CI 用：Day18 の区切り1（楽観ロックを入れる前）のアプリを、Day18 の演習2と同じように画面から操作して確かめる。

- 説明付きの作成と更新、説明の HTML エスケープ
- 2つのタブで同じ ToDo を開き、あとから古い画面を保存すると、先に変えたタイトルが戻る（まだ守られない）
"""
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


def fields(html):
    """画面のフォームにある入力欄の値（更新画面を開いたタブが送る値）。"""
    data = {n: v for n, v in re.findall(r'<input[^>]*name="(\w+)"[^>]*value="([^"]*)"', html)}
    data['todoDescription'] = re.search(r'<textarea[^>]*name="todoDescription"[^>]*>\s*(.*?)</textarea>', html, re.S).group(1)
    return data


def post(path, data, page_html):
    token = re.search(r'name="_csrf" value="([^"]+)"', page_html).group(1)
    return s.post(BASE + path, data=dict(data, _csrf=token))


page = s.get(BASE + '/login/loginForm')
post('/login', {'username': 'demo', 'password': 'demo'}, page.text)
lst = s.get(BASE + '/todo/list')
lst = post('/todo/create', {'todoTitle': '説明のエスケープ', 'todoDescription': '<b>重要</b>'}, lst.text)
check('ToDoを作成しました' in lst.text, '説明付きで作成できる')
check('&lt;b&gt;重要&lt;/b&gt;' in lst.text and '<b>重要</b>' not in lst.text, '説明は HTML エスケープされる')

lst = post('/todo/create', {'todoTitle': '牛乳を買う', 'todoDescription': ''}, lst.text)
todo_id = re.search(r'牛乳を買う.*?updateForm\?todoId=([0-9a-f-]{36})', lst.text, re.S).group(1)
tab1 = s.get(f'{BASE}/todo/updateForm?todoId={todo_id}')
tab2 = s.get(f'{BASE}/todo/updateForm?todoId={todo_id}')
check(fields(tab1.text)['todoId'] == todo_id and 'name="version"' not in tab1.text, '更新画面は ID を送り、version はまだ送らない')
r = post('/todo/update', dict(fields(tab1.text), todoTitle='牛乳を2本買う'), tab1.text)
check('ToDoを更新しました' in r.text and '牛乳を2本買う' in r.text, 'タブ1の保存でタイトルが変わる')
r = post('/todo/update', dict(fields(tab2.text), todoDescription='スーパーで'), tab2.text)
check('ToDoを更新しました' in r.text and 'スーパーで' in r.text, 'タブ2の保存も成功する')
check('牛乳を買う' in r.text and '牛乳を2本買う' not in r.text, 'タブ1が変えたタイトルが、元に戻る')

print('\nFAILS:', len(fails))
sys.exit(1 if fails else 0)
