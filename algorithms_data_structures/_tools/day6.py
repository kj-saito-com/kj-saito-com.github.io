"""Day6（線形探索と二分探索）の図を作る。出力先: assets/figures/day6/"""
from svgkit import Svg

NOS = [2, 5, 9, 14, 20, 23, 31, 40]
CW, CH = 64, 40    # 1マスの幅と高さ


def cells(s, x, y, values, styles=None, index=True, w=CW):
    """配列を横に並べる。styles は {添字: (色, 点線か)}。None を渡した添字は、箱を描かず薄い文字だけにする（捨てた範囲）"""
    styles = styles or {}
    for i, v in enumerate(values):
        cx = x + i * w + w / 2
        if index:
            s.text(cx, y - 12, str(i), cls='ts mono', anchor='middle')
        st = styles.get(i, ('purple', False))
        if st is None:
            s.text(cx, y + CH / 2, str(v), cls='ts mono', anchor='middle')
            continue
        cls, dashed = st
        strong = cls in ('amber', 'teal', 'coral')
        s.box(x + i * w + 2, y, w - 4, CH, str(v), cls=cls, mono=True, dashed=dashed, bold=strong, sw=2 if strong else 1.2)


def linear():
    """線形探索：先頭から1件ずつ比べる"""
    s = Svg(720, 190, '線形探索',
            '並んだ8件 2、5、9、14、20、23、31、40 から 23 を探す。先頭の 2 から順に、5、9、14、20、23 と比べ、6回目に添字5で見つかる。')
    s.text(40, 26, '線形探索で 23 を探す：先頭から、1件ずつ比べる', cls='t tb')
    st = {i: ('gray', False) for i in range(8)}
    st[5] = ('teal', False)
    cells(s, 40, 72, NOS, st)
    for i in range(6):
        cx = 40 + i * CW + CW / 2
        s.text(cx, 130, f'{i + 1}回目', cls='ts teal' if i == 5 else 'ts', anchor='middle')
    s.text(570, 92, '← 添字', cls='ts')
    s.rich(40, 166, [('6回目', 'tb teal'), ('で見つかった。なければ、最後まで8回比べる', '')])
    return s


def binary():
    """二分探索：真ん中と比べて、半分を捨てる"""
    s = Svg(720, 400, '二分探索',
            '同じ8件から 23 を探す。1回目：全体の真ん中、添字4の 20 と比べる。20 は 23 より小さいので、添字0〜4 を捨てる。'
            '2回目：残った添字5〜7 の真ん中、添字6の 31 と比べる。31 は 23 より大きいので、添字6から後ろを捨てる。'
            '3回目：残った添字5の 23 と比べて、見つかる。')
    s.text(40, 26, '二分探索で 23 を探す：真ん中と比べて、半分を捨てる', cls='t tb')
    steps = [
        (0, 8, 4, 'amber', '20 < 23', 'ここまでを捨てる'),
        (5, 8, 6, 'amber', '31 > 23', 'ここから後ろを捨てる'),
        (5, 6, 5, 'teal', '23 = 23', '見つかった'),
    ]
    for k, (left, right, mid, color, cmp, note) in enumerate(steps):
        y = 84 + k * 98
        st = {i: None for i in range(8) if not left <= i < right}
        st[mid] = (color, False)
        cells(s, 40, y, NOS, st, index=True)
        s.text(40, y - 34, f'{"①②③"[k]} left は {left}、right は {right}、mid は {mid}', cls='ts')
        s.text(570, y + 10, cmp, cls=f't tb mono {color}')
        s.text(570, y + 32, note, cls='ts')
    s.rich(40, 350, [('箱の付いたマス', 'tb purple'), ('が、まだ調べていない範囲（left 以上 right 未満）', '')])
    s.rich(40, 378, [('3回', 'tb teal'), ('で見つかった。8件なら、多くても4回で終わる', '')])
    return s


def boundary():
    """境目を探す：条件を満たさない側と満たす側の境目"""
    prices = [300, 500, 800, 1000, 1000, 1000, 1500, 2000]
    s = Svg(720, 250, '境目を探す二分探索',
            '価格の順に並んだ 300、500、800、1000、1000、1000、1500、2000。「1000以上か」を調べると、添字0〜2は×、添字3〜7は○になる。'
            '×から○に切り替わる境目は1か所だけで、最初の○は添字3。'
            '値が等しいかどうかで探すと、真ん中の添字4に当たった時点で終わるので、最初の1000かどうかは分からない。')
    s.text(40, 26, '「1000 以上か」で調べると、× と ○ が1か所で分かれる', cls='t tb')
    st = {i: ('gray', False) if i < 3 else ('purple', False) for i in range(8)}
    st[3] = ('teal', False)
    cells(s, 40, 74, prices, st)
    for i, p in enumerate(prices):
        ok = p >= 1000
        s.text(40 + i * CW + CW / 2, 134, '○' if ok else '×', cls='t tb teal' if ok else 't', anchor='middle')
    bx = 40 + 3 * CW
    s.line(bx, 50, bx, 150, cls='ln ln-amber', dashed=True, sw=2)
    s.text(bx, 168, '境目', cls='ts tb amber', anchor='middle')
    s.rich(40, 200, [('最初の ○ は添字3', 'tb teal'), ('  →  ここから後ろが、1000円以上の商品', '')])
    s.text(40, 228, '「1000 と等しいか」で探すと、先に当たった添字4で終わり、最初の1000とはかぎらない', cls='ts')
    return s


def unsorted():
    """並んでいない配列を二分探索すると、あるのに見つからない"""
    vals = [2, 14, 9, 5, 20, 40, 31, 23]
    s = Svg(720, 226, '並んでいないデータを二分探索すると',
            '並んでいない 2、14、9、5、20、40、31、23 から 23 を探す。1回目は添字4の 20 と比べ、小さいので右へ進む。'
            '2回目は添字6の 31 と比べ、大きいので左へ進む。このとき、23 がある添字7を捨ててしまう。3回目は添字5の 40 と比べ、範囲が空になって -1 を返す。')
    s.text(40, 26, '並んでいない配列から、二分探索で 23 を探す', cls='t tb')
    st = {i: ('gray', False) for i in range(8)}
    for i in (4, 5, 6):
        st[i] = ('amber', False)
    st[7] = ('coral', True)
    cells(s, 40, 74, vals, st)
    for i, t in ((4, '①'), (6, '②'), (5, '③')):
        s.text(40 + i * CW + CW / 2, 132, t, cls='t tb amber', anchor='middle')
    s.text(40 + 7 * CW + CW / 2, 132, 'ここにある', cls='ts coral', anchor='middle')
    s.text(40, 168, '② の 31 は 23 より大きい  →  「31 から後ろに 23 はない」と決めて、捨ててしまう', cls='t')
    s.rich(40, 200, [('-1（ない）が返る', 'tb coral'), ('。例外は出ない', '')])
    return s


def changed_amount():
    """並べたあとで金額を書き換えると、ほかの注文まで見つからなくなる"""
    before = [500, 1000, 1500, 2000, 3000, 4000, 5000]
    after = [500, 1000, 1500, 8000, 3000, 4000, 5000]
    s = Svg(720, 350, '並べたあとで、金額を書き換えると',
            '上：金額の順に並んだ注文 500、1000、1500、2000、3000、4000、5000。3000 を探すと、真ん中の 2000 より大きいので右へ進み、添字4で見つかる。'
            '下：真ん中の注文の金額を 8000 に書き換えた。3000 を探すと、真ん中の 8000 より小さいので左へ進む。3000 の注文は書き換えていないのに、右側にあるので見つからない。')
    w = 72
    s.text(40, 26, '金額の順に並べた直後：3000 円の注文を探す', cls='t tb')
    cells(s, 40, 74, before, {3: ('amber', False), 4: ('teal', False)}, w=w)
    s.text(40 + 3.5 * w, 132, '2000 < 3000  →  右へ', cls='ts amber', anchor='middle')
    s.text(562, 94, '見つかる', cls='t tb teal')
    s.text(40, 186, '真ん中の注文の金額を、8000 に書き換えたあと', cls='t tb')
    cells(s, 40, 234, after, {3: ('amber', False), 4: ('coral', True)}, w=w)
    s.text(40 + 3.5 * w, 292, '8000 > 3000  →  左へ', cls='ts amber', anchor='middle')
    s.text(562, 254, '見つからない', cls='t tb coral')
    s.rich(40, 328, [('3000 円の注文は書き換えていない', 'tb coral'), ('のに、見つからなくなる', '')])
    return s


def summary():
    """Day6 のまとめ図"""
    s = Svg(720, 400, 'Day6 のまとめ',
            '4つのまとめ。1：線形探索。先頭から1件ずつ比べる。並んでいなくても使える。O(n)。1回だけ探すなら、これで十分。'
            '2：二分探索。真ん中と比べて半分を捨てる。並んでいることが前提。O(log n)。100万件でも、真ん中を調べるのは多くて20回。'
            '3：落とし穴。並んでいないデータでは、例外は出ず、あるのに「ない」が返ることがある。並べてから探し、並び順をそろえ、書き換えたら並べ直す。'
            '4：選び方。1回だけなら線形探索。同じ値を何度も探すなら HashMap。範囲や直近を何度も探すなら二分探索。')
    cards = [
        (20, 20, 'gray', False, '① 線形探索',
         [('先頭から1件ずつ', 'O(n)'), ('並んでいないデータ', '使える'), ('連結リスト', '使える')], '1回だけ探すなら、これで十分'),
        (370, 20, 'purple', False, '② 二分探索',
         [('真ん中と比べ、半分を捨てる', 'O(log n)'), ('100万件', '多くて20回'), ('前提', '並んでいる')], '「以上」の境目も探せる'),
        (20, 210, 'coral', True, '③ 並んでいないと、黙ってまちがえる',
         [('並べ忘れた', '並べてから探す'), ('並び順が違う', '順番をそろえる'), ('あとで書き換えた', '並べ直す')],
         '例外は出ず、「ない」が返ることがある'),
        (370, 210, 'teal', False, '④ 何度も探すときの選び方',
         [('同じ値を探す', 'HashMap'), ('範囲・直近を探す', '二分探索'), ('DB にあるデータ', 'SQL で探す')], '並べ替える手間 O(n log n) も数える'),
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
    'linear': linear,
    'binary': binary,
    'boundary': boundary,
    'unsorted': unsorted,
    'changed-amount': changed_amount,
    'summary': summary,
}
