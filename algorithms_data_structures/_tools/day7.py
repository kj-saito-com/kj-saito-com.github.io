"""Day7（ソートと Comparator）の図を作る。出力先: assets/figures/day7/"""
from svgkit import Svg

CW, CH = 56, 38    # 1マスの幅と高さ


def cells(s, x, y, values, styles=None, w=CW, default='purple'):
    """配列を横に並べる。styles は {添字: (色, 点線か)}"""
    styles = styles or {}
    for i, v in enumerate(values):
        cls, dashed = styles.get(i, (default, False))
        strong = cls in ('amber', 'teal', 'coral')
        s.box(x + i * w + 2, y, w - 4, CH, str(v), cls=cls, mono=True, dashed=dashed, bold=strong, sw=2 if strong else 1.2)


def insertion():
    """挿入ソート：左側の並んだ部分に、1件ずつ入れる"""
    s = Svg(720, 366, '挿入ソート',
            '20、5、31、2、14 を小さい順に並べる。最初は、先頭の 20 だけが並んだ部分。5 を 20 の前に入れて 5、20。'
            '31 はそのままの場所で 5、20、31。2 を先頭に入れて 2、5、20、31。14 を 5 と 20 の間に入れて 2、5、14、20、31 になる。')
    s.text(40, 26, '左側の「並んだ部分」に、次の1件を、正しい場所まで戻して入れる', cls='t tb')
    rows = [
        ([20, 5, 31, 2, 14], 1, None, '最初', '先頭の1件だけなら、並んでいる'),
        ([5, 20, 31, 2, 14], 2, 0, '5 を入れる', '20 を1つ後ろへずらす'),
        ([5, 20, 31, 2, 14], 3, 2, '31 を入れる', '20 より大きいので、そのまま'),
        ([2, 5, 20, 31, 14], 4, 0, '2 を入れる', '31、20、5 を1つずつ後ろへずらす'),
        ([2, 5, 14, 20, 31], 5, 2, '14 を入れる', '31、20 を1つずつ後ろへずらす'),
    ]
    for k, (vals, done, at, label, note) in enumerate(rows):
        y = 50 + k * 54
        st = {i: ('purple', False) if i < done else ('gray', False) for i in range(5)}
        if at is not None:
            st[at] = ('amber', False)
        s.text(40, y + CH / 2, label, cls='t')
        cells(s, 152, y, vals, st)
        s.text(452, y + CH / 2, note, cls='ts')
    s.rich(40, 344, [('紫', 'tb purple'), ('は並んだ部分、', ''), ('琥珀色', 'tb amber'), ('は今入れた1件、灰色はまだ入れていない部分', '')])
    return s


def merge_sort():
    """マージソート：半分に分けていき、合わせながら戻る"""
    s = Svg(720, 440, 'マージソート',
            '20、5、31、2、14、9、40、23 を、4件ずつ、2件ずつ、1件ずつに分ける。1件になったら、2つずつ合わせる。'
            '5、20 と 2、31 と 9、14 と 23、40 になり、次に 2、5、20、31 と 9、14、23、40 になり、最後に 2、5、9、14、20、23、31、40 になる。')
    w = 48
    levels = [
        (1, [[20, 5, 31, 2, 14, 9, 40, 23]], 'gray'),
        (2, [[20, 5, 31, 2], [14, 9, 40, 23]], 'gray'),
        (4, [[20, 5], [31, 2], [14, 9], [40, 23]], 'gray'),
        (8, [[20], [5], [31], [2], [14], [9], [40], [23]], 'purple'),
        (4, [[5, 20], [2, 31], [9, 14], [23, 40]], 'purple'),
        (2, [[2, 5, 20, 31], [9, 14, 23, 40]], 'purple'),
        (1, [[2, 5, 9, 14, 20, 23, 31, 40]], 'teal'),
    ]
    notes = ['分ける', '分ける', '分ける', '1件なら並んでいる', '合わせる', '合わせる', '合わせる']
    s.text(40, 26, '半分に分けていき、1件になったら、並べながら合わせる', cls='t tb')
    slot = 66    # 1件あたりの横幅（グループの中央をそろえるため、全体の幅を8等分する）
    for k, (groups, parts, cls) in enumerate(levels):
        y = 48 + k * 54
        size = 8 // groups
        for g, vals in enumerate(parts):
            cx = 36 + (g * size + size / 2) * slot
            x = cx - len(vals) * w / 2
            cells(s, x, y, vals, {}, w=w, default=cls)
        s.text(584, y + CH / 2, notes[k], cls='ts')
    return s


def merge():
    """マージ：2つの並んだ列の、先頭どうしを比べる"""
    s = Svg(720, 300, '2つの並んだ列を合わせる',
            '並んだ left は 2、5、20、31、並んだ right は 9、14、23、40。2、5、9 はもう merged に入れた。'
            '残りの先頭は left の 20 と right の 14。14 のほうが小さいので、次に merged へ入れるのは 14。')
    s.text(40, 26, '2・5・9 を入れたところ。次は、残りの先頭どうしを比べる', cls='t tb')
    left = [2, 5, 20, 31]
    right = [9, 14, 23, 40]
    for label, y, vals, done in (('left', 56, left, 2), ('right', 126, right, 1)):
        s.text(40, y + CH / 2, label, cls='t mono')
        st = {i: ('gray', False) for i in range(done)}
        st[done] = ('amber', False)
        cells(s, 110, y, vals, st)
    s.text(110 + 2.5 * CW, 108, 'i = 2', cls='ts mono amber', anchor='middle')
    s.text(110 + 1.5 * CW, 178, 'j = 1', cls='ts mono amber', anchor='middle')
    s.text(370, 75, '灰色は、もう入れたもの', cls='ts')
    s.rich(370, 145, [('20 と 14 を比べる', 'tb amber'), ('  →  小さい 14 を入れる', '')])
    s.text(40, 226, 'merged', cls='t mono')
    cells(s, 110, 207, [2, 5, 9, 14], {3: ('teal', False)})
    for i in range(4, 8):
        s.rect(110 + i * CW + 2, 207, CW - 4, CH, cls='gray', dashed=True)
    s.text(40, 276, 'どちらも並んでいるので、先頭より後ろに、もっと小さいものはない。先頭だけ見ればよい', cls='t')
    return s


def reversed_scope():
    """reversed() がかかる範囲"""
    s = Svg(720, 420, 'reversed() がかかる範囲',
            'ほしいのは、会員 ID の小さい順で、同じ会員の中は金額の大きい順。'
            '正しい書き方は、金額の比べ方だけに reversed() を付ける。結果は A003、A002、A004、A001 で、会員 M-00001 が先、その中は 3000、1000 の順。'
            'まちがった書き方は、最後に reversed() を付ける。会員 ID まで逆になり、A004、A001、A003、A002 で、会員 M-00002 が先になる。')
    s.text(40, 26, 'ほしい順：会員 ID の小さい順。同じ会員の中は、金額の大きい順', cls='t tb')

    def result(y, rows, flip):
        for i, (no, member, amount) in enumerate(rows):
            x = 40 + i * 162
            s.box(x, y, 150, 48, no, cls='coral' if flip else 'teal', sub=f'{member}  {amount}円', dashed=flip)

    s.text(40, 64, '○ 金額の比べ方だけを逆にする', cls='t tb teal')
    s.rect(40, 82, 250, 34, cls='purple')
    s.text(52, 99, '会員 ID で比べる（小さい順）', cls='t')
    s.text(302, 99, '→', cls='t', anchor='middle')
    s.rect(314, 82, 330, 34, cls='amber', sw=2)
    s.rich(326, 99, [('金額で比べる ', ''), ('.reversed()', 'mono tb')])
    result(132, [('A003', 'M-00001', 3000), ('A002', 'M-00001', 1000), ('A004', 'M-00002', 5000), ('A001', 'M-00002', 3000)], False)

    s.line(40, 212, 680, 212, cls='grid')
    s.text(40, 242, '× 最後に reversed() を付ける', cls='t tb coral')
    s.rect(40, 260, 604, 50, cls='amber', sw=2)
    s.rect(50, 268, 240, 34, cls='purple')
    s.text(62, 285, '会員 ID で比べる', cls='t')
    s.text(302, 285, '→', cls='t', anchor='middle')
    s.rect(314, 268, 190, 34, cls='purple')
    s.text(326, 285, '金額で比べる', cls='t')
    s.text(516, 285, '.reversed()', cls='t mono tb amber')
    result(326, [('A004', 'M-00002', 5000), ('A001', 'M-00002', 3000), ('A003', 'M-00001', 3000), ('A002', 'M-00001', 1000)], True)
    s.rich(40, 400, [('会員 ID まで逆になる', 'tb coral'), ('。reversed() は、それより前に書いた決まり全部にかかる', '')])
    return s


def stable():
    """安定ソート：同じ順位のものは、元の順番のまま"""
    s = Svg(720, 250, '安定ソート',
            '注文番号の順に並んだ A001（M-00002）、A002（M-00001）、A003（M-00001）、A004（M-00002）を、会員 ID だけで並べる。'
            '結果は A002、A003、A001、A004。同じ会員の中では、A002 が A003 より前、A001 が A004 より前という、元の順番が残る。')
    s.text(40, 26, '注文番号の順に並んだリストを、会員 ID だけで並べ直す', cls='t tb')
    before = [('A001', 'M-00002'), ('A002', 'M-00001'), ('A003', 'M-00001'), ('A004', 'M-00002')]
    after = [1, 2, 0, 3]
    bw, gap = 136, 162
    for i, (no, member) in enumerate(before):
        s.box(40 + i * gap, 50, bw, 48, no, cls='teal' if member == 'M-00001' else 'purple', sub=member)
    for to, frm in enumerate(after):
        no, member = before[frm]
        cls = 'teal' if member == 'M-00001' else 'purple'
        s.line(40 + frm * gap + bw / 2, 102, 40 + to * gap + bw / 2, 154, cls=f'ln ln-{cls}', arrow=True)
        s.box(40 + to * gap, 160, bw, 48, no, cls=cls, sub=member)
    s.text(40, 232, '同じ会員どうしの矢印は、交差しない  →  同じ会員の中は、注文番号の順のまま', cls='t')
    return s


def treeset_lost():
    """金額だけで比べる TreeSet に入れると、同じ金額の注文が消える"""
    s = Svg(720, 340, '金額だけで比べる TreeSet に入れると',
            '注文 A001（3000円）、A002（1000円）、A003（3000円）、A004（5000円）を、金額だけで比べる TreeSet に入れる。'
            'A003 は、先に入っている A001 と比べた結果が 0 なので、同じものとみなされて入らない。TreeSet の中は A002、A001、A004 の3件になる。'
            '金額が同じなら注文番号で比べるようにすると、A002、A001、A003、A004 の4件が全部入る。')
    orders = [('A001', 3000), ('A002', 1000), ('A003', 3000), ('A004', 5000)]
    bw, gap = 130, 150

    def row(y, items, cls, lost=None):
        for i, (no, amount) in enumerate(items):
            c = 'coral' if no == lost else cls
            s.box(120 + i * gap, y, bw, 46, no, cls=c, sub=f'{amount}円', dashed=no == lost)

    s.text(40, 26, '4件の注文を、TreeSet に入れる', cls='t tb')
    s.text(40, 69, '入れる順', cls='ts')
    row(46, orders, 'gray', lost='A003')
    s.text(40, 122, 'A003 と A001 は、金額が同じ  →  比べた結果が 0  →  「もう入っている」とみなされる', cls='t coral')

    s.rect(108, 146, 604, 66, cls='purple', rx=10)
    s.text(40, 171, '金額だけ', cls='ts tb')
    s.text(40, 189, 'で比べる', cls='ts')
    row(156, [orders[1], orders[0], orders[3]], 'teal')
    s.text(120 + 3 * gap + bw / 2, 179, '3件しかない', cls='t tb coral', anchor='middle')

    s.rect(108, 236, 604, 66, cls='purple', rx=10)
    s.text(40, 261, '金額 →', cls='ts tb')
    s.text(40, 279, '注文番号', cls='ts tb')
    row(246, [orders[1], orders[0], orders[2], orders[3]], 'teal')
    s.text(40, 324, '注文番号まで比べれば、違う注文の結果が 0 にならず、全部入る', cls='t')
    return s


def summary():
    """Day7 のまとめ図"""
    s = Svg(720, 400, 'Day7 のまとめ',
            '4つのまとめ。1：ソートの計算量。挿入ソートは O(n²)、マージソートは O(n log n)。業務では標準の sort を使う。'
            '2：Comparator。comparing で比べる項目を選び、thenComparing で同じときの次の項目、reversed で逆の順にする。'
            '3：落とし穴。引き算で比べると桁があふれるので Integer.compare を使う。最後の reversed は全体が逆になるので、逆にする項目だけに付ける。null があると例外になるので nullsLast を使う。'
            '4：比べた結果が 0 のとき。sort では元の順番のまま、TreeSet では入らない、TreeMap では値が上書きされる。最後に ID でも比べる。')
    cards = [
        (20, 20, 'gray', False, '① ソートの計算量',
         [('挿入ソート', 'O(n²)'), ('マージソート', 'O(n log n)'), ('標準の sort', 'O(n log n)')], '一番大きいものだけなら、並べずに O(n)'),
        (370, 20, 'purple', False, '② Comparator の組み立て方',
         [('比べる項目', 'comparing'), ('同じなら、次の項目', 'thenComparing'), ('逆の順', 'reversed')], '業務では、標準の sort に渡して使う'),
        (20, 210, 'coral', True, '③ 比べ方のまちがい',
         [('引き算で比べる', 'Integer.compare'), ('最後に reversed()', '逆にする項目だけに'), ('null がある', 'nullsLast')],
         '例外が出ず、順番だけ違うことが多い'),
        (370, 210, 'teal', False, '④ 比べた結果が 0 のとき',
         [('sort', '元の順番のまま'), ('TreeSet', '入らない'), ('TreeMap', '値が上書きされる')], '最後に ID でも比べて、0 にしない'),
    ]
    for x, y, ramp, dashed, title, rows, foot in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 26, title, cls=f't tb {ramp}')
        for i, (a, b) in enumerate(rows):
            yy = y + 60 + i * 28
            s.text(x + 24, yy, a, cls=f't {ramp}')
            s.text(x + 312, yy, b, cls=f't tb {ramp}', anchor='end')
        if ramp in ('coral', 'teal'):
            s.text(x + 24, y + 148, '→ ' + foot, cls=f't tb {ramp}')
        else:
            s.text(x + 24, y + 148, foot, cls=f'ts {ramp}')
    return s


FIGURES = {
    'insertion': insertion,
    'merge-sort': merge_sort,
    'merge': merge,
    'reversed': reversed_scope,
    'stable': stable,
    'treeset-lost': treeset_lost,
    'summary': summary,
}
