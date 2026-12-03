"""Day1（値と参照）の図を作る。出力先: assets/figures/day1/"""
from svgkit import Svg

VW, VH = 64, 40   # 変数の箱の大きさ


def _var(s, x, y, name, value=None, cls=None):
    """変数を1つ描く。左に名前、右に箱。value があれば値を、なければ矢印の出る点を入れる。点の位置を返す"""
    s.text(x - 10, y + VH / 2, name, cls='t mono', anchor='end')
    if value is not None:
        s.box(x, y, VW, VH, value, cls=cls or 'gray', mono=True)
    else:
        s.rect(x, y, VW, VH, cls=cls or 'purple')
        s.raw(f'<circle class="fill-{cls or "purple"}" cx="{x + VW / 2:g}" cy="{y + VH / 2:g}" r="5"/>')
    return x + VW / 2, y + VH / 2


def _order(s, x, y, oid, amount, cls='teal', w=120):
    s.box(x, y, w, 46, f'注文 {oid}', cls=cls, sub=amount, sw=2 if cls == 'amber' else 1.2)


def value_and_ref():
    """int の代入は値のコピー、Order の代入は参照のコピー"""
    s = Svg(720, 350, '代入でコピーされるもの：値と参照',
            '上：int a = 3000; int b = a; と書くと、b には 3000 という値がコピーされる。b を 3500 にしても a は 3000 のまま。'
            '下：Order a = new Order(…); Order b = a; と書くと、b には参照（矢印）がコピーされる。'
            '注文の実体は1つのままで、a と b は同じ注文を指す。b.setAmount(3500) をすると、a からたどっても 3,500円になっている。')
    s.text(20, 24, 'int：値がコピーされる', cls='t tb')
    s.text(20, 50, 'int a = 3000;  int b = a;  b = 3500;', cls='ts mono')
    _var(s, 80, 74, 'a', '3000')
    _var(s, 230, 74, 'b', '3500', cls='amber')
    s.text(330, 84, 'a と b は別々の値を持つ。', cls='ts')
    s.text(330, 104, 'b を変えても、a は 3000 のまま', cls='ts')
    s.line(20, 144, 700, 144, cls='grid', sw=1)
    s.text(20, 172, 'Order：参照（矢印）がコピーされる。注文は増えない', cls='t tb')
    s.text(20, 198, 'Order a = new Order("A001", 3000);  Order b = a;  b.setAmount(3500);', cls='ts mono')
    ax, ay = _var(s, 80, 226, 'a')
    bx, by = _var(s, 80, 290, 'b')
    s.line(ax, ay, 254, 268, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(bx, by, 254, 288, cls='ln ln-purple', arrow=True, sw=1.8)
    _order(s, 260, 254, 'A001', '3,500円', cls='amber', w=140)
    s.text(430, 268, 'a も b も、同じ1つの注文を指す。', cls='ts')
    s.text(430, 288, 'b から変えると、a から見ても変わっている', cls='ts')
    return s


ROWS = [('A001', '3,000円'), ('A002', '8,000円'), ('A003', '12,000円'), ('A004', '1,500円')]


def _list(s, x, y, label, idx, cls='purple'):
    """リストを1つ描く。idx は、入っている注文の番号（ROWS の添字）。各欄の点の位置を返す"""
    w = 4 * 56 + 16
    s.rect(x, y, w, 74, cls=cls, rx=8)
    if label:
        s.text(x + 12, y + 16, label, cls=f'ts {cls}')
    dots = []
    for k in range(len(idx)):
        bx = x + 8 + k * 56
        s.rect(bx + 3, y + 30, 50, 36, cls='purple', rx=4)
        s.raw(f'<circle class="fill-purple" cx="{bx + 28:g}" cy="{y + 48:g}" r="4"/>')
        dots.append((bx + 28, y + 48))
    return dots


def _orders_row(s, y):
    """注文4件を横に並べる。上辺の中央の位置を返す"""
    tops = []
    for k, (oid, amount) in enumerate(ROWS):
        x = 200 + k * 128
        _order(s, x, y, oid, amount, w=116)
        tops.append((x + 58, y))
    return tops


def shared_list():
    """呼び出し元と呼び出し先の orders が、同じリストを指している"""
    s = Svg(720, 600, '2つの orders は、同じ1つのリストを指している',
            '上（removeIf の前）：main の変数 orders と、selectTargets の引数 orders が、同じ1つのリストを指している。'
            'リストには4つの欄があり、注文 A001・A002・A003・A004 を指している。'
            '下（removeIf の後）：リストの欄が A002 と A003 の2つに減った。リストは1つしかないので、main の orders からたどっても2件になっている。'
            '注文 A001 と A004 の金額などが変わったわけではなく、リストからの矢印がなくなった。')
    lx = 330
    for base, title, idx in ((0, '① 呼び出した直後（removeIf の前）', [0, 1, 2, 3]),
                             (300, '② removeIf の後', [1, 2])):
        s.text(20, base + 24, title, cls='t tb')
        s.text(20, base + 58, 'main（呼び出し元）', cls='ts')
        ax, ay = _var(s, 120, base + 70, 'orders')
        s.text(20, base + 136, 'selectTargets（呼び出し先）', cls='ts')
        bx, by = _var(s, 120, base + 148, 'orders')
        dots = _list(s, lx, base + 92, f'リスト（実体は1つ。{len(idx)}件）', idx, cls='purple' if base == 0 else 'amber')
        s.line(ax, ay, lx - 6, base + 118, cls='ln ln-purple', arrow=True, sw=1.8)
        s.line(bx, by, lx - 6, base + 142, cls='ln ln-purple', arrow=True, sw=1.8)
        tops = _orders_row(s, base + 222)
        for (dx, dy), k in zip(dots, idx):
            tx, ty = tops[k]
            s.line(dx, dy, tx, ty - 4, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(20, 286, 700, 286, cls='grid', sw=1)
    s.text(582, 418, '欄が2つ減った。', cls='ts amber')
    s.text(582, 438, 'main からも2件', cls='ts amber')
    return s


def pass_reference():
    """引数には参照の値がコピーされる。矢印の先を変えると届き、矢印を付け替えても届かない"""
    s = Svg(720, 470, '引数で渡すのは、参照のコピー',
            '上：メソッドの中で order.setAmount(0) をすると、矢印の先の注文が変わる。呼び出し元の order も同じ注文を指しているので、0円に見える。'
            '下：メソッドの中で order = new Order(…) をすると、メソッドの中の order の矢印だけが、新しい注文 B001 に付け替わる。'
            '呼び出し元の order は、元の注文 A001 を指したまま。')
    s.text(20, 24, '矢印の先を変える：呼び出し元からも見える', cls='t tb')
    s.text(20, 50, 'order.setAmount(0);', cls='ts mono')
    s.text(20, 78, '呼び出し元', cls='ts')
    ax, ay = _var(s, 120, 88, 'order')
    s.text(20, 148, '呼び出し先', cls='ts')
    bx, by = _var(s, 120, 158, 'order')
    _order(s, 330, 120, 'A001', '3,000円 → 0円', cls='amber', w=150)
    s.line(ax, ay, 324, 134, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(bx, by, 324, 154, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(504, 134, '注文は1つなので、', cls='ts')
    s.text(504, 154, 'どちらから見ても0円', cls='ts')
    s.line(20, 226, 700, 226, cls='grid', sw=1)
    s.text(20, 256, '矢印を付け替える：呼び出し元には届かない', cls='t tb')
    s.text(20, 282, 'order = new Order("B001", 9000);', cls='ts mono')
    s.text(20, 310, '呼び出し元', cls='ts')
    ax, ay = _var(s, 120, 320, 'order')
    s.text(20, 388, '呼び出し先', cls='ts')
    bx, by = _var(s, 120, 398, 'order', cls='amber')
    _order(s, 330, 317, 'A001', '3,000円', w=150)
    _order(s, 330, 395, 'B001', '9,000円', w=150)
    s.line(ax, ay, 324, 340, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(bx, by, 324, 418, cls='ln ln-amber', arrow=True, sw=2)
    s.line(bx, by, 324, 354, cls='ln ln-coral', dashed=True, sw=1.4)
    s.text(504, 340, '呼び出し元は A001 のまま', cls='ts')
    s.text(504, 408, '付け替わったのは、', cls='ts')
    s.text(504, 428, '呼び出し先の矢印だけ', cls='ts')
    s.text(20, 458, '点線は、付け替える前の矢印', cls='ts coral')
    return s


def null_ref():
    """null は、どこも指していないこと"""
    s = Svg(720, 190, 'null は「どこも指していない」',
            '変数 found には null が入っていて、どの注文も指していない。'
            'found.getAmount() は、矢印の先の注文に金額を聞く操作なので、矢印がないと NullPointerException になる。'
            '変数 order は注文 A001 を指しているので、order.getAmount() は 3000 を返す。')
    ax, ay = _var(s, 100, 24, 'order')
    _order(s, 270, 21, 'A001', '3,000円', w=130)
    s.line(ax, ay, 264, 44, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(430, 44, 'order.getAmount()  →  3000', cls='ts mono')
    s.rect(100, 112, VW, VH, cls='coral', dashed=True)
    s.text(90, 132, 'found', cls='t mono', anchor='end')
    s.text(132, 132, 'null', cls='t mono coral', anchor='middle')
    s.text(190, 132, '矢印がない（先に注文がない）', cls='ts coral')
    s.text(430, 122, 'found.getAmount()', cls='ts mono')
    s.text(430, 144, '→  NullPointerException', cls='ts mono coral')
    return s


def new_list():
    """新しいリストを作って返すと、元のリストは変わらない。注文は共有したまま"""
    s = Svg(720, 400, '新しいリストを作って返す',
            'main の orders は、元のリスト（4件）を指したまま。main の targets は、新しいリスト（2件）を指す。'
            '新しいリストの2つの欄は、元のリストと同じ注文 A002 と A003 を指している。'
            'リストは2つになったが、注文の実体は4つのままで、複製されていない。')
    ax, ay = _var(s, 100, 46, 'orders')
    bx, by = _var(s, 100, 302, 'targets')
    s.text(20, 22, 'main（呼び出し元）', cls='ts')
    d1 = _list(s, 330, 30, '元のリスト（4件のまま）', [0, 1, 2, 3])
    s.line(ax, ay, 324, 66, cls='ln ln-purple', arrow=True, sw=1.8)
    tops = _orders_row(s, 170)
    for (dx, dy), (tx, ty) in zip(d1, tops):
        s.line(dx, dy, tx, ty - 4, cls='ln ln-purple', arrow=True, sw=1.4)
    d2 = _list(s, 330, 286, '', [1, 2], cls='amber')
    s.text(584, 322, '新しいリスト（2件）', cls='ts amber')
    s.line(bx, by, 324, 322, cls='ln ln-purple', arrow=True, sw=1.8)
    for (dx, dy), k in zip(d2, (1, 2)):
        tx, ty = tops[k]
        s.line(dx, dy, tx, ty + 50, cls='ln ln-purple', arrow=True, sw=1.4)
    s.text(20, 384, 'リストは2つになったが、注文は増えていない（どちらのリストも、同じ A002・A003 を指す）', cls='ts')
    return s


def summary():
    """Day1 のまとめ図"""
    s = Svg(720, 400, 'Day1 のまとめ',
            '4つのまとめ。1：変数が持っているもの。int などは値そのもの、Order や List は参照（矢印）、null は矢印なし。'
            '2：代入と引数。どちらも変数の中身をコピーする。参照なら矢印のコピーで、実体は増えない。'
            '3：落とし穴。受け取ったリストを removeIf・sort・clear すると、呼び出し元のリストも変わる。別の変数に代入しても複製にならない。'
            '4：直し方。新しいリストを作って返す。渡されたリストには足し引きしない。中の注文は共有したまま（Day4）。')
    cards = [
        (20, 20, 'purple', False, '① 変数が持っているもの',
         ['int など：値そのもの', 'Order・List：参照（矢印）', 'null：どこも指していない']),
        (370, 20, 'gray', False, '② 代入と引数',
         ['変数の中身をコピーする', '参照なら、矢印のコピー', '実体（注文・リスト）は増えない']),
        (20, 210, 'coral', True, '③ 落とし穴',
         ['受け取ったリストを removeIf・sort', '→ 呼び出し元のリストも変わる', '別の変数に入れても、複製ではない']),
        (370, 210, 'teal', False, '④ 直し方',
         ['新しいリストを作って返す', '渡されたリストは変えない', '中の注文は共有したまま（Day 4）']),
    ]
    for x, y, ramp, dashed, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'value-and-ref': value_and_ref,
    'shared-list': shared_list,
    'pass-reference': pass_reference,
    'null-ref': null_ref,
    'new-list': new_list,
    'summary': summary,
}
