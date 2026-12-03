"""Day2（同一性）の図を作る。出力先: assets/figures/day2/"""
from day1 import _var
from svgkit import Svg


def id_refs():
    """中身が同じ OrderId が2つあり、== は矢印の先が同じかを比べる"""
    s = Svg(720, 330, '中身が同じ OrderId が、2つある',
            '注文 A002 は、番号を表す OrderId の実体を指している。変数 fromList は、その同じ OrderId を指している。'
            '変数 fromScreen は、画面の入力から新しく作った、別の OrderId を指している。'
            '2つの OrderId の中身は、どちらも A002。== は矢印の先が同じ実体かを比べるので、fromScreen と注文の番号を比べると false になる。')
    ax, ay = _var(s, 120, 50, 'fromList')
    bx, by = _var(s, 120, 160, 'fromScreen')
    s.text(300, 24, 'OrderId の実体', cls='ts')
    s.box(300, 44, 150, 52, 'OrderId', cls='teal', sub='中身は A002')
    s.box(300, 154, 150, 52, 'OrderId', cls='amber', sub='中身は A002', sw=2)
    s.text(550, 24, '一覧の2件目の注文', cls='ts')
    s.rect(550, 44, 150, 52, cls='teal')
    s.text(566, 70, '注文の番号', cls='t teal')
    s.rect(656, 54, 32, 32, cls='purple', rx=4)
    s.raw('<circle class="fill-purple" cx="672" cy="70" r="4"/>')
    s.line(ax, ay, 294, 70, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(bx, by, 294, 180, cls='ln ln-purple', arrow=True, sw=1.8)
    s.path('M672 70 L672 120 L420 120 L420 102', cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(466, 172, '画面の入力から、new で', cls='ts amber')
    s.text(466, 192, '新しく作った、別の実体', cls='ts amber')
    s.line(20, 230, 700, 230, cls='grid', sw=1)
    s.text(20, 256, '注文の番号 == fromList', cls='ts mono')
    s.text(270, 256, '→  true（矢印の先が、同じ実体）', cls='ts')
    s.text(20, 282, '注文の番号 == fromScreen', cls='ts mono')
    s.text(270, 282, '→  false（中身は同じでも、矢印の先は別の実体）', cls='ts coral')
    s.text(20, 310, '== は、矢印の先の中身を見ない', cls='t tb')
    return s


def string_refs():
    """同じ文字列リテラルは1つの実体を共有し、実行中に作った文字列は別の実体になる"""
    s = Svg(720, 270, 'String を == で比べると、作り方で結果が変わる',
            'コードに "A001" と直接書いた変数 a と b は、同じ1つの文字列を指している。'
            '実行中に文字列をつないで作った変数 c は、中身が同じ A001 でも、別の文字列を指している。'
            'a == b は true、a == c は false、a.equals(c) は true になる。')
    ax, ay = _var(s, 60, 24, 'a')
    bx, by = _var(s, 60, 84, 'b')
    cx, cy = _var(s, 60, 154, 'c')
    s.box(220, 50, 130, 46, '"A001"', cls='teal', mono=True)
    s.box(220, 151, 130, 46, '"A001"', cls='amber', mono=True, sw=2)
    s.line(ax, ay, 214, 64, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(bx, by, 214, 84, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(cx, cy, 214, 174, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(370, 64, 'コードに直接書いた同じ文字列は、', cls='ts')
    s.text(370, 84, '1つの実体を使い回す', cls='ts')
    s.text(370, 164, '実行中につないで作った文字列は、', cls='ts amber')
    s.text(370, 184, '中身が同じでも、別の実体になる', cls='ts amber')
    s.line(20, 218, 700, 218, cls='grid', sw=1)
    s.text(20, 244, 'a == b  →  true', cls='ts mono')
    s.text(230, 244, 'a == c  →  false', cls='ts mono coral')
    s.text(450, 244, 'a.equals(c)  →  true', cls='ts mono')
    return s


def order_states():
    """同じ番号の注文は「同じ注文の編集前と編集後」。番号がない注文どうしは、内容が同じでも別の注文"""
    s = Svg(720, 400, '番号が同じなら同じ注文。番号がなければ、内容が同じでも別の注文',
            '上：DB から読んだ注文は、番号 A002、明細はペン×1。画面で編集した注文は、番号 A002、明細はペン×3。'
            '実体も明細も違うが、番号が同じなので、同じ注文の編集前と編集後を表している。'
            '下：新規の注文が2つあり、どちらも番号がまだなく、明細は消しゴム×1。内容は同じだが、別々に受け付けた、別の注文を表している。')

    def order(x, y, no, item, no_cls, item_cls, dashed=False):
        s.rect(x, y, 200, 88, cls='teal', rx=8)
        s.box(x + 10, y + 10, 180, 30, no, cls=no_cls, dashed=dashed)
        s.box(x + 10, y + 48, 180, 30, item, cls=item_cls, bold=False)

    s.text(20, 24, '番号が同じ：同じ注文の、編集前と編集後', cls='t tb')
    s.text(20, 52, 'DB から読んだ注文', cls='ts')
    s.text(270, 52, '画面で編集した注文', cls='ts')
    order(20, 66, '番号 A002', '明細 ペン×1', 'amber', 'gray')
    order(270, 66, '番号 A002', '明細 ペン×3', 'amber', 'gray')
    s.text(494, 92, '番号が同じ', cls='t tb amber')
    s.text(494, 116, '明細は違っても、', cls='ts')
    s.text(494, 136, '表しているのは同じ注文', cls='ts')
    s.line(20, 184, 700, 184, cls='grid', sw=1)
    s.text(20, 214, '番号がまだない：内容が同じでも、別の注文', cls='t tb')
    s.text(20, 242, '1人目の新規の注文', cls='ts')
    s.text(270, 242, '2人目の新規の注文', cls='ts')
    order(20, 256, '番号なし（null）', '明細 消しゴム×1', 'coral', 'gray', True)
    order(270, 256, '番号なし（null）', '明細 消しゴム×1', 'coral', 'gray', True)
    s.text(494, 282, '見分ける番号がない', cls='t tb coral')
    s.text(494, 306, 'たまたま内容が同じだけ。', cls='ts')
    s.text(494, 326, '1件にまとめてはいけない', cls='ts')
    s.text(20, 378, 'どちらも、実体は2つある。違うのは「何を表しているか」', cls='ts')
    return s


def summary():
    """Day2 のまとめ図"""
    s = Svg(720, 400, 'Day2 のまとめ',
            '4つのまとめ。1：同じ実体か。== は、矢印の先が同じ実体かを比べる。null や enum を比べるときに使う。'
            '2：中身が同じか。注文番号などの値は、record にして equals で比べる。String や Integer も equals で比べる。'
            '3：同じものを表すか。注文などのエンティティは、番号で比べる。番号がまだなければ、自分自身とだけ同じ。'
            '4：落とし穴。String や Integer は、== でも true になることがある。equals を書いたら、hashCode も同じフィールドから書く。')
    cards = [
        (20, 20, 'purple', False, '① 同じ実体か',
         ['== で比べる', '矢印の先が同じなら true', 'null・enum は、== でよい']),
        (370, 20, 'teal', False, '② 中身が同じか（値）',
         ['equals で比べる', '注文番号などは record にする', 'String・Integer も equals']),
        (20, 210, 'teal', False, '③ 同じものを表すか（エンティティ）',
         ['equals を書き、番号で比べる', '明細が違っても、同じ注文', '番号がなければ、自分とだけ同じ']),
        (370, 210, 'coral', True, '④ 落とし穴',
         ['String・Integer は、== でも', 'true になることがある', 'equals と hashCode は、両方書く']),
    ]
    for x, y, ramp, dashed, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'id-refs': id_refs,
    'string-refs': string_refs,
    'order-states': order_states,
    'summary': summary,
}
