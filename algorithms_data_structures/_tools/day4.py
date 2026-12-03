"""Day4（ハッシュ）の図を作る。出力先: assets/figures/day4/

図の中のハッシュ値と場所（添字）は、Java の String.hashCode() と Objects.hash() で実際に計算した値を使う。
"""
from svgkit import Svg


def _table(s, x0, y, cw, n, filled=(), hi=None):
    """長さ n の配列。filled は何か入っている場所、hi は今見ている場所"""
    s.rect(x0 - 8, y - 8, n * cw + 16, 52, cls='purple', rx=8)
    for i in range(n):
        s.text(x0 + i * cw + cw / 2, y - 22, str(i), cls='ts mono', anchor='middle')
        if i == hi:
            s.rect(x0 + i * cw + 3, y, cw - 6, 36, cls='amber', sw=2)
        else:
            s.rect(x0 + i * cw + 3, y, cw - 6, 36, cls='gray', dashed=(i not in filled))


def _chain(s, cx, y, labels, w=60, h=34, gap=22, cls='teal', dashed=False, bold=True, sw=1.2):
    """配列の場所（下の端が y）から、下に向かって Node をつなぐ"""
    for k, v in enumerate(labels):
        top = y + gap + k * (h + gap)
        s.line(cx, top - gap + 1, cx, top - 3, cls='ln', arrow=True)
        s.box(cx - w / 2, top, w, h, v, cls=cls, dashed=dashed, bold=bold, sw=1.5 if dashed else sw)


def hash_index():
    """キーから hashCode を計算し、配列の長さで割った余りを場所にする"""
    s = Svg(720, 330, 'キーから、入れる場所を計算する',
            'キー M-00042 の hashCode() は 952425262。配列の長さ 8 で割った余りは 6 なので、場所 6 に入れる。'
            '引くときも同じ計算をして、場所 6 だけを見る。ほかの場所は見ない。件数が増えても、場所を計算する手間は変わらない。')
    s.box(40, 46, 130, 52, 'M-00042', cls='gray', sub='キー')
    s.line(170, 72, 252, 72, cls='ln', arrow=True)
    s.text(211, 54, 'hashCode()', cls='ts mono', anchor='middle')
    s.box(258, 46, 150, 52, '952425262', cls='gray', sub='ハッシュ値')
    s.line(408, 72, 524, 72, cls='ln', arrow=True)
    s.text(466, 54, '8 で割った余り', cls='ts', anchor='middle')
    s.box(530, 46, 130, 52, '6', cls='amber', sub='入れる場所', sw=2)
    x0, cw, y = 70, 72, 170
    _table(s, x0, y, cw, 8, hi=6)
    s.text(x0 - 16, y - 22, '場所', cls='ts', anchor='end')
    cx = x0 + 6 * cw + cw / 2
    s.line(595, 100, cx + 6, y - 34, cls='ln ln-amber', arrow=True, sw=2)
    _chain(s, cx, y + 36, ['M-00042 → 会員'], w=140)
    s.text(40, 246, '長さ 8 の配列', cls='ts purple')
    s.rich(40, 306, [('引くときも、同じ計算をして 1か所だけ見る', 'tb teal'), ('  →  件数が増えても、場所を計算する手間は同じ', '')])
    return s


def collision():
    """同じ場所に集まったら、Node をつないで並べ、equals で確かめる"""
    s = Svg(720, 400, '衝突：同じ場所に集まったら、つないで並べる',
            '長さ8の配列。M-00002 は場所2、M-00003 は場所3に入る。M-00001 と M-00009 は、どちらも場所1になるので、つないで並べる。'
            'M-00001 を引くときは、場所1だけを見て、つながった順に equals で比べる。M-00009 は違うので次へ進み、M-00001 で見つかる。')
    x0, cw, y = 32, 82, 80
    s.text(40, 26, 'M-00001 と M-00009 は、どちらも場所 1 になった', cls='t tb')
    _table(s, x0, y, cw, 8, filled=(2, 3), hi=1)
    c = [x0 + i * cw + cw / 2 for i in range(8)]
    _chain(s, c[1], y + 36, ['M-00009', 'M-00001'], w=78, cls='coral', dashed=True, bold=False)
    _chain(s, c[2], y + 36, ['M-00002'], w=78, bold=False)
    _chain(s, c[3], y + 36, ['M-00003'], w=78, bold=False)
    s.text(390, 156, 'M-00001 を引くとき', cls='t tb')
    s.text(390, 184, '① 場所を計算する → 場所 1', cls='t')
    s.text(390, 210, '② M-00009 と equals で比べる → 違う', cls='t')
    s.text(390, 236, '③ next で次へ進む', cls='t')
    s.text(390, 262, '④ M-00001 と equals で比べる → 同じ', cls='t teal')
    s.rich(40, 318, [('hashCode', 'tb'), (' で場所を決め、', ''), ('equals', 'tb'), (' で本当に同じキーかを確かめる', '')])
    s.rich(40, 348, [('比べる回数は「その場所につながった数」だけ  →  ばらけていれば ', ''), ('平均 O(1)', 'tb teal')])
    s.rich(40, 378, [('全部が同じ場所に集まると、全件と比べる  →  ', ''), ('最悪 O(n)', 'tb coral')])
    return s


def resize():
    """件数が容量の0.75倍を超えたら、2倍の配列に移し、場所を計算し直す"""
    s = Svg(720, 480, '件数が増えたら、2倍の配列に移す',
            '上：長さ8の配列に7件が入り、8 × 0.75 = 6 件を超えた。場所1には 09 と 01 がつながっている。'
            '下：長さ16の配列を作り、全部のキーの場所を計算し直して移す。01、02、03、04 は同じ場所のまま、09 は場所9、42 は場所14、10 は場所15に移り、どの場所も1件以内になる。')
    s.text(40, 24, '① 7件目を入れて、8 × 0.75 ＝ 6 件を超えた', cls='t tb')
    x0, cw, y = 60, 60, 76
    old = {1: ['09', '01'], 2: ['02'], 3: ['03'], 4: ['04'], 6: ['42'], 7: ['10']}
    _table(s, x0, y, cw, 8, filled=old)
    for i, labels in old.items():
        _chain(s, x0 + i * cw + cw / 2, y + 36, labels, w=42, cls='coral' if len(labels) > 1 else 'teal', dashed=len(labels) > 1)
    s.text(566, 80, '01 は M-00001、', cls='ts')
    s.text(566, 100, '42 は M-00042 の略', cls='ts')
    s.text(566, 168, '場所 1 に 2件', cls='t coral')
    s.text(40, 264, '② 長さ 16 の配列を作り、全部の場所を計算し直して移す', cls='t tb')
    x1, cw1, y1 = 44, 40, 316
    new = {1: ['01'], 2: ['02'], 3: ['03'], 4: ['04'], 9: ['09'], 14: ['42'], 15: ['10']}
    moved = (9, 14, 15)
    _table(s, x1, y1, cw1, 16, filled=new)
    for i, labels in new.items():
        _chain(s, x1 + i * cw1 + cw1 / 2, y1 + 36, labels, w=34, sw=3 if i in moved else 1.2)
    s.rich(40, 434, [('太い枠', 'tb'), ('は場所が変わったもの。割る数が 8 から 16 に変わるので、', ''), ('場所の計算もやり直す', 'tb')])
    s.rich(40, 462, [('移すのは全件なので、この1回は O(n)。2倍ずつ増やすので、移す手間は', ''), ('ならすと1件あたり一定', 'tb teal')])
    return s


def order():
    """HashMap を順に見ると、入れた順ではなく、配列の場所の順に出てくる"""
    s = Svg(720, 400, 'HashMap は、入れた順を覚えていない',
            'ORDER BY で番号順に取った 3、18、101、250 を HashMap に入れる。長さ16の配列では、3は場所3、18は場所2、101は場所5、250は場所10に入る。'
            '順に見ると、配列の場所の順に 18、3、101、250 と出てきて、番号順ではなくなる。'
            'LinkedHashMap は、入れた順もつないで覚えているので、3、18、101、250 の順に出てくる。')
    s.text(40, 26, 'ORDER BY で番号順に取って、上から順に put した', cls='t tb')
    ids = [3, 18, 101, 250]
    place = {3: 3, 18: 2, 101: 5, 250: 10}
    x0, cw, y = 44, 40, 170
    for k, v in enumerate(ids):
        s.box(60 + k * 110, 48, 70, 34, str(v), cls='gray')
        if k:
            s.line(60 + k * 110 - 38, 65, 60 + k * 110 - 4, 65, cls='ln', arrow=True)
    s.text(510, 65, '入れた順', cls='ts')
    _table(s, x0, y, cw, 16, filled=place.values())
    for k, v in enumerate(ids):
        cx = x0 + place[v] * cw + cw / 2
        s.line(60 + k * 110 + 35, 84, cx, y - 34, cls='ln', dashed=True, arrow=True, sw=1.2)
        s.box(cx - 18, y, 36, 36, str(v), cls='teal', bold=False)
    s.line(x0, y + 66, x0 + 16 * cw, y + 66, cls='ln ln-coral', arrow=True, sw=2)
    s.text(x0, y + 88, '順に見るときは、配列の場所の順に見ていく', cls='ts coral')
    s.text(40, 300, 'HashMap', cls='t tb')
    s.rich(200, 300, [('18 → 3 → 101 → 250', 'tb coral'), ('　番号順ではなくなった', '')])
    s.text(40, 334, 'LinkedHashMap', cls='t tb')
    s.rich(200, 334, [('3 → 18 → 101 → 250', 'tb teal'), ('　入れた順も、つないで覚えている', '')])
    s.text(40, 374, '番号が 1, 2, 3, … と小さいうちは、場所も 1, 2, 3, … になり、たまたま順番どおりに見える', cls='ts')
    return s


def entity_hash():
    """equals だけ書いて hashCode を書かないと、別の場所を探してしまう"""
    s = Svg(720, 466, 'equals と hashCode は、必ず両方書く',
            '上：equals だけを書いた場合。入れた注文 A001 は場所2に入っている。同じ注文番号の別のインスタンスで探すと、この例では hashCode が違うので場所5を探し、見つからない。場所が同じになっても、ハッシュ値が違えば equals は呼ばれない。'
            '下：equals と hashCode を両方とも注文番号から書いた場合。別のインスタンスでも hashCode が同じなので、同じ場所0を探し、equals で同じと分かって見つかる。')
    x0, cw = 230, 54

    def row(y, title, at, look):
        s.text(40, y, title, cls='t tb')
        ty = y + 76
        _table(s, x0, ty, cw, 8, filled=(at,), hi=look)
        acx = x0 + at * cw + cw / 2
        _chain(s, acx, ty + 36, ['注文 A001'], w=96)
        s.box(40, ty - 8, 130, 52, '注文 A001', cls='gray', sub='別のインスタンス')
        lcx = x0 + look * cw + cw / 2
        # 添字の数字に重ならないよう、数字の上を通してから下ろす
        s.path(f'M105 {ty - 10} L105 {ty - 50} L{lcx:g} {ty - 50} L{lcx:g} {ty - 33}', cls='ln ln-amber', arrow=True, sw=2)
        return ty

    ty = row(24, 'equals だけ書いた：hashCode は、ほとんどの場合違う', 2, 5)
    s.text(x0 + 5 * cw - 20, ty + 72, '場所 5 を探す → 何もない', cls='t coral')
    s.rich(40, 210, [('見つからない', 'tb coral'), ('（場所が同じになっても、ハッシュ値が違えば equals は呼ばれない）', '')])
    ty = row(256, '両方とも注文番号から書いた：同じ注文番号なら hashCode も同じ', 0, 0)
    s.text(x0 + 2 * cw + 10, ty + 72, '場所 0 を探す → equals で同じと分かる', cls='t teal')
    s.rich(40, 442, [('見つかる', 'tb teal'), ('（同じ場所を探し、equals で確かめる）', '')])
    return s


def mutable_key():
    """入れたあとでキーのフィールドを書き換えると、引けなくなる"""
    s = Svg(720, 400, '入れたあとでキーを書き換えると、引けなくなる',
            'W01・P001 のキーは、場所2に入った。入れたあとで、キーの倉庫を W02 に書き換えた。キーは場所2に残ったまま。'
            '書き換えたキー（W02・P001）で引くと、場所1を探すので見つからない。'
            '元の内容のキー（W01・P001）で引くと、場所2を探すが、入っているキーはもう W02 なので、equals が false になり見つからない。'
            '在庫は入ったままなのに、どちらのキーでも引けない。')
    x0, cw, y = 60, 76, 100
    s.text(40, 26, 'W01・P001 で入れたあと、キーの倉庫を W02 に書き換えた', cls='t tb')
    _table(s, x0, y, cw, 8, filled=(2,))
    cx = x0 + 2 * cw + cw / 2
    s.line(cx, y + 37, cx, y + 59, cls='ln', arrow=True)
    s.box(cx - 90, y + 62, 180, 54, 'W01 → W02・P001', cls='coral', sub='在庫 10', dashed=True, sw=1.5)
    s.text(cx + 106, y + 78, 'キーの中身が変わっても、', cls='ts')
    s.text(cx + 106, y + 98, '入っている場所は変わらない（場所 2 のまま）', cls='ts')
    s.box(40, 246, 150, 40, 'W02・P001 で引く', cls='gray', bold=False)
    s.line(190, 266, 222, 266, cls='ln', arrow=True)
    s.rich(232, 266, [('場所 1 を探す  →  何もない  →  ', ''), ('見つからない', 'tb coral')])
    s.box(40, 300, 150, 40, 'W01・P001 で引く', cls='gray', bold=False)
    s.line(190, 320, 222, 320, cls='ln', arrow=True)
    s.rich(232, 320, [('場所 2 を探す  →  入っているキーは W02  →  ', ''), ('見つからない', 'tb coral')])
    s.rich(40, 376, [('キーには、あとから変わらないもの', 'tb teal'), ('（String や、書き換えられないクラス）を使う', '')])
    return s


def summary():
    """Day4 のまとめ図"""
    s = Svg(720, 400, 'Day4 のまとめ',
            '4つのまとめ。1：しくみ。hashCode で場所を決め、equals で確かめる。同じ場所に集まったら、つないで並べる。件数が容量の0.75倍を超えたら、2倍の配列に移す。'
            '2：計算量。ハッシュ値がばらけていれば、get と put は平均 O(1)。hashCode が偏ると最悪 O(n)。値から探す containsValue は O(n + 容量)。配列を大きくする回の put も O(n) だが、たまにしか起きない。'
            '3：落とし穴。equals だけ書くと、ほとんどの場合見つからない。キーを書き換えると引けなくなる。並び順は覚えていない。'
            '4：選び方。引くだけなら HashMap、入れた順も要るなら LinkedHashMap、キーの順なら TreeMap（Day8）。')
    cards = [
        (20, 20, 'purple', False, '① しくみ',
         [('hashCode', '場所を決める'), ('equals', '同じキーか確かめる'), ('0.75倍を超えたら', '2倍の配列に移す')], '同じ場所に集まったら、つないで並べる'),
        (370, 20, 'purple', False, '② 計算量',
         [('get・put（ばらけていれば）', '平均 O(1)'), ('hashCode が偏ると', '最悪 O(n)'), ('containsValue', 'O(n + 容量)')], 'たまに、配列を大きくする put も O(n)'),
        (20, 210, 'coral', True, '③ 落とし穴',
         [('equals だけ書く', 'ほぼ見つからない'), ('キーを書き換える', '引けなくなる'), ('並び順', '覚えていない')],
         'equals と hashCode は両方書く'),
        (370, 210, 'teal', False, '④ 選び方',
         [('キーで引くだけ', 'HashMap'), ('入れた順も要る', 'LinkedHashMap'), ('キーの順に並べる', 'TreeMap')], '（TreeMap は Day 8）'),
    ]
    for x, y, ramp, dashed, title, rows, foot in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 26, title, cls=f't tb {ramp}')
        for i, (a, b) in enumerate(rows):
            yy = y + 60 + i * 28
            s.text(x + 24, yy, a, cls=f't {ramp}')
            s.text(x + 312, yy, b, cls=f't tb {ramp}', anchor='end')
        if ramp == 'coral':
            s.text(x + 24, y + 148, '→ ' + foot, cls=f't tb {ramp}')
        else:
            s.text(x + 24, y + 148, foot, cls=f'ts {ramp}')
    return s


FIGURES = {
    'hash-index': hash_index,
    'collision': collision,
    'resize': resize,
    'order': order,
    'entity-hash': entity_hash,
    'mutable-key': mutable_key,
    'summary': summary,
}
