"""Phase2 の図を作る。出力先: assets/figures/phase2/"""
from phase3 import lanes, message
from svgkit import Svg


def transfer(locked):
    """Day10：同じ口座から、2人が同時に送る（locked は、最初の SELECT に FOR UPDATE を付けたとき）"""
    a, d, b = 100, 360, 620
    if locked:
        s = Svg(720, 366, '読む前に行をロックしたとき',
                'Alice の残高は10000。Aが行をロックして読み、10000。Bも同じ行をロックしようとして待つ。'
                'Aが8000を送って確定し、残高は2000。ロックが外れてBが読むと2000なので、5000は送らない。')
    else:
        s = Svg(720, 366, '読む前に行をロックしないとき',
                'Alice の残高は10000。Aがロックせずに読み、10000。Bもロックせずに読み、10000。'
                'Aが8000を送って確定し、残高は2000。Bは10000のつもりで5000を引こうとするが、'
                '残高がマイナス3000になるので CHECK がエラーにする。')
    lanes(s, [(a, 'A', 'teal', 'Bob に 8000', 150), (d, 'Alice の口座', 'gray', '最初の残高：10000', 190),
              (b, 'B', 'teal', 'Charlie に 5000', 150)], 14, 320)

    def step(x, y, label, below, cls='', dashed=False):
        """x（A か B）から口座への矢印。文字は、その間に書く"""
        s.line(x + (6 if x < d else -6), y, d - (6 if x < d else -6), y,
               cls='ln' + (f' ln-{cls}' if cls else ''), arrow=True, dashed=dashed, sw=1.8)
        left = (a if x < d else d) + 16
        s.text(left, y - 13, label, cls='ts tb' + (f' {cls}' if cls else ''))
        s.text(left, y + 14, below, cls='ts' + (f' {cls}' if cls else ''))

    if locked:
        step(a, 104, '① ロックして読む', '10000 → 送れる')
        step(b, 164, '② ロックして読もうとする', '結果が返らない（待つ）', cls='amber', dashed=True)
        step(a, 224, '③④ 8000 を引いて確定する', '残高は 2000。ロックが外れる')
        # ②の SELECT の結果が、ここで返ってくる（新しい問い合わせではないので、口座から B への矢印にする）
        message(s, d, b, 284, '④の直後に、②の結果が返る', ['2000 → ⑤ 5000 は送らない'], back=True)
    else:
        step(a, 104, '① ロックせずに読む', '10000 → 送れる')
        step(b, 164, '② ロックせずに読む', '10000 → 送れる')
        step(a, 224, '③④ 8000 を引いて確定する', '残高は 2000')
        step(b, 284, '⑤ 5000 を引こうとする', 'CHECK がエラーにする', cls='coral', dashed=True)
    s.text(d, 344, '最後の残高：2000', cls='t tb', anchor='middle')
    return s


def book_tables():
    s = Svg(740, 304, '書籍管理のテーブル構成', '矢印は外部キーから参照先の表に向かいます。')
    s.box(15, 16, 194, 60, 'publishers', sub='id / name')
    s.box(15, 132, 194, 72, 'books', 'teal', sub='id / publisher_id')
    s.line(112, 132, 112, 76, arrow=True)
    for y, link, key, table in [(70, 'book_categories', 'category_id', 'categories'),
                                (212, 'book_authors', 'author_id', 'authors')]:
        s.box(266, y, 214, 66, link, sub='book_id / ' + key)
        s.box(540, y, 186, 66, table, 'teal', sub='id')
        s.line(266, y + 33, 209, 150 if y == 70 else 186, arrow=True)
        s.line(480, y + 33, 540, y + 33, arrow=True)
    return s


FIGURES = {
    'book-tables': book_tables,
    'transfer-lock': lambda: transfer(locked=True),
    'transfer-nolock': lambda: transfer(locked=False),
}
