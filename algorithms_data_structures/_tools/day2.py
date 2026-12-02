"""Day2（配列と連結リスト）の図を作る。出力先: assets/figures/day2/"""
from svgkit import Svg


def array_memory():
    """配列は同じ大きさの箱が隙間なく並ぶので、i 番目の場所を計算で求められる"""
    s = Svg(720, 300, '配列は、i 番目の場所を計算で求められる',
            '配列は、同じ大きさの箱がメモリの上に隙間なく並んでいる。'
            '先頭の番地が1000で、1つの箱が4バイトなら、3番目の箱は 1000 + 3 × 4 = 1012 番地にある。'
            'どの番号でも1回の計算で場所が分かるので、get(i) は O(1)。')
    x0, cw, top = 40, 76, 90
    vals = ['12', '7', '30', '5', '18', '9', '21', '4']
    s.text(x0, 30, '配列 a（int が8個。1つの箱は4バイト）', cls='t tb')
    s.rect(x0 - 8, top - 8, len(vals) * cw + 16, 64, cls='purple', rx=8)
    for i, v in enumerate(vals):
        hit = (i == 3)
        s.box(x0 + i * cw + 4, top, cw - 8, 48, v, cls='amber' if hit else 'teal', sw=2 if hit else 1.2)
        s.text(x0 + i * cw + cw / 2, top - 22, f'a[{i}]', cls='ts mono', anchor='middle')
        s.text(x0 + i * cw + cw / 2, top + 76, str(1000 + 4 * i), cls='ts mono', anchor='middle')
    s.text(x0 - 8, top + 76, '番地', cls='ts', anchor='end')
    s.rich(x0, 222, [('a[3] の場所', 'tb amber'), ('  ＝  先頭の番地 1000  ＋  3 × 4  ＝  ', ''), ('1012', 'tb amber')])
    s.rich(x0, 256, [('どの番号でも、計算1回で場所が分かる  →  ', ''), ('get(i) は O(1)', 'tb teal')])
    return s


def insert_shift():
    """途中に足すと、後ろの要素を全部1つずつずらす"""
    s = Svg(720, 330, '途中に足すと、後ろが全部ずれる',
            '上：a, b, d, e の配列の2番目に c を足すには、d と e を1つずつ後ろにずらして場所をあける。'
            '下：先頭の a を取り除くと、残りの b から e までを全部1つずつ前にずらす。'
            'どちらも、ずらす要素の数は最大 n 個なので O(n)。')
    x0, cw = 60, 70

    def row(y, vals, hi=None, ghost=None):
        s.rect(x0 - 8, y - 8, 6 * cw + 16, 60, cls='purple', rx=8)
        for i, v in enumerate(vals):
            if v is None:
                continue
            cls = 'amber' if i == hi else ('coral' if ghost and i in ghost else 'teal')
            s.box(x0 + i * cw + 4, y, cw - 8, 44, v, cls=cls, dashed=(cls == 'coral'), sw=1.5 if cls != 'teal' else 1.2)

    s.text(40, 24, 'add(2, "c")：2番目に足す', cls='t tb')
    row(46, ['a', 'b', 'd', 'e', None, None])
    for i in (3, 2):
        x = x0 + i * cw + cw / 2
        s.path(f'M{x} 102 Q{x + cw / 2} 122 {x + cw - 4} 104', cls='ln ln-coral', arrow=True, sw=1.5)
    row(130, ['a', 'b', 'c', 'd', 'e', None], hi=2, ghost={3, 4})
    s.text(x0 + 6 * cw + 30, 70, 'ずらす前', cls='ts')
    s.text(x0 + 6 * cw + 30, 152, 'd, e を後ろにずらしてから', cls='ts')
    s.text(x0 + 6 * cw + 30, 172, 'c を入れる', cls='ts')

    s.text(40, 214, 'remove(0)：先頭を取り除く', cls='t tb')
    row(236, ['b', 'c', 'd', 'e', None, None], ghost={0, 1, 2, 3})
    s.text(x0 + 6 * cw + 30, 250, '残りの全部（n−1 個）を', cls='ts')
    s.text(x0 + 6 * cw + 30, 270, '1つずつ前にずらす', cls='ts')
    s.rich(40, 310, [('点線の要素', 'tb coral'), ('が動いた要素。ずらす数は最大 n 個  →  ', ''), ('O(n)', 'tb coral')])
    return s


def skip_bug():
    """番号で回しながら remove すると、次の要素を飛ばしてしまう"""
    s = Svg(720, 320, '番号で回しながら取り除くと、1つ飛ばす',
            'A, ×1, ×2, B のリストを、i を0から増やしながら見て、キャンセル（×）なら remove(i) する。'
            'i=1 で ×1 を取り除くと、×2 が1番目に詰まってくる。次は i=2 を見るので、×2 は一度も見られずに残る。')
    x0, cw = 150, 70

    def row(y, vals, label, look=None, sub=None):
        s.text(40, y + 22, label, cls='t tb')
        if sub:
            s.text(40, y + 42, sub, cls='ts')
        for i, v in enumerate(vals):
            if v is None:
                continue
            cls = 'coral' if v.startswith('×') else 'teal'
            if i == look:
                cls = 'amber'
            s.box(x0 + i * cw + 4, y, cw - 8, 44, v, cls=cls, dashed=v.startswith('×') and i != look,
                  sw=2 if i == look else 1.2)
        if look is not None:
            x = x0 + look * cw + cw / 2
            s.line(x, y - 20, x, y - 4, cls='ln ln-amber', arrow=True, sw=2)
            s.text(x + 8, y - 22, f'i = {look}', cls='ts mono')

    row(40, ['A', '×1', '×2', 'B'], '① i = 1', look=1, sub='×1 を見つけた')
    row(140, ['A', '×2', 'B', None], '② remove(1)', sub='×2 が前に詰まる')
    row(240, ['A', '×2', 'B', None], '③ i = 2', look=2, sub='×2 を飛ばした')
    s.text(x0 + 4 * cw + 20, 262, '×2 は一度も見られずに残る', cls='t tb coral')
    return s


def arraylist_grow():
    """ArrayList は容量がいっぱいになると、約1.5倍の配列を作ってコピーする"""
    s = Svg(720, 300, 'ArrayList は、いっぱいになると大きい配列にコピーする',
            '容量4の配列に a, b, c, d が入っていっぱいのとき、e を足すと、容量6の新しい配列を作り、'
            'a から d をコピーしてから e を入れる。古い配列は使われなくなる。'
            'size は入っている数、capacity は配列の長さ。')
    cw = 64
    s.text(40, 28, '① いっぱいの配列（size = 4, capacity = 4）', cls='t tb')
    x0 = 60
    s.rect(x0 - 8, 48, 4 * cw + 16, 60, cls='purple', rx=8)
    for i, v in enumerate('abcd'):
        s.box(x0 + i * cw + 4, 56, cw - 8, 44, v, cls='teal')
    s.text(x0 + 4 * cw + 30, 70, 'e を足したいが、', cls='ts')
    s.text(x0 + 4 * cw + 30, 90, '空きがない', cls='ts')

    s.text(380, 138, '② 約1.5倍（容量6）の配列を作り、', cls='t tb')
    s.text(380, 160, '全部コピーしてから e を入れる', cls='t tb')
    y2 = 186
    s.rect(x0 - 8, y2 - 8, 6 * cw + 16, 60, cls='purple', rx=8)
    for i, v in enumerate('abcde'):
        cls = 'amber' if v == 'e' else 'coral'
        s.box(x0 + i * cw + 4, y2, cw - 8, 44, v, cls=cls, dashed=(cls == 'coral'), sw=1.5)
    s.box(x0 + 5 * cw + 4, y2, cw - 8, 44, '', cls='gray', dashed=True, bold=False)
    for i in range(4):
        x = x0 + i * cw + cw / 2
        s.line(x, 104, x, y2 - 12, cls='ln ln-coral', arrow=True, sw=1.2, dashed=True)
    s.text(x0 + 6 * cw + 30, y2 + 12, 'size = 5', cls='ts mono')
    s.text(x0 + 6 * cw + 30, y2 + 32, 'capacity = 6', cls='ts mono')
    s.rich(40, 276, [('点線', 'tb coral'), ('はコピーした要素。コピーはたまにしか起きないので、ならすと末尾への追加は ', ''), ('O(1)', 'tb teal')])
    return s


def grow_cost():
    """容量を「+10ずつ」と「×1.5ずつ」で増やしたときの、コピーの合計回数"""
    s = Svg(720, 380, '容量の増やし方で、コピーの合計回数が大きく変わる',
            '横軸が足した件数（0〜1000件）、縦軸がそれまでのコピーの合計回数。'
            '容量を10個ずつ増やすと、コピーの合計は件数の2乗に比例して増え、1000件で約5万回になる。'
            '約1.5倍ずつ増やすと、件数にほぼ比例し、1000件でも約2千回で済む。')
    x0, x1, y0, y1 = 80, 540, 330, 40
    nmax, vmax = 1000, 50000

    def px(n):
        return x0 + (x1 - x0) * n / nmax

    def py(v):
        return y0 - (y0 - y1) * v / vmax

    for v in (10000, 20000, 30000, 40000, 50000):
        s.line(x0, py(v), x1, py(v), cls='grid', sw=1)
        s.text(x0 - 8, py(v), f'{v:,}', cls='ts', anchor='end')
    s.line(x0, y0, x1 + 10, y0, cls='axis', sw=1.5)
    s.line(x0, y0, x0, y1 - 10, cls='axis', sw=1.5)
    for n in (0, 250, 500, 750, 1000):
        s.text(px(n), y0 + 18, f'{n:,}', cls='ts', anchor='middle')
    s.text(x1, y0 + 40, '足した件数 →', cls='ts', anchor='end')
    s.text(x0, y1 - 22, 'コピーの合計回数', cls='ts', anchor='middle')

    def simulate(grow):
        cap, size, copies, pts = 10, 0, 0, [(0, 0)]
        for n in range(1, nmax + 1):
            if size == cap:
                copies += size
                cap = grow(cap)
            size += 1
            pts.append((n, copies))
        return pts

    plus = simulate(lambda c: c + 10)
    mult = simulate(lambda c: c + (c >> 1))
    for pts, cls, dashed in ((plus, 'ln ln-coral', True), (mult, 'ln ln-teal', False)):
        d = 'M' + ' L'.join(f'{px(n):.1f} {py(v):.1f}' for n, v in pts[::5] + [pts[-1]])
        s.path(d, cls=cls, sw=3, dashed=dashed)
    s.text(x1 + 12, py(plus[-1][1]) + 2, '10個ずつ', cls='t tb coral')
    s.text(x1 + 12, py(plus[-1][1]) + 22, f'約{plus[-1][1]:,}回', cls='ts')
    s.text(x1 + 12, py(mult[-1][1]) - 18, '約1.5倍ずつ', cls='t tb teal')
    s.text(x1 + 12, py(mult[-1][1]) + 2, f'約{mult[-1][1]:,}回', cls='ts')
    return s


def linked_list():
    """連結リスト：先頭への追加はつなぎ替えるだけ。i 番目へは先頭からたどる"""
    s = Svg(720, 360, '連結リストのしくみ',
            '上：連結リストは、値と「次の要素への矢印」を持つ箱（ノード）を、矢印でつないだもの。'
            '先頭に x を足すときは、新しいノードを作って矢印をつなぎ替えるだけなので O(1)。'
            '下：3番目の要素を読むには、先頭から矢印を3回たどる。i 番目まで i 回たどるので O(n)。')
    nw, gap = 84, 46

    def chain(y, vals, x0, colors):
        for i, v in enumerate(vals):
            x = x0 + i * (nw + gap)
            s.rect(x, y, nw, 44, cls=colors[i], rx=6, sw=1.5 if colors[i] != 'teal' else 1.2,
                   dashed=(colors[i] == 'amber'))
            s.text(x + 30, y + 22, v, cls=f't tb {colors[i]}', anchor='middle')
            s.line(x + 58, y + 4, x + 58, y + 40, cls=f'ln ln-{colors[i]}', sw=1)
            if i < len(vals) - 1:
                s.line(x + 70, y + 22, x + nw + gap - 4, y + 22, cls='ln', arrow=True, sw=1.5)
            else:
                s.text(x + 71, y + 22, '∅', cls='ts', anchor='middle')

    s.text(40, 24, '先頭に x を足す：新しいノードを作り、矢印をつなぎ替えるだけ', cls='t tb')
    s.text(40, 66, 'head', cls='ts mono')
    s.line(78, 66, 96, 66, cls='ln', arrow=True)
    chain(44, ['x', 'a', 'b', 'c'], 100, ['amber', 'teal', 'teal', 'teal'])
    s.rich(100, 122, [('動かす要素は0個', 'tb teal'), ('（配列なら全部ずらす）  →  ', ''), ('O(1)', 'tb teal')])

    s.text(40, 184, 'get(3)：先頭から矢印をたどる', cls='t tb')
    s.text(40, 226, 'head', cls='ts mono')
    s.line(78, 226, 96, 226, cls='ln', arrow=True)
    chain(204, ['x', 'a', 'b', 'c'], 100, ['teal', 'teal', 'teal', 'amber'])
    for k in range(3):
        x = 100 + k * (nw + gap) + 70
        s.path(f'M{x} 262 Q{x + (nw + gap) / 2 - 6} 288 {x + nw + gap - 12} 262', cls='ln ln-coral', arrow=True, sw=1.5)
        s.text(x + (nw + gap) / 2 - 6, 296, f'{k + 1}回', cls='ts coral', anchor='middle')
    s.rich(100, 330, [('i 番目まで i 回たどる', 'tb coral'), ('（配列なら計算1回）  →  ', ''), ('O(n)', 'tb coral')])
    return s


def reference():
    """変数には、オブジェクトそのものではなく、置き場所を指す参照が入る"""
    s = Svg(720, 330, '変数に入っているのは、オブジェクトの置き場所（参照）',
            '左：Order a = new Order(…) と書くと、オブジェクトはメモリのどこかに作られ、変数 a にはその置き場所を指す参照が入る。'
            'Order b = a と書くと、参照がコピーされ、a と b は同じ1つのオブジェクトを指す。'
            '右：連結リストのノードは、次のノードへの参照を持つ。最後のノードの next は null（どこも指さない）。')
    # 左：変数と参照
    s.text(30, 24, 'Order a = new Order(…);  Order b = a;', cls='ts mono')
    s.box(30, 60, 70, 40, 'a', cls='gray', mono=True)
    s.box(30, 150, 70, 40, 'b', cls='gray', mono=True)
    s.text(30, 218, '変数（参照が入る）', cls='ts')
    s.rect(190, 90, 150, 70, cls='teal', rx=8)
    s.text(265, 114, 'Order', cls='t tb teal', anchor='middle')
    s.text(265, 138, 'O-001 / 3,000円', cls='ts teal', anchor='middle')
    s.text(190, 182, 'オブジェクト（1つだけ）', cls='ts')
    s.path('M102 80 Q150 80 186 108', arrow=True, sw=1.8)
    s.path('M102 170 Q150 170 186 144', arrow=True, sw=1.8)
    s.text(30, 262, 'b = a は、オブジェクトをコピーせず', cls='ts')
    s.text(30, 282, '「指す先」をコピーする', cls='ts')
    # 右：ノードと next
    x0 = 400
    s.text(x0, 24, 'class Node { E value; Node next; }', cls='ts mono')
    for i, (v, y) in enumerate([('a', 60), ('b', 150), ('c', 240)]):
        s.rect(x0, y, 120, 44, cls='teal', rx=6)
        s.text(x0 + 30, y + 22, v, cls='t tb teal', anchor='middle')
        s.line(x0 + 60, y + 4, x0 + 60, y + 40, cls='ln ln-teal', sw=1)
        s.text(x0 + 90, y + 22, 'next', cls='ts mono', anchor='middle')
        if i < 2:
            s.path(f'M{x0 + 112} {y + 30} Q{x0 + 170} {y + 70} {x0 + 124} {y + 96}', arrow=True, sw=1.8)
    s.text(x0 + 140, 262, 'null（どこも指さない）', cls='ts')
    s.text(x0, 312, 'ノードどうしを参照でつないだものが連結リスト', cls='ts')
    return s


def summary():
    """Day2 のまとめ図"""
    s = Svg(720, 400, 'Day2 のまとめ',
            '4つのまとめ。1：配列（ArrayList）は、番号で読むのがO(1)、末尾に足すのがならしてO(1)、途中に足す・消すのがO(n)。'
            '2：連結リスト（LinkedList）は、先頭・末尾に足す・消すのがO(1)、番号で読むのがO(n)。'
            '3：落とし穴。番号で回しながらremoveすると1つ飛ばし、しかもO(n²)。removeIfを使う。容量を一定数ずつ増やすとO(n²)。'
            '4：迷ったら。ほとんどはArrayList。両端の出し入れはArrayDeque（Day3）。LinkedListをget(i)で回さない。')
    cards = [
        (20, 20, 'purple', False, '① 配列（ArrayList）',
         [('番号で読む get(i)', 'O(1)'), ('末尾に足す add(x)', 'ならして O(1)'), ('途中に足す・消す', 'O(n)')], None),
        (370, 20, 'purple', False, '② 連結リスト（LinkedList）',
         [('先頭・末尾に足す・消す', 'O(1)'), ('番号で読む get(i)', 'O(n)'), ('全件を順に読む（拡張 for）', 'O(n)')], None),
        (20, 210, 'coral', True, '③ 落とし穴',
         [('番号で回して remove', '飛ばす・O(n²)'), ('容量を一定数ずつ増やす', 'O(n²)'), ('LinkedList を get(i) で回す', 'O(n²)')],
         'removeIf・約1.5倍・拡張 for'),
        (370, 210, 'gray', False, '④ 迷ったら',
         [('ほとんどは', 'ArrayList'), ('両端の出し入れは', 'ArrayDeque'), ('件数が分かっていれば', '容量を指定')], '（ArrayDeque は Day 3）'),
    ]
    for x, y, ramp, dashed, title, rows, foot in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 26, title, cls=f't tb {ramp}')
        for i, (a, b) in enumerate(rows):
            yy = y + 60 + i * 28
            s.text(x + 24, yy, a, cls=f't {ramp}')
            s.text(x + 312, yy, b, cls=f't tb {ramp}', anchor='end')
        if foot:
            s.text(x + 24, y + 148, ('→ ' if ramp == 'coral' else '') + foot, cls=f'ts {ramp}' if ramp != 'coral' else f't tb {ramp}')
    return s


FIGURES = {
    'array-memory': array_memory,
    'insert-shift': insert_shift,
    'skip-bug': skip_bug,
    'arraylist-grow': arraylist_grow,
    'grow-cost': grow_cost,
    'reference': reference,
    'linked-list': linked_list,
    'summary': summary,
}
