"""Day 1（ブラウザの向こうで何が動くか）の図を作る。出力先: assets/figures/day1/"""
from svgkit import Svg


def devtools():
    """開発者ツールの、見る場所"""
    s = Svg(720, 330, '開発者ツールの「ネットワーク」で見る場所',
            '左に通信の一覧、右に選んだ通信の詳しい内容がある。1：ログを保持にチェックを付ける。2：一覧で login と requests の行を見る。'
            '3：行を選ぶと、右の「ヘッダー」に、要求のメソッドと応答コード、応答ヘッダーの X-Request-ID が出る。')
    s.rect(16, 16, 688, 298, cls='gray', rx=8)
    s.text(32, 38, 'ネットワーク', cls='t tb')
    s.rect(160, 24, 170, 28, cls='amber', rx=4, sw=2)
    s.text(172, 38, '① ☑ ログを保持', cls='t amber')
    s.line(16, 60, 704, 60)
    s.line(330, 60, 330, 314)
    s.text(32, 80, '名前', cls='ts')
    s.text(170, 80, '状態', cls='ts')
    s.text(240, 80, '種類', cls='ts')
    for i, name in enumerate(('login', 'login', 'requests')):
        y = 108 + i * 34
        if i == 2:
            s.rect(24, y - 15, 298, 30, cls='amber', rx=4, sw=2)
        s.text(32, y, name, cls='t mono')
        s.text(170, y, '200', cls='t mono')
        s.text(240, y, 'document', cls='ts mono')
    s.text(32, 222, '② 操作すると、行が増える。', cls='t')
    s.text(32, 246, '　 見たい行をクリックする', cls='t')
    s.text(350, 80, '③ ヘッダー', cls='t tb')
    for y, name, value in ((112, '要求 URL', 'http://localhost:8000/requests'), (142, '要求メソッド', 'GET'), (172, '状態コード', '200 OK')):
        s.text(350, y, name, cls='ts')
        s.text(446, y, value, cls='ts mono')
    s.line(344, 196, 692, 196)
    s.text(350, 216, '応答ヘッダー', cls='t tb')
    s.rect(344, 234, 340, 32, cls='amber', rx=4, sw=2)
    s.text(354, 250, 'X-Request-ID', cls='t mono amber')
    s.text(520, 250, '10b10cc1', cls='t mono amber')
    s.text(350, 290, '文字や並び順は、ブラウザで少し違う', cls='ts')
    return s


def flow():
    """2回の操作が、同じプロセスに、別々のリクエストとして届く"""
    s = Svg(720, 400, '2回の操作と、アプリの処理',
            '左にブラウザ、右にアプリのプロセスがある。1回目の操作「ログイン」で、ブラウザは POST /login を送り、プロセスの中の Flask が login 関数を呼び、200 と「ログインしました」の画面を返す。'
            '2回目の操作「申請一覧を開く」で、ブラウザは GET /requests を送り、同じプロセスの Flask が show_requests 関数を呼び、200 と申請一覧を返す。'
            '2つのリクエストには、別々のリクエスト ID が付く。')
    s.rect(20, 20, 170, 330, cls='gray', rx=8)
    s.text(105, 42, 'ブラウザ', cls='t tb gray', anchor='middle')
    s.rect(400, 20, 300, 330, cls='teal', rx=8)
    s.text(550, 42, 'アプリのプロセス（1つ）', cls='t tb teal', anchor='middle')
    rows = [('1 ログイン', 'POST /login', 'a33e8e5d', 'login()'), ('2 申請一覧を開く', 'GET /requests', '10b10cc1', 'show_requests()')]
    for i, (op, req, rid, func) in enumerate(rows):
        y = 70 + i * 144
        s.box(32, y, 146, 104, op, cls='gray')
        s.box(414, y, 84, 104, 'Flask', cls='purple', sub='受け付ける')
        s.box(536, y, 156, 104, func, cls='teal', mono=True, sub='アプリの処理')
        s.line(500, y + 34, 532, y + 34, arrow=True)
        s.line(532, y + 72, 500, y + 72, arrow=True)
        s.text(295, y + 18, req, cls='t mono tb', anchor='middle')
        s.line(182, y + 34, 408, y + 34, arrow=True)
        s.line(408, y + 72, 182, y + 72, arrow=True)
        s.text(295, y + 56, '200 と画面', cls='t', anchor='middle')
        s.text(295, y + 90, f'ID：{rid}', cls='ts mono', anchor='middle')
    s.text(20, 378, '操作ごとに、別のリクエストが届く。ID も別になる。処理したのは、どちらも同じプロセス', cls='ts amber')
    return s


FIGURES = {'devtools': devtools, 'flow': flow}
