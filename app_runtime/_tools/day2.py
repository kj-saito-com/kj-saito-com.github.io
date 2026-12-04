"""Day 2（同時に動く処理）の図を作る。出力先: assets/figures/day2/"""
from svgkit import Svg


def _base(title, desc, number):
    s = Svg(720, 400, title, desc)
    s.rect(16, 16, 688, 336, cls='teal', rx=8)
    s.text(32, 38, 'アプリのプロセス（1つ）', cls='t tb teal')
    for name, y in (('佐藤さんの処理', 58), ('鈴木さんの処理', 206)):
        s.rect(32, y, 270, 130, cls='gray', rx=8)
        s.text(46, y + 22, name, cls='t tb gray')
        s.text(288, y + 22, 'スレッドは別', cls='ts gray', anchor='end')
    s.rect(470, 92, 218, 210, cls='teal', rx=8)
    s.text(579, 116, 'RequestCounter', cls='t tb mono teal', anchor='middle')
    s.text(579, 138, '1つだけ', cls='ts teal', anchor='middle')
    for text, y, cls in number:
        s.text(46, y, text, cls=cls)
    return s


def field():
    """答えの図：フィールドは1つ"""
    s = _base('1つの部品のフィールドを、2つの処理が使った',
              '1つのプロセスの中に、佐藤さんの処理と鈴木さんの処理があり、スレッドは別。どちらも1つだけの RequestCounter を使う。1：佐藤さんの処理が status に pending を入れる。2：鈴木さんの処理が approved で上書きする。3：佐藤さんの処理が数えると approved が使われ、2件になる。4：鈴木さんの処理も2件になる。',
              [('1 pending を入れる', 112, 't gray'), ('3 数える → 2件（5件のはず）', 154, 't tb coral'),
               ('2 approved を入れる', 260, 't gray'), ('4 数える → 2件', 302, 't gray')])
    s.box(490, 168, 178, 104, 'status = approved', cls='amber', mono=True, sub='pending は上書きされた', sw=2)
    s.line(304, 112, 484, 180, arrow=True)
    s.line(484, 206, 304, 154, arrow=True)
    s.line(304, 260, 484, 232, arrow=True)
    s.line(484, 258, 304, 302, arrow=True)
    s.text(20, 378, 'status は1つしかない。佐藤さんが数える前に、鈴木さんの条件で上書きされた', cls='ts amber')
    return s


def argument():
    """答えの図：条件はそれぞれの処理が持つ"""
    s = _base('条件は、それぞれの処理が持ち、引数で渡す',
              '1つのプロセスの中に、佐藤さんの処理と鈴木さんの処理があり、スレッドは別。どちらも1つだけの RequestCounter を使う。条件は、佐藤さんの処理が pending、鈴木さんの処理が approved を別々に持ち、数えるときに引数で渡す。佐藤さんは5件、鈴木さんは2件になる。',
              [('数える → 5件', 168, 't tb gray'), ('数える → 2件', 316, 't tb gray')])
    s.box(46, 94, 180, 50, 'status = pending', cls='purple', mono=True)
    s.box(46, 242, 180, 50, 'status = approved', cls='purple', mono=True)
    s.text(579, 200, '条件のフィールドはない', cls='t teal', anchor='middle')
    s.text(579, 226, '渡された条件で数える', cls='ts teal', anchor='middle')
    s.line(230, 119, 464, 170, arrow=True)
    s.line(464, 196, 230, 168, arrow=True)
    s.line(230, 267, 464, 230, arrow=True)
    s.line(464, 258, 230, 316, arrow=True)
    s.text(20, 378, '部品は1つのまま。条件は、リクエストごとの処理が別々に持っている', cls='ts amber')
    return s


FIGURES = {'field': field, 'argument': argument}
