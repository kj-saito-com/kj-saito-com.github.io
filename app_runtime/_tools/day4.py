"""Day 4（コンテナと接続先）の図を作る。出力先: assets/figures/day4/"""
from svgkit import Svg


def _frame(title, desc, h=330):
    """パソコンの中の、ブラウザと2つのコンテナ"""
    s = Svg(720, h, title, desc)
    s.rect(8, 8, 704, h - 58, cls='gray', rx=8)
    s.text(22, 28, 'パソコン', cls='t tb gray')
    s.box(28, 110, 110, 90, 'ブラウザ', cls='gray')
    for x, name in ((262, 'app'), (532, 'db')):
        s.rect(x, 50, 166, 210, cls='teal', rx=8)
        s.text(x + 83, 72, f'コンテナ {name}', cls='t tb teal', anchor='middle')
    s.box(276, 110, 138, 90, '備品申請アプリ', cls='teal', sub='8000 番で待つ')
    s.box(546, 110, 138, 90, 'DB', cls='teal', sub='5432 番で待つ')
    return s


def setup():
    """構成（予想の前に見せる。localhost がどこを指すかは描かない）"""
    s = _frame('2つのコンテナと、つなぎたい相手',
               'パソコンの中に、ブラウザと2つのコンテナがある。コンテナ app では備品申請アプリが 8000 番で待ち、コンテナ db では DB が 5432 番で待つ。接続1はブラウザからアプリへ、接続2はアプリから DB へ。矢印は、つなぎたい相手を示す。')
    s.line(142, 155, 270, 155, arrow=True)
    s.text(200, 138, '接続1', cls='t tb', anchor='middle')
    s.line(418, 155, 540, 155, arrow=True)
    s.text(480, 138, '接続2', cls='t tb', anchor='middle')
    s.text(22, 306, '矢印は「つなぎたい相手」。いまの設定で、そこに届くとは限らない', cls='ts amber')
    return s


def localhost():
    """答えの図：アプリから見た localhost は、アプリのコンテナ自身"""
    s = _frame('同じ localhost でも、使う側によって指すものが違う',
               'ブラウザが使う localhost はパソコンを指し、8090 番からアプリのコンテナの 8000 番に届く。アプリが使う localhost はアプリのコンテナ自身を指す。そこには 5432 番で待つものがなく、接続2は断られる。DB は別のコンテナにいる。')
    s.line(142, 155, 270, 155, arrow=True)
    s.text(200, 120, 'localhost', cls='ts mono', anchor='middle')
    s.text(200, 138, ':8090', cls='ts mono', anchor='middle')
    s.path('M300 202 V226', arrow=True)
    s.rect(266, 230, 158, 26, cls='coral', rx=6, dashed=True)
    s.text(345, 243, '5432 番で待つ相手はない', cls='ts coral', anchor='middle')
    s.text(310, 214, 'localhost:5432', cls='ts mono')
    s.text(22, 296, 'ブラウザの localhost はパソコン、アプリの localhost はコンテナ app 自身', cls='ts amber')
    s.text(22, 316, 'DB は動いているが、アプリは DB のほうへ接続していない', cls='ts amber')
    return s


def db():
    """答えの図：アプリから見た接続先を db に変えた"""
    s = _frame('アプリから見た接続先を、db に変えた',
               'ブラウザは、これまでと同じ localhost の 8090 番でアプリに届く。アプリは db の 5432 番につなぎ、DB のコンテナに届く。')
    s.line(142, 155, 270, 155, arrow=True)
    s.text(200, 120, 'localhost', cls='ts mono', anchor='middle')
    s.text(200, 138, ':8090', cls='ts mono', anchor='middle')
    s.line(418, 155, 540, 155, arrow=True)
    s.text(480, 138, 'db:5432', cls='t tb mono amber', anchor='middle')
    s.text(22, 306, '変えたのは、アプリから見た DB の接続先だけ', cls='ts amber')
    return s


def vm():
    """補足の図：プロセスを、どこで区切るか"""
    s = Svg(720, 330, 'プロセスを、どこで区切るか',
            '左は直接動かす場合で、1つの OS の上でアプリと DB のプロセスが動く。中央はコンテナの場合で、OS の中心部分を共有し、プロセスがそれぞれ区切られた中で動く。右は仮想マシンの場合で、仮想マシンごとに別の OS が動き、その中でプロセスが動く。')
    for x, title in ((10, '直接動かす'), (250, 'コンテナ'), (490, '仮想マシン（VM）')):
        s.text(x + 110, 18, title, cls='t tb', anchor='middle')
    for x in (10, 250, 490):
        s.rect(x, 36, 220, 246, cls='gray', rx=8)
    for i, name in enumerate(('アプリ', 'DB')):
        dx = i * 102
        s.box(22 + dx, 96, 94, 70, name, cls='teal', sub='プロセス')
        s.rect(260 + dx, 60, 98, 122, cls='purple', rx=8)
        s.text(309 + dx, 78, 'コンテナ', cls='ts purple', anchor='middle')
        s.box(266 + dx, 96, 86, 70, name, cls='teal', sub='プロセス')
        s.rect(500 + dx, 60, 98, 168, cls='purple', rx=8)
        s.text(549 + dx, 78, 'VM', cls='ts purple', anchor='middle')
        s.box(506 + dx, 96, 86, 70, name, cls='teal', sub='プロセス')
        s.box(506 + dx, 178, 86, 40, 'OS', cls='gray')
    s.box(22, 194, 196, 40, 'OS', cls='gray')
    s.box(260, 194, 200, 40, 'OS の中心部分を共有', cls='gray')
    for x in (10, 250, 490):
        s.text(x + 110, 260, '機械（パソコンやサーバー）', cls='ts gray', anchor='middle')
    s.text(10, 310, 'どの動かし方でも、処理をするのはプロセス。区切る場所が違う', cls='ts amber')
    return s


def memory():
    """補足の図：ヒープの上限と、コンテナ全体の上限"""
    s = Svg(720, 250, 'ヒープの上限と、コンテナ全体の上限',
            '外側の枠がコンテナ全体のメモリの上限。その中に JVM のヒープがあり、それより小さい上限がある。ヒープのほかに、クラスの情報、スレッドごとの領域、JVM 自身が使う分などがあり、合計がコンテナの上限に収まる必要がある。')
    s.rect(10, 14, 700, 190, cls='gray', rx=8, sw=2)
    s.text(26, 36, 'コンテナ全体のメモリの上限', cls='t tb gray')
    s.box(26, 60, 380, 124, 'JVM のヒープ', cls='purple', sub='上限は -Xmx などで決める')
    for i, text in enumerate(('クラスの情報', 'スレッドごとの領域', 'JVM 自身が使う分など')):
        s.box(424, 60 + i * 43, 270, 38, text, cls='teal', bold=False)
    s.text(10, 230, 'ヒープが上限の内側でも、合計がコンテナの上限を越えると、プロセスごと止められる', cls='ts amber')
    return s


FIGURES = {'setup': setup, 'localhost': localhost, 'db': db, 'vm': vm, 'memory': memory}
