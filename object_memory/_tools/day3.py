"""Day3（可変と不変）の図を作る。出力先: assets/figures/day3/"""
from day1 import _var
from svgkit import Svg


def _slots(s, x, y, label, names, cls='purple', hot=()):
    """リストを1つ描く。names は欄に書く文字（空文字なら、矢印の出る点）。hot は強調する欄の番号。欄の中央の位置を返す"""
    w = len(names) * 86 + 14
    s.rect(x, y, w, 76, cls=cls, rx=8)
    if label:
        s.text(x + 12, y + 16, label, cls=f'ts {cls}')
    dots = []
    for k, name in enumerate(names):
        bx = x + 10 + k * 86
        s.box(bx, y + 32, 80, 34, name, cls='amber' if k in hot else 'teal', bold=False, rx=4) if name else \
            s.rect(bx, y + 32, 80, 34, cls='purple', rx=4)
        if not name:
            s.raw(f'<circle class="fill-purple" cx="{bx + 40:g}" cy="{y + 49:g}" r="4"/>')
        dots.append((bx + 40, y + 49))
    return dots


def leak():
    """getItems が内部のリストの参照を返すので、外から足せる"""
    s = Svg(720, 330, 'getItems が返したのは、注文が持っているリストそのもの',
            '注文 A001 のフィールド items（final）と、確認画面の変数 rows が、同じ1つのリストを指している。'
            '確認画面が rows に送料を足すと、リストの欄が増える。リストは1つしかないので、注文の明細も増えている。'
            'final が止めるのは、items の矢印を付け替えることだけ。矢印の先のリストは変えられる。')
    s.text(20, 24, '注文 A001 の実体', cls='ts')
    s.rect(20, 38, 210, 76, cls='teal', rx=8)
    s.text(34, 60, 'final のフィールド', cls='ts teal')
    s.text(34, 90, 'items', cls='t mono teal')
    s.rect(130, 72, 64, 34, cls='purple')
    s.raw('<circle class="fill-purple" cx="162" cy="89" r="5"/>')
    s.text(20, 166, '確認画面（ConfirmView）', cls='ts')
    ax, ay = _var(s, 130, 180, 'rows')
    _slots(s, 340, 96, 'リスト（実体は1つ）', ['ノート×2', 'ペン×1', '送料×1'], hot=(2,))
    s.line(162, 89, 334, 122, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(ax, ay, 334, 152, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(340, 194, '確認画面が足した行が、', cls='ts amber')
    s.text(340, 214, '注文の明細にも入っている', cls='ts amber')
    s.line(20, 250, 700, 250, cls='grid', sw=1)
    s.text(20, 278, 'final が止めるのは、items の矢印を付け替えることだけ', cls='t tb')
    s.text(20, 306, '矢印の先のリストに足し引きすることは、止めない', cls='ts')
    return s


def view_and_copy():
    """unmodifiableList は元のリストの見え方、copyOf は別のリスト"""
    s = Svg(720, 400, 'unmodifiableList は元のリストの見え方。copyOf は別のリスト',
            '上：Collections.unmodifiableList(base) が返す view は、base のリストをのぞく窓口。'
            'view からは足せないが、base にペンを足すと、view から見ても2件に増える。'
            '下：List.copyOf(base) が返す copy は、その時点の要素を入れた別のリスト。base にペンを足しても、copy は1件のまま。')
    s.text(20, 24, 'Collections.unmodifiableList(base)：元のリストをのぞく窓口', cls='t tb')
    ax, ay = _var(s, 80, 50, 'base')
    bx, by = _var(s, 80, 124, 'view')
    _slots(s, 420, 48, '元のリスト', ['ノート', 'ペン'], hot=(1,))
    s.line(ax, ay, 414, 70, cls='ln ln-purple', arrow=True, sw=1.8)
    s.box(210, 120, 140, 48, '窓口', cls='purple', sub='足し引きは例外')
    s.line(bx, by, 204, 144, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(350, 144, 416, 112, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(420, 144, 'base に足すと、', cls='ts amber')
    s.text(420, 164, 'view から見ても増えている', cls='ts amber')
    s.line(20, 200, 700, 200, cls='grid', sw=1)
    s.text(20, 230, 'List.copyOf(base)：変更できない、別のリスト', cls='t tb')
    ax, ay = _var(s, 80, 256, 'base')
    bx, by = _var(s, 80, 338, 'copy')
    _slots(s, 420, 238, '元のリスト', ['ノート', 'ペン'], hot=(1,))
    s.line(ax, ay, 414, 276, cls='ln ln-purple', arrow=True, sw=1.8)
    s.rect(210, 318, 140, 76, cls='purple', rx=8)
    s.text(222, 334, '足し引きは例外', cls='ts purple')
    s.box(220, 350, 72, 34, 'ノート', cls='teal', bold=False, rx=4)
    s.line(bx, by, 204, 358, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(420, 346, 'base に足しても、', cls='ts')
    s.text(420, 366, 'copy は1件のまま', cls='ts')
    return s


def shallow():
    """入れ物は別でも、中の明細は同じ実体"""
    s = Svg(720, 380, '入れ物は別でも、中の明細は同じ実体',
            '変数 original は元のリストを、変数 copied は List.copyOf で作った変更できないリストを指している。'
            '2つのリストは別の実体だが、欄から出る矢印は、どちらも同じ明細（ノートとペン）を指している。'
            'copied から取り出したノートの数量を 5 に変えると、original から見たノートも 5 になっている。')
    ax, ay = _var(s, 100, 38, 'original')
    bx, by = _var(s, 100, 288, 'copied')
    d1 = _slots(s, 300, 20, '元のリスト', ['', ''])
    d2 = _slots(s, 300, 270, '', ['', ''])
    s.line(ax, ay, 294, 58, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(bx, by, 294, 308, cls='ln ln-purple', arrow=True, sw=1.8)
    s.box(230, 158, 130, 50, 'ノート', cls='amber', sub='数量 2 → 5', sw=2)
    s.box(390, 158, 130, 50, 'ペン', cls='teal', sub='数量 1')
    for dots, ty in ((d1, 152), (d2, 214)):
        s.line(*dots[0], 300, ty, cls='ln ln-purple', arrow=True, sw=1.4)
        s.line(*dots[1], 450, ty, cls='ln ln-purple', arrow=True, sw=1.4)
    s.text(20, 174, '明細は1つずつしかない。', cls='ts amber')
    s.text(20, 194, 'どちらから見ても 5', cls='ts amber')
    s.text(500, 288, '変更できないリスト', cls='t tb purple')
    s.text(500, 312, 'add・remove は例外になる。', cls='ts')
    s.text(500, 332, '矢印の先の明細は変えられる', cls='ts')
    s.text(20, 366, 'List.copyOf が複製するのは、リスト（矢印の並び）だけ', cls='t tb')
    return s


def summary():
    """Day3 のまとめ図"""
    s = Svg(720, 400, 'Day3 のまとめ',
            '4つのまとめ。1：final。矢印の付け替えを止めるだけで、矢印の先は変えられる。'
            '2：変更できないリスト。List.copyOf は別のリスト、Collections.unmodifiableList は元のリストの見え方。'
            '3：外から変えられないクラス。受け取ったリストは複製して持ち、List.copyOf で返す。明細を足し引きできるのは、addItem などからだけになる。'
            '4：落とし穴。入れ物を変えられなくても、中の明細は変えられる。record も同じ。明細の複製は Day4。')
    cards = [
        (20, 20, 'purple', False, '① final',
         ['矢印の付け替えを止めるだけ', '矢印の先のリストには足せる', '「変わらない」とは限らない']),
        (370, 20, 'purple', False, '② 変更できないリスト',
         ['足し引きすると、例外になる', 'copyOf：別のリスト', 'unmodifiableList：元の見え方']),
        (20, 210, 'teal', False, '③ 外から変えられないようにする',
         ['受け取ったリストは、複製して持つ', 'List.copyOf で返す', '足し引きは addItem などからだけ']),
        (370, 210, 'coral', True, '④ 落とし穴',
         ['入れ物を変えられなくても、', '中の明細は変えられる', 'record も同じ（複製は Day 4）']),
    ]
    for x, y, ramp, dashed, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'leak': leak,
    'view-and-copy': view_and_copy,
    'shallow': shallow,
    'summary': summary,
}
