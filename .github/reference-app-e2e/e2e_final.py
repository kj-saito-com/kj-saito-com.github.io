#!/usr/bin/env python3
"""CI 用：起動した reference-app/final に HTTP でアクセスし、JSP の表示まで含めて各画面の動きを確認する。

Day17 は認可、18 は更新と未完了への変更、19 は検索まで。
account は登録、20 は期限日の発展課題。登録画面がない段階では2人目を SQL で作る。
"""
import html
import os
import re
import subprocess
import sys
from urllib.parse import urljoin

import requests

BASE = 'http://localhost:8080/todo'
ACCOUNT = sys.argv[1:] == ['account']
DAY = int(sys.argv[1]) if len(sys.argv) > 1 and not ACCOUNT else 19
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
    if DAY == 17:
        return list(dict.fromkeys(re.findall(r'name="todoId"[^>]*value="([0-9a-f-]{36})"', html)))
    return list(dict.fromkeys(re.findall(r'updateForm\?todoId=([0-9a-f-]{36})', html)))


def follow_page2(response):
    """画面に出ている2ページ目へのリンクを、ブラウザと同じように今の URL を基準にしてたどる。"""
    m = re.search(r'href="([^"]*\?page=1&[^"]*)"', response.text)
    return s.get(urljoin(response.url, html.unescape(m.group(1)))) if m else None


def login(username, password):
    page = get('/login/loginForm')
    return post('/login', {'username': username, 'password': password}, page.text)


r = get('/todo/list')
check('/login/loginForm' in r.url, '未ログインはログイン画面へ')
r = login('demo', 'wrong')
check(r.url.endswith('?error=true') and 'alert-error' in r.text, 'ログイン失敗時に例外のメッセージを表示')
r = login('demo', 'demo')
r = get('/')
check('Hello Taro Yamada!' in r.text, 'demoでログインしウェルカム画面')

# 作成（B01）
lst = get('/todo/list')
for i in range(1, 6):
    lst = post('/todo/create', {'todoTitle': f'<b>ToDo{i}</b> 100%', 'todoDescription': f'説明{i}'}, lst.text)
check('ToDoを作成しました' in lst.text, '作成メッセージ（プロパティファイル）')
check('&lt;b&gt;ToDo5&lt;/b&gt;' in lst.text and '<b>ToDo5</b>' not in lst.text, 'タイトルはHTMLエスケープされる')
if DAY >= 18:
    check(re.search(r'\d{4}/\d{2}/\d{2} \d{2}:\d{2}', lst.text) is not None, '作成日時が yyyy/MM/dd HH:mm 形式')
r = post('/todo/create', {'todoTitle': '6件目'}, lst.text)
check('未完了のToDoは5件までです' in r.text, '6件目は作成できない(B01)')
r = post('/todo/create', {'todoTitle': 'a' * 31}, lst.text)
check('タイトルは1〜30文字で入力してください' in r.text, '入力チェックのメッセージ')

lst = get('/todo/list')
ids = todo_ids(lst.text)
check(len(ids) == 5, '一覧に5件')
tid = ids[0]

if DAY >= 18:
    # 更新（B05）
    f = get(f'/todo/updateForm?todoId={tid}')
    check('Update Todo' in f.text, '更新画面')
    ver = re.search(r'name="version"[^>]*value="(\d+)"', f.text).group(1)
    r = post('/todo/update', {'todoId': tid, 'todoTitle': '更新後', 'todoDescription': '説明を変更', 'version': ver}, f.text)
    check('ToDoを更新しました' in r.text and '説明を変更' in r.text, '更新できる')
    r = post('/todo/update', {'todoId': tid, 'todoTitle': '古い画面', 'version': ver}, f.text)
    check('ほかの画面で先に更新されました' in r.text, '古い version は楽観ロックエラー(B05)')

# 完了・未完了に戻す（B01・B02・B04）
lst = get('/todo/list')
r = post('/todo/finish', {'todoId': tid}, lst.text)
check('ToDoを完了にしました' in r.text and (('Unfinish' in r.text) == (DAY >= 18)), '完了にできる（Day18 からは「Unfinish」ボタンが出る）')
r = post('/todo/finish', {'todoId': tid}, lst.text)
check('すでに完了しています' in r.text, '完了済みは完了にできない(B02)')
lst = post('/todo/create', {'todoTitle': '5件目に戻す'}, lst.text)
if DAY >= 18:
    r = post('/todo/unfinish', {'todoId': tid}, lst.text)
    check('未完了のToDoは5件までです' in r.text, '未完了5件のとき未完了に戻せない(B01)')
    r = post('/todo/unfinish', {'todoId': todo_ids(lst.text)[0]}, lst.text)
    check('まだ完了していません' in r.text, '未完了のToDoは未完了に戻せない(B04)')

if DAY >= 19:
    # 検索
    check('<label for="searchTitle">' in lst.text and lst.text.count('id="searchTitle"') == 1
          and lst.text.count('id="todoTitle"') == 1, 'タイトルの検索欄と作成欄に別のIDがある')
    r = get('/todo/list?todoTitle=100%25&finished=false')
    check(len(todo_ids(r.text)) == 4, '検索（タイトルに % を含む・未完了）')
    r = get('/todo/list?finished=true')
    check(len(todo_ids(r.text)) == 1, '完了で絞り込み')
else:
    r = get('/todo/list?finished=true')
    check(len(todo_ids(r.text)) == 6 and 'pagination' not in r.text,
          'Day17・18：検索条件は無視され、自分のToDoを全件表示する')

# 削除
lst = get('/todo/list')
r = post('/todo/delete', {'todoId': tid}, lst.text)
check('ToDoを削除しました' in r.text, '削除できる')
if DAY >= 18:
    r = get(f'/todo/updateForm?todoId={tid}')
    check(r.status_code == 404, '削除済みのToDoは404')

home = get('/')
r = post('/logout', {}, home.text)
check('/login/loginForm' in r.url, 'ログアウトするとログイン画面に戻る')

if not ACCOUNT:
    # 本編では画面から登録できないので、2人目のアカウントを psql で入れる（パスワードは demo と同じ「demo」）
    subprocess.run(['psql', '-v', 'ON_ERROR_STOP=1', '-c',
                    "INSERT INTO account SELECT 'e2e_user', password, 'Hanako', 'Sato' FROM account WHERE username = 'demo'"],
                   check=True, env=dict(os.environ))
    r = get('/account/createForm')
    check(r.url.endswith('/login/loginForm'), '本編ではアカウント登録画面がない（ログイン画面へ）')
    r = login('e2e_user', 'demo')
    check('Hello Hanako Sato!' in get('/').text, '2人目のアカウントでログインできる')
    r = get('/todo/list')
    check(not todo_ids(r.text) and 'ToDo2' not in r.text, '他人（demo）のToDoは見えない(B03)')
    if DAY == 17:
        r = post('/todo/delete', {'todoId': ids[1]}, r.text)
    else:
        r = get(f'/todo/updateForm?todoId={ids[1]}')
    check(r.status_code == 404, '他人のToDoの操作は404(B03)')
else:
    # アカウント登録（B06）
    f = get('/account/createForm')
    check('Create Account' in f.text, '登録画面はログインしなくても表示できる')
    base = {'firstName': 'Hanako', 'lastName': 'Sato'}
    r = post('/account/create', dict(base, username='demo', password='password123', confirmPassword='password123'), f.text)
    check('このユーザー名はすでに使われています' in r.text, 'ユーザー名の重複(B06)')
    r = post('/account/create', dict(base, username='ab', password='a' * 129, confirmPassword='x'), f.text)
    check('4文字以上128文字以内' in r.text and '8文字以上128文字以内' in r.text, '入力チェックのメッセージ')
    r = post('/account/create', dict(base, username='e2e_user', password='password123', confirmPassword='password999'), f.text)
    check('一致しません' in r.text, '確認用パスワードの不一致')
    r = post('/account/create', dict(base, username='e2e_user', password='password123', confirmPassword='password123'), f.text)
    check('/login/loginForm' in r.url and 'アカウントを登録しました' in r.text, '登録してログイン画面へ')
    r = login('e2e_user', 'password123')
    check('Hello Hanako Sato!' in r.text, '登録したユーザーでログインできる')
    r = get('/todo/list')
    check(not todo_ids(r.text) and 'ToDo2' not in r.text, '他人（demo）のToDoは見えない(B03)')
    if DAY == 17:
        r = post('/todo/delete', {'todoId': ids[1]}, r.text)
    else:
        r = get(f'/todo/updateForm?todoId={ids[1]}')
    check(r.status_code == 404, '他人のToDoの操作は404(B03)')

# ページ切り替え（Day19）
if DAY >= 19:
    lst = get('/todo/list')
    for i in range(5):
        lst = post('/todo/create', {'todoTitle': f'p{i}'}, lst.text)
        lst = post('/todo/finish', {'todoId': todo_ids(lst.text)[0]}, lst.text)
    for i in range(5):
        lst = post('/todo/create', {'todoTitle': f'q{i}'}, lst.text)
    lst = post('/todo/finish', {'todoId': todo_ids(lst.text)[0]}, lst.text)
    lst = post('/todo/create', {'todoTitle': 'r0'}, lst.text)
    lst = get('/todo/list')
    check('11件中 1〜10件' in lst.text and 'pagination' in lst.text, '1ページ目の件数表示とページ切り替えリンク')
    check('href="/todo/todo/list?page=1&size=10' in lst.text, '2ページ目へのリンクがある（コンテキストパスを含む一覧の URL）')
    r = get('/todo/list?page=1&size=10')
    check('11件中 11〜11件' in r.text and len(todo_ids(r.text)) == 1, '2ページ目に進むと残りの1件を表示')
    r = get('/todo/list?page=1&size=10&finished=false')
    check('このページにはToDoがありません（全5件）' in r.text and '11〜' not in r.text, '最後のページより後ろは件数を逆転させずにメッセージを出す')
    r = get('/todo/list?page=5&size=10')
    check('1ページ目に戻る' in r.text, '1ページ目に戻るリンク')

    r = get('/todo/list?createdFrom=2026-05-02&createdTo=2026-05-01')
    check('終了日は開始日以降' in r.text and not todo_ids(r.text), '開始日と終了日の相関チェック')
    r = get('/todo/list?createdFrom=2020-01-01&createdTo=2099-12-31')
    check('11件中' in r.text and re.search(r'href="[^"]*page=1[^"]*createdFrom=2020-01-01', r.text)
          and re.search(r'href="[^"]*page=1[^"]*createdTo=2099-12-31', r.text), '作成日をページリンクに引き継ぐ')
    r = follow_page2(r)
    check(r is not None and r.status_code == 200 and '11件中 11〜11件' in r.text
          and 'createdFrom=2020-01-01' in r.url and 'createdTo=2099-12-31' in r.url,
          '作成日で検索し、リンクをたどっても条件が残る')
    r = follow_page2(get('/todo/list?finished=true&size=5'))
    check(r is not None and r.status_code == 200 and '6件中 6〜6件' in r.text and 'finished=true' in r.url,
          '完了で絞り込み、リンクをたどっても条件が残る')

    # エラーで一覧を表示し直したとき（URL は POST 用のまま）も、2ページ目のリンクで一覧を開ける
    lst = get('/todo/list')
    unfinished_id = todo_ids(get('/todo/list?finished=false').text)[0]
    finished_id = todo_ids(get('/todo/list?finished=true').text)[0]
    for path, data, message, label in [
            ('/todo/create', {'todoTitle': '上限を超える'}, '未完了のToDoは5件までです', '作成の上限エラー'),
            ('/todo/create', {'todoTitle': 'a' * 31}, 'タイトルは1〜30文字で入力してください', '作成の入力エラー'),
            ('/todo/finish', {'todoId': finished_id}, 'すでに完了しています', '完了のエラー'),
            ('/todo/unfinish', {'todoId': finished_id}, '未完了のToDoは5件までです', '未完了に戻す上限エラー'),
            ('/todo/unfinish', {'todoId': unfinished_id}, 'まだ完了していません', '未完了に戻すエラー')]:
        r = post(path, data, lst.text)
        shown = message in r.text and '11件中 1〜10件' in r.text and r.url == BASE + path
        r = follow_page2(r)
        check(shown and r is not None and r.status_code == 200 and r.url.startswith(BASE + '/todo/list?')
              and '11件中 11〜11件' in r.text and len(todo_ids(r.text)) == 1,
              f'{label}のあと、2ページ目のリンクから自分のToDoの一覧を開ける')

# 期限日（発展B。checkpoints/day20 で組み立てたアプリだけ）
if DAY >= 20:
    import datetime
    # 実行端末と Tomcat の日付が時差で異なる場合も、確実に過去と未来を指定する。
    today = datetime.date.today()
    lst = get('/todo/list')
    lst = post('/todo/finish', {'todoId': todo_ids(lst.text)[0]}, lst.text)  # 未完了を4件にして作成できるようにする
    check(re.search(r'<input(?=[^>]*name="dueDate")(?=[^>]*type="date")[^>]*>', lst.text), '作成フォームに期限日（type="date"）がある')
    r = post('/todo/create', {'todoTitle': '過去の期限', 'dueDate': str(today - datetime.timedelta(days=2))}, lst.text)
    check('期限日には今日以降の日付を入力してください' in r.text, '過去の期限日では作成できない(B08)')
    future = today + datetime.timedelta(days=2)
    lst = post('/todo/create', {'todoTitle': '期限あり', 'dueDate': str(future)}, lst.text)
    check(future.strftime('%Y/%m/%d') in lst.text and '期限切れ' not in lst.text, '期限日を付けて作成し、yyyy/MM/dd で表示')
    tid = todo_ids(lst.text)[0]
    f = get(f'/todo/updateForm?todoId={tid}')
    check(f'value="{future}"' in f.text, '更新画面に期限日（yyyy-MM-dd）が入っている')
    version = re.search(r'name="version"[^>]*value="(\d+)"', f.text).group(1)
    r = post('/todo/update', {'todoId': tid, 'todoTitle': '期限あり', 'version': version,
                              'dueDate': str(today - datetime.timedelta(days=2))}, f.text)
    check('ToDoを更新しました' in r.text and '期限切れ' in r.text, '更新で期限日を過去にすると「期限切れ」と表示')

print('\nFAILS:', len(fails))
for f_ in fails:
    print(' -', f_)
sys.exit(1 if fails else 0)
