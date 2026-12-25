"""Day1（計算量）の図を作る。出力先: assets/figures/day1/"""
import math

from svgkit import Svg


def growth():
    """件数 n と処理の回数（O(1), O(log n), O(n), O(n log n), O(n²)）"""
    s = Svg(720, 400, '件数が増えたときの処理の回数の増え方',
            '横軸が件数n、縦軸が処理の回数。O(1)とO(log n)はほとんど増えない。O(n)はまっすぐ増える。'
            'O(n log n)はO(n)より少し急に増える。O(n²)は件数が少し増えただけで急に増え、すぐに図の上にはみ出す。')
    x0, x1, y0, y1 = 80, 520, 350, 40   # 描く範囲（y0 が下）
    nmax, vmax = 20, 100

    def px(n):
        return x0 + (x1 - x0) * n / nmax

    def py(v):
        return y0 - (y0 - y1) * v / vmax

    for v in (25, 50, 75, 100):
        s.line(x0, py(v), x1, py(v), cls='grid', sw=1)
    s.line(x0, y0, x1 + 12, y0, cls='axis', sw=1.5)
    s.line(x0, y0, x0, y1 - 12, cls='axis', sw=1.5)
    s.text(x1 + 4, y0 + 24, '件数 n →', cls='ts', anchor='end')
    s.text(x0 - 12, y1 - 4, '処理の回数', cls='ts', anchor='end')

    curves = [
        ('O(1)', lambda n: 3, 'ln ln-teal', 'teal', None),
        ('O(log n)', lambda n: math.log2(n), 'ln ln-teal', 'teal', None),
        ('O(n)', lambda n: n, 'ln ln-purple', 'purple', None),
        ('O(n log n)', lambda n: n * math.log2(n), 'ln ln-amber', 'amber', None),
        ('O(n²)', lambda n: n * n, 'ln ln-coral', 'coral', 'dash'),
    ]
    label_y = {'O(1)': py(3) + 8, 'O(log n)': py(math.log2(20)) - 12, 'O(n)': py(20),
               'O(n log n)': py(20 * math.log2(20))}
    for name, f, cls, ramp, style in curves:
        pts = []
        n = 1.0
        while n <= nmax + 1e-9:
            v = f(n)
            if v > vmax:
                # 上の線で切る（はみ出した先は描かない）
                lo, hi = n - 0.1, n
                for _ in range(30):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if f(mid) <= vmax else (lo, mid)
                pts.append((px(lo), py(vmax)))
                break
            pts.append((px(n), py(v)))
            n += 0.1
        d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        s.path(d, cls=cls, sw=3, dashed=(style == 'dash'))
        if name == 'O(n²)':
            ex, ey = pts[-1]
            s.text(ex + 10, ey + 2, 'O(n²)', cls=f't tb {ramp}')
            s.text(ex + 10, ey + 22, '少し増えただけで急に増える', cls=f'ts')
        else:
            s.text(x1 + 12, label_y[name], name, cls=f't tb {ramp}')
    s.text(x1 + 100, label_y['O(1)'] - 4, '件数が増えても', cls='ts')
    s.text(x1 + 100, label_y['O(1)'] + 14, 'ほぼ変わらない', cls='ts')
    return s


def loops():
    """1重ループは n 回、入れ子のループは n×n 回"""
    s = Svg(720, 400, '1重ループと入れ子のループの回数',
            '左：8件を1重ループで処理すると、マスが横に8個並ぶ（8回）。'
            '右：8件を入れ子のループで処理すると、8×8の64マスになる（64回）。')
    n, c, g = 8, 26, 4
    # 左：1重ループ
    lx, ly = 40, 190
    s.text(lx, 40, '1重ループ', cls='t tb')
    s.text(lx, 64, 'for (a : list) { … }', cls='ts mono')
    for i in range(n):
        s.rect(lx + i * (c + g), ly, c, c, cls='purple', rx=4)
    s.rich(lx, ly + 62, [('8 回', 'tb'), ('  ＝ n 回', '')])
    s.text(lx, ly + 88, '件数が2倍 → 回数も2倍', cls='ts')
    # 右：入れ子
    rx0, ry0 = 400, 90
    s.text(rx0, 40, '入れ子のループ', cls='t tb')
    s.text(rx0, 64, 'for (a : list) { for (b : list) { … } }', cls='ts mono')
    for r in range(n):
        for k in range(n):
            s.rect(rx0 + k * (c + g), ry0 + r * (c + g), c, c, cls='coral', rx=4)
    gy = ry0 + n * (c + g)
    s.rich(rx0, gy + 18, [('64 回', 'tb coral'), ('  ＝ n × n 回', '')])
    s.text(rx0, gy + 44, '件数が2倍 → 回数は4倍', cls='ts')
    return s


def hidden_loop():
    """List.contains はループの中のループ。HashSet.contains は平均 O(1)"""
    s = Svg(720, 400, 'ループの中の contains',
            '上：List の contains は、探す値を先頭から見つかるまで1つずつ比べるので、最大でn回比べる。'
            '注文がm件あれば、最大 m×n 回になる。'
            '下：HashSet の contains は、値から入れる場所を計算して、その場所だけを見る。'
            '1回の手間は平均 O(1) で、件数が増えてもほぼ同じ。注文がm件なら、調べる手間は平均 O(m) になる。')
    ids = ['M-01', 'M-02', 'M-03', 'M-04', 'M-05', 'M-06', 'M-07']
    # 上段：List.contains
    s.text(30, 30, 'List.contains：見つかるまで、先頭から順に比べる', cls='t tb')
    s.box(30, 70, 120, 44, 'M-07', cls='gray', sub='注文の会員ID', mono=True)
    lx, cw, gap = 210, 60, 6
    s.rect(lx - 10, 60, len(ids) * (cw + gap) + 14, 64, cls='purple', rx=8)
    for i, v in enumerate(ids):
        found = (i == len(ids) - 1)
        s.box(lx + i * (cw + gap), 72, cw, 40, v, cls='amber' if found else 'teal', mono=True,
              bold=found, sw=2 if found else 1.2)
    s.line(152, 92, lx - 14, 92, arrow=True)
    # 1つずつ比べる矢印
    for i in range(len(ids)):
        x = lx + i * (cw + gap) + cw / 2
        s.path(f'M{x - 18} 132 Q{x} 146 {x + 18} 132', cls='ln ln-coral', arrow=(i < len(ids) - 1), sw=1.5)
    s.rich(lx, 166, [('最大 n 回 比べる', 'tb coral'), ('  →  注文が m 件なら ', ''), ('最大 m × n 回', 'tb coral')])

    # 下段：HashSet.contains
    top = 220
    s.text(30, top, 'HashSet.contains：場所を計算して、そこだけ見る', cls='t tb')
    s.box(30, top + 40, 120, 44, 'M-07', cls='gray', sub='注文の会員ID', mono=True)
    s.box(200, top + 40, 120, 44, '場所を計算', cls='purple', sub='hashCode()')
    s.line(152, top + 62, 196, top + 62, arrow=True)
    bx = 380
    s.rect(bx - 10, top + 30, 6 * 46 + 42 + 20, 64, cls='purple', rx=8)
    for i in range(7):
        hit = (i == 4)
        s.box(bx + i * 46, top + 42, 42, 40, 'M-07' if hit else '', cls='amber' if hit else 'gray',
              mono=True, bold=True, sw=2 if hit else 1)
    s.line(322, top + 62, bx - 14, top + 62, arrow=True)
    s.rich(bx, top + 124, [('平均 O(1)', 'tb teal'), ('  →  注文が m 件なら ', ''), ('平均 O(m)', 'tb teal')])
    s.text(bx, top + 150, '件数が増えても手間はほぼ同じ（理由は Day 4）', cls='ts')
    return s


def doubling():
    """件数を2倍ずつ増やして測ると、O(n) は ×2、O(n²) は ×4 で増える"""
    s = Svg(720, 360, '件数を2倍ずつ増やして測る',
            '左：O(n)の処理は、件数を1000、2000、4000、8000と2倍にすると、時間も1、2、4、8と2倍ずつ増える。'
            '右：O(n²)の処理は、時間が1、4、16、64と4倍ずつ増える。')

    def panel(x, title, ramp, vals, ratio, dashed):
        base, top, bw, gap = 300, 80, 52, 22
        vmax = max(vals)
        s.text(x, 36, title, cls=f't tb')
        s.line(x - 6, base, x + 4 * (bw + gap) - gap + 10, base, cls='axis', sw=1.5)
        for i, v in enumerate(vals):
            h = max(3, (base - top) * v / vmax)
            bx = x + i * (bw + gap)
            s.rect(bx, base - h, bw, h, cls=ramp, rx=3, dashed=dashed, sw=1.5)
            s.text(bx + bw / 2, base - h - 12, str(v), cls='t tb', anchor='middle')
            s.text(bx + bw / 2, base + 18, f'{1000 * 2 ** i:,}', cls='ts', anchor='middle')
            if i > 0:
                s.text(bx - gap / 2, base + 40, ratio, cls=f't tb {ramp}', anchor='middle')
        s.text(x - 6, base + 40, '件数', cls='ts')

    panel(40, 'O(n)：件数が2倍 → 時間も2倍', 'purple', [1, 2, 4, 8], '×2', False)
    panel(400, 'O(n²)：件数が2倍 → 時間は4倍', 'coral', [1, 4, 16, 64], '×4', True)
    return s


def halving():
    """半分ずつ絞ると、16件でも4回で1件になる（log₂ 16 = 4）"""
    s = Svg(720, 360, '半分ずつ絞り込むと log n 回で終わる',
            '並んだ16件の中から目的の値を探すとき、毎回半分を捨てると、16件→8件→4件→2件→1件と、4回で1件に絞れる。'
            '件数が2倍になっても、回数は1回しか増えない。')
    cw, g, x0 = 26, 3, 170
    rows = [(0, 16), (8, 16), (8, 12), (10, 12), (11, 12)]
    labels = ['はじめ', '1回目', '2回目', '3回目', '4回目']
    s.text(40, 24, '小さい順に並んだ16件から、目的の1件を探す（真ん中と比べて、半分を捨てる）', cls='ts')
    for r, ((lo, hi), lab) in enumerate(zip(rows, labels)):
        y = 56 + r * 50
        s.text(40, y + cw / 2, lab, cls='t tb' if r else 't')
        s.text(110, y + cw / 2, f'{hi - lo}件', cls='ts')
        for i in range(16):
            if lo <= i < hi:
                cls = 'amber' if (hi - lo == 1) else 'purple'
            else:
                cls = 'gray'
            s.rect(x0 + i * (cw + g), y, cw, cw, cls=cls, rx=3, sw=1.5 if cls == 'amber' else 1)
    s.rich(40, 326, [('16件なら 4 回', 'tb'), ('、 32件なら 5 回、 100万件でも ', ''), ('約 20 回', 'tb teal')])
    return s


def summary():
    """Day1 のまとめ図"""
    s = Svg(720, 400, 'Day1 のまとめ',
            '4つのまとめ。1：ループの形で見積もる（1重はO(n)、入れ子はO(n²)、半分ずつはO(log n)）。'
            '2：隠れたループに注意。contains・indexOf、remove(0)・先頭へのadd、文字列の+= は1回ごとにO(n)かかるので、'
            'ループの中にあると外側のループの回数と掛け算になる（O(m × n)）。'
            '3：見積もりを測って確かめる。O(n)なら約×2、O(n log n)なら約×2.1、O(n²)なら約×4。倍率だけでは決めない。'
            '4：迷ったら件数の上限を確かめ、探すならSetやMapを使い、まず測ってから直す。')
    cards = [
        (20, 20, 'purple', False, '① ループの形で見積もる',
         [('1重ループ', 'O(n)'), ('入れ子のループ', 'O(n²)'), ('半分ずつ絞る', 'O(log n)')], None),
        (370, 20, 'coral', True, '② 隠れたループに注意',
         [('contains / indexOf', ''), ('remove(0) / 先頭への add', ''), ('文字列の +=', '')],
         '外側のループと掛け算 O(m × n)'),
        (20, 210, 'teal', False, '③ 見積もりを測って確かめる',
         [('O(n) の見積もり', '約 ×2'), ('O(n log n) の見積もり', '約 ×2.1'), ('O(n²) の見積もり', '約 ×4')],
         '倍率だけでは決めない'),
        (370, 210, 'gray', False, '④ 迷ったら',
         [('件数の上限を確かめる', ''), ('探すなら Set / Map', '（Day 4）'), ('まず測ってから直す', '')], None),
    ]
    for x, y, ramp, dashed, title, rows, foot in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 26, title, cls=f't tb {ramp}')
        for i, (a, b) in enumerate(rows):
            yy = y + 60 + i * 28
            s.text(x + 24, yy, a, cls=f't {ramp}')
            if b:
                s.text(x + 312, yy, b, cls=f't tb {ramp}', anchor='end')
        if foot:
            s.text(x + 24, y + 148, '→ ' + foot, cls=f't tb {ramp}')
    return s


FIGURES = {
    'growth': growth,
    'loops': loops,
    'hidden-loop': hidden_loop,
    'doubling': doubling,
    'halving': halving,
    'summary': summary,
}
