"""Day 5（2インスタンスに増やす）の図を作る。出力先: assets/figures/day5/"""
from svgkit import Svg


def _frame(title, desc, h=420):
    s = Svg(720, h, title, desc)
    s.box(20, 150, 110, 90, 'ブラウザ', cls='gray')
    s.box(196, 150, 110, 90, '入口', cls='teal', sub='localhost:8090')
    s.line(134, 195, 190, 195, arrow=True)
    return s


def _app(s, name, y, slot=None, cls='purple', dashed=False, sub=None):
    """アプリのプロセス。slot は、中に置いてあるデータ"""
    s.rect(400, y, 170, 130, cls='teal', rx=8)
    s.text(485, y + 22, f'アプリ {name}', cls='t tb teal', anchor='middle')
    if slot:
        s.box(412, y + 46, 146, 70, slot, cls=cls, sub=sub, dashed=dashed)


def _arrows(s):
    """ログインは A、一覧は B に送る"""
    s.line(308, 180, 394, 90, arrow=True)
    s.line(308, 212, 394, 302, arrow=True)
    s.text(334, 112, '1 ログイン', cls='t tb', anchor='end')
    s.text(334, 282, '2 一覧', cls='t tb', anchor='end')


def setup():
    """検証環境の構成（予想の前に見せる。データの置き場所は描かない）"""
    s = _frame('2台にした検証環境',
               'ブラウザは、いつも同じ入口 localhost:8090 に送る。入口は、1 ログインをアプリ A に、2 一覧をアプリ B に送る。A と B は、同じアプリを別々に起動したもので、どちらも同じ DB につながる。申請一覧のデータは DB にある。', 400)
    _app(s, 'A', 24)
    _app(s, 'B', 236)
    for y, i in ((102, 'A'), (314, 'B')):
        s.text(485, y, '同じコード', cls='t teal', anchor='middle')
        s.text(485, y + 22, f'ログでは instance={i}', cls='ts teal', anchor='middle')
    _arrows(s)
    s.box(620, 130, 84, 130, 'DB', cls='teal', sub='申請一覧')
    s.line(574, 110, 616, 165, arrow=True)
    s.line(574, 280, 616, 225, arrow=True)
    s.text(20, 386, '入口の URL は1つ。どちらのアプリが処理したかは、画面からは分からない', cls='ts amber')
    return s


def memory():
    """答えの図：セッションは A のメモリにだけある"""
    s = _frame('セッションを、プロセスのメモリに置いたとき',
               'ログインを処理したアプリ A のメモリに、セッション（ID から佐藤さんが分かる）がある。ブラウザは Cookie でセッション ID を送る。'
               '一覧を処理するアプリ B のメモリには、そのセッションがない。B はログインしていないと判断し、302 で /login へ転送する。', 420)
    _app(s, 'A', 24, 'セッション', sub='ID → 佐藤')
    _app(s, 'B', 236, '見つからない', cls='coral', dashed=True, sub='その ID は、ない')
    _arrows(s)
    s.text(594, 66, 'ログインのとき、', cls='ts')
    s.text(594, 86, 'A のメモリに', cls='ts')
    s.text(594, 106, '置いた', cls='ts')
    s.text(594, 290, '302 で', cls='t tb coral')
    s.text(594, 312, '/login へ', cls='t tb coral')
    s.box(20, 258, 110, 60, 'Cookie', cls='purple', sub='セッション ID')
    s.text(20, 404, 'ブラウザは ID を送っている。B のメモリに、その ID のセッションがない', cls='ts amber')
    return s


def processes():
    """Day 2 との比較：同じプロセスの中では見え、別のプロセスからは見えない"""
    s = Svg(720, 330, 'Day 2 と Day 5 の、見える範囲の違い',
            '左は Day 2。1つのプロセスの中で、2人の処理を別々のスレッドが進め、1つの部品のフィールドが両方から見える。右は Day 5。A と B は別々のプロセスで、A のメモリにあるセッションは、B のメモリにはない。')
    s.text(20, 20, 'Day 2：同じプロセスの、別のスレッド', cls='t tb')
    s.rect(20, 40, 320, 230, cls='teal', rx=8)
    s.text(36, 62, 'プロセス', cls='t tb teal')
    s.box(36, 84, 120, 66, '佐藤さん', cls='gray', sub='スレッド')
    s.box(36, 184, 120, 66, '鈴木さん', cls='gray', sub='スレッド')
    s.box(220, 120, 104, 94, '条件', cls='purple', sub='1つを共有')
    s.line(160, 117, 214, 150, arrow=True)
    s.line(160, 217, 214, 184, arrow=True)
    s.text(380, 20, 'Day 5：2つのプロセス', cls='t tb')
    for name, y in (('A', 40), ('B', 164)):
        s.rect(380, y, 320, 106, cls='teal', rx=8)
        s.text(396, y + 22, f'プロセス {name}', cls='t tb teal')
    s.box(396, 76, 120, 54, 'ログイン', cls='gray')
    s.box(396, 200, 120, 54, '一覧', cls='gray')
    s.box(580, 76, 104, 54, 'セッション', cls='purple')
    s.box(580, 200, 104, 54, 'ない', cls='coral', dashed=True)
    s.line(520, 103, 574, 103, arrow=True)
    s.line(520, 227, 574, 227, arrow=True)
    s.text(20, 294, '見えて困った（上書きされた）', cls='ts amber')
    s.text(380, 294, '見えなくて困った（見つからない）', cls='ts amber')
    s.text(20, 316, 'この構成では、B の処理は、A のプロセスのメモリに置いたセッションを見られない', cls='ts amber')
    return s


def shared():
    """答えの図：セッションを DB に置く"""
    s = _frame('セッションを、A と B の両方から見える DB に置いたとき',
               'アプリ A は、ログインのとき、DB の sessions テーブルにセッションを置く。ブラウザは Cookie でセッション ID を送る。一覧を処理するアプリ B は、DB からセッションを見つけ、200 で申請一覧を返す。', 420)
    _app(s, 'A', 24)
    _app(s, 'B', 236)
    s.text(485, 100, 'セッションを置く', cls='t teal', anchor='middle')
    s.text(485, 312, 'ID で探すと、ある', cls='t teal', anchor='middle')
    s.text(485, 336, '200 で一覧を返す', cls='t tb teal', anchor='middle')
    _arrows(s)
    s.rect(602, 120, 104, 150, cls='teal', rx=8)
    s.text(654, 142, 'DB', cls='t tb teal', anchor='middle')
    s.box(608, 162, 92, 90, 'セッション', cls='purple', sub='ID → 佐藤')
    s.line(574, 110, 606, 164, arrow=True)
    s.line(606, 238, 574, 290, arrow=True)
    s.box(20, 258, 110, 60, 'Cookie', cls='purple', sub='セッション ID')
    s.text(20, 404, '振り分けは同じで、Cookie はどちらの回でも送られた。違うのは、セッションの置き場所だけ', cls='ts amber')
    return s


def attachment_screens():
    """添付画像の課題：同じ詳細画面を2回開いたときの見え方"""
    s = Svg(720, 300, '同じ申請の詳細を、2回開いた画面',
            '1回目も2回目も、申請番号1042、モニター27インチの詳細が開いている。1回目は、見積書の画像が表示された。2回目は、見積書の画像だけが表示されず、割れた画像の印が出た。')
    for x, title, ok in ((20, '14:20:11 に開いた画面', True), (370, '14:20:40 に開き直した画面', False)):
        s.text(x, 20, title, cls='t tb')
        s.rect(x, 38, 330, 240, cls='gray', rx=8)
        s.text(x + 18, 64, '申請の詳細', cls='t tb gray')
        s.text(x + 18, 94, '1042　モニター（27インチ）', cls='t gray')
        s.text(x + 18, 120, '見積書', cls='ts gray')
        if ok:
            s.rect(x + 18, 136, 294, 124, cls='purple', rx=4)
            s.text(x + 34, 160, '御見積書', cls='t tb purple')
            for i, t in enumerate(('モニター 27インチ　　1台', '合計　　38,500円')):
                s.text(x + 34, 192 + i * 28, t, cls='t purple')
        else:
            s.rect(x + 18, 136, 294, 124, cls='coral', rx=4, dashed=True)
            s.text(x + 165, 198, '× 画像が表示されない', cls='t coral', anchor='middle')
    return s


def attachment():
    """答えの図：画像の本体は A のディスクにだけある"""
    s = Svg(720, 400, '添付画像の、識別子と本体の置き場所',
            '見積書の画像 /attachments/58 へのリクエスト。DB には、添付 58 のファイル名 58.png があり、アプリ A と B のどちらからも読める。画像の本体は、アップロードを処理したアプリ A のローカルディスクにだけある。B のローカルディスクにはない。A は 200 で画像を返し、B は 404 を返す。')
    for name, y, label, cls, res, sub in (('A', 24, '58.png', 'purple', '200', 'ローカルディスクにある'), ('B', 216, '58.png がない', 'coral', '404', 'A とは別のディスク')):
        s.rect(220, y, 260, 140, cls='teal', rx=8)
        s.text(350, y + 22, f'アプリ {name} の環境', cls='t tb teal', anchor='middle')
        s.box(250, y + 48, 200, 74, label, cls=cls, sub=sub, dashed=cls == 'coral')
        s.text(20, y + 48, 'GET', cls='ts mono')
        s.text(20, y + 68, '/attachments/58', cls='t mono')
        s.line(20, y + 88, 214, y + 88, arrow=True)
        s.text(20, y + 112, f'応答は {res}', cls='t tb' + (' coral' if cls == 'coral' else ''))
    s.rect(560, 110, 144, 160, cls='teal', rx=8)
    s.text(632, 132, 'DB', cls='t tb teal', anchor='middle')
    s.box(572, 154, 120, 96, '添付 58', cls='purple', sub='名前は 58.png')
    s.line(484, 110, 554, 160, arrow=True)
    s.line(484, 280, 554, 224, arrow=True)
    s.text(20, 384, '「どのファイルか」は両方から分かる。「ファイルの中身」は A からしか読めない', cls='ts amber')
    return s


FIGURES = {'setup': setup, 'memory': memory, 'processes': processes, 'shared': shared,
           'attachment-screens': attachment_screens, 'attachment': attachment}
