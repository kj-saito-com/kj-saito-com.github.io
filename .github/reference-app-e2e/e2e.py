#!/usr/bin/env python3
"""CI 用：起動した reference-app に HTTP でアクセスし、JSP の表示まで含めて各画面の動きを確認する。"""
import re, sys, requests

BASE = 'http://localhost:8080/todo'
s = requests.Session(); s.trust_env = False
fails = []

def csrf(html):
    m = re.search(r'name="_csrf" value="([^"]+)"', html)
    return m.group(1) if m else None

def check(cond, msg):
    print(('OK  ' if cond else 'NG  ') + msg)
    if not cond: fails.append(msg)

def get(path):
    r = s.get(BASE + path, allow_redirects=True)
    return r

def post(path, data, page_html):
    data = dict(data); data['_csrf'] = csrf(page_html)
    return s.post(BASE + path, data=data, allow_redirects=True)

r = get('/todo/list')
check(r.url.endswith('/login') and 'ログイン' in r.text, '未ログインはログイン画面へ')
r = post('/login', {'username': 'demo', 'password': 'wrong'}, r.text)
check('ユーザー名またはパスワードが正しくありません' in r.text, 'ログイン失敗メッセージ')
r = post('/login', {'username': 'demo', 'password': 'demo1234'}, r.text)
check(r.url.endswith('/todo/list') and 'ToDo一覧' in r.text and 'demoさん' in r.text, 'demoでログインし一覧表示')

# create 5 todos, 6th blocked
for i in range(1, 6):
    f = get('/todo/create')
    check('ToDo作成' in f.text, f'作成画面表示 {i}') if i == 1 else None
    r = post('/todo/create', {'title': f'<b>ToDo{i}</b> 100%', 'description': 'd'}, f.text)
check('ToDoを作成しました' in r.text, '作成メッセージ')
check('&lt;b&gt;ToDo5&lt;/b&gt;' in r.text and '<b>ToDo5</b>' not in r.text, 'タイトルはHTMLエスケープされる')
f = get('/todo/create')
r = post('/todo/create', {'title': '6件目'}, f.text)
check('未完了のToDoは5件までです' in r.text, '6件目は作成できない(R02)')
r = post('/todo/create', {'title': ' '}, f.text)
check('タイトルを入力してください' in r.text, '必須チェックのメッセージ')

lst = get('/todo/list')
ids = re.findall(r'/todo/(\d+)/update', lst.text)
check(len(ids) == 5, '一覧に5件')
check(re.search(r'\d{4}/\d{2}/\d{2} \d{2}:\d{2}', lst.text) is not None, '作成日時がyyyy/MM/dd HH:mm形式')
tid = ids[0]

# update + optimistic lock
f = get(f'/todo/{tid}/update')
check('ToDo更新' in f.text and 'name="version"' in f.text, '更新画面にversionのhidden')
ver = re.search(r'name="version"[^>]*value="(\d+)"', f.text).group(1)
r = post(f'/todo/{tid}/update', {'title': '更新後', 'version': ver}, f.text)
check('ToDoを更新しました' in r.text, '更新できる')
r = post(f'/todo/{tid}/update', {'title': '古い画面', 'version': ver}, f.text)
check('ほかの画面で先に更新されました' in r.text, '古いversionは楽観ロックエラー(R04)')

# complete -> reopen blocked when 5 unfinished? complete one, create one, then reopen blocked
lst = get('/todo/list')
r = post(f'/todo/{tid}/complete', {}, lst.text)
check('ToDoを完了にしました' in r.text and '未完了に戻す' in r.text, '完了にできる')
f = get('/todo/create'); r = post('/todo/create', {'title': '5件目に戻す'}, f.text)
lst = get('/todo/list')
r = post(f'/todo/{tid}/reopen', {}, lst.text)
check('未完了のToDoは5件までです' in r.text, '未完了5件のとき未完了に戻せない(R02)')
r = post(f'/todo/{tid}/complete', {}, lst.text)
check('すでに完了しています' in r.text, '完了済みを完了にできない(R03)')

# search
r = get('/todo/list?title=100%25&completed=false')
check(len(re.findall(r'/todo/(\d+)/update', r.text)) == 4, '検索（タイトルに%を含む・未完了）')
r = get('/todo/list?completed=true')
check(len(re.findall(r'/todo/(\d+)/update', r.text)) == 1, '完了で絞り込み')

# delete
lst = get('/todo/list')
r = post(f'/todo/{tid}/delete', {}, lst.text)
check('ToDoを削除しました' in r.text, '削除できる')
r = get(f'/todo/{tid}/update')
check(r.status_code == 404, '削除済み・他人のToDoは404')

# logout
lst = get('/todo/list')
r = post('/logout', {}, lst.text)
check(r.url.endswith('/login?logout') and 'ログアウトしました' in r.text, 'ログアウト')

# register
f = get('/account/register')
check('アカウント登録' in f.text, '登録画面')
r = post('/account/register', {'username': 'demo', 'password': 'password123', 'confirmPassword': 'password123'}, f.text)
check('このユーザー名はすでに使われています' in r.text, 'ユーザー名重複(R05)')
r = post('/account/register', {'username': 'ab', 'password': 'a' * 129, 'confirmPassword': 'x'}, f.text)
check('4文字以上50文字以内' in r.text and '8文字以上128文字以内' in r.text, '入力チェックのメッセージ')
r = post('/account/register', {'username': 'e2e_user', 'password': 'password123', 'confirmPassword': 'password999'}, f.text)
check('一致しません' in r.text, '確認用パスワード不一致')
r = post('/account/register', {'username': 'e2e_user', 'password': 'password123', 'confirmPassword': 'password123'}, f.text)
check(r.url.endswith('/login') and 'アカウントを登録しました' in r.text, '登録してログイン画面へ')
r = post('/login', {'username': 'e2e_user', 'password': 'password123'}, r.text)
check('e2e' in r.text and 'さん' in r.text and 'ToDoはありません' in r.text, '登録したユーザーでログインし、他人のToDoは見えない')

# pagination
for i in range(5):
    f = get('/todo/create'); post('/todo/create', {'title': f'p{i}'}, f.text)
    lst = get('/todo/list'); first = re.findall(r'/todo/(\d+)/update', lst.text)[0]
    post(f'/todo/{first}/complete', {}, lst.text)
for i in range(5):
    f = get('/todo/create'); post('/todo/create', {'title': f'q{i}'}, f.text)
lst = get('/todo/list')
check('10件中' in lst.text or '件中 1〜10件' in lst.text, '件数表示: ' + (re.search(r'\d+件中[^<]*', lst.text) or [''])[0])
r = get('/todo/list?page=1&size=10&completed=')
print('page2 rows', len(re.findall(r'/todo/(\d+)/update', r.text)))
check('pagination' in lst.text, 'ページ切り替えリンク')

print('\nFAILS:', len(fails))
for f_ in fails: print(' -', f_)
sys.exit(1 if fails else 0)
