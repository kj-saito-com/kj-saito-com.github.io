"""Day8（二分探索木・ヒープ・B-tree）の図を作る。出力先: assets/figures/day8/"""
from svgkit import Svg

NW, NH = 48, 34    # 木のノードの幅と高さ


def tree(s, pos, edges, styles=None, edge_styles=None):
    """木を描く。pos は {名前: (中心x, 中心y, 文字)}、edges は (親, 子)。styles は {名前: (色, 点線か)}"""
    styles = styles or {}
    edge_styles = edge_styles or {}
    for a, b in edges:
        (x1, y1, _), (x2, y2, _) = pos[a], pos[b]
        cls = edge_styles.get((a, b), 'ln')
        s.line(x1, y1 + NH / 2, x2, y2 - NH / 2, cls=cls, sw=2.4 if cls != 'ln' else 1.5)
    for name, (x, y, label) in pos.items():
        cls, dashed = styles.get(name, ('teal', False))
        s.box(x - NW / 2, y - NH / 2, NW, NH, label, cls=cls, mono=True, dashed=dashed, sw=2.2 if cls in ('amber', 'coral') else 1.2)


def cells(s, x, y, values, styles=None, w=52, h=36, index=True):
    """配列を横に並べる"""
    styles = styles or {}
    for i, v in enumerate(values):
        cls = styles.get(i, 'teal')
        if index:
            s.text(x + i * w + w / 2, y - 12, str(i), cls='ts mono', anchor='middle')
        s.box(x + i * w + 2, y, w - 4, h, str(v), cls=cls, mono=True, sw=2.2 if cls == 'amber' else 1.2)


def bst():
    """二分探索木で 40 を探す"""
    s = Svg(720, 296, '二分探索木で探す',
            '根は 50。左の子は 30、右の子は 70。30 の左は 20、右は 40。70 の左は 60、右は 80。'
            '40 を探すと、50 より小さいので左へ、30 より大きいので右へ進み、3回比べて見つかる。')
    s.text(40, 26, '二分探索木で 40 を探す', cls='t tb')
    pos = {50: (250, 70, '50'), 30: (150, 145, '30'), 70: (350, 145, '70'),
           20: (95, 220, '20'), 40: (205, 220, '40'), 60: (295, 220, '60'), 80: (405, 220, '80')}
    edges = [(50, 30), (50, 70), (30, 20), (30, 40), (70, 60), (70, 80)]
    tree(s, pos, edges, {50: ('amber', False), 30: ('amber', False), 40: ('amber', False)},
         {(50, 30): 'ln ln-amber', (30, 40): 'ln ln-amber'})
    s.text(470, 70, '① 40 < 50  →  左へ', cls='t')
    s.text(470, 145, '② 40 > 30  →  右へ', cls='t')
    s.text(470, 220, '③ 40 = 40  →  見つかった', cls='t tb')
    s.text(40, 274, '左へ進んだ時点で、50 から右（70・60・80）は、もう見なくてよい', cls='t')
    return s


def skewed():
    """入れる順番で、木の形が変わる"""
    s = Svg(720, 420, '入れる順番で、木の形が変わる',
            '左：50、30、70、20、40、60、80 の順に入れると、3段の釣り合った木になり、80 は3回比べて見つかる。'
            '右：20、30、40、50、60、70、80 の小さい順に入れると、右にだけ伸びた7段の木になり、80 は7回比べて見つかる。連結リストと同じ形になる。')
    s.text(30, 26, '50, 30, 70, 20, 40, 60, 80 の順に入れる', cls='t tb teal')
    pos = {50: (180, 80, '50'), 30: (100, 160, '30'), 70: (260, 160, '70'),
           20: (60, 240, '20'), 40: (140, 240, '40'), 60: (220, 240, '60'), 80: (300, 240, '80')}
    tree(s, pos, [(50, 30), (50, 70), (30, 20), (30, 40), (70, 60), (70, 80)])
    s.rich(30, 310, [('3段', 'tb teal'), ('：80 は、3回比べれば見つかる', '')])
    s.line(362, 16, 362, 404, cls='grid')
    s.text(384, 26, '20, 30, 40, … の小さい順に入れる', cls='t tb coral')
    keys = [20, 30, 40, 50, 60, 70, 80]
    pos = {k: (410 + i * 42, 66 + i * 46, str(k)) for i, k in enumerate(keys)}
    tree(s, pos, list(zip(keys, keys[1:])), {k: ('coral', True) for k in keys})
    s.rich(384, 396, [('7段', 'tb coral'), ('：80 は、7回比べる', '')])
    return s


HEAP_POS = [(230, 80), (140, 150), (320, 150), (90, 220), (190, 220), (270, 220), (370, 220)]


def heap_tree(s, values, styles=None, edge_styles=None, dx=0, dy=0, marks=True):
    pos = {i: (HEAP_POS[i][0] + dx, HEAP_POS[i][1] + dy, str(v)) for i, v in enumerate(values)}
    tree(s, pos, [((i - 1) // 2, i) for i in range(1, len(values))], styles, edge_styles)
    if marks:
        for i, (x, y, _) in pos.items():
            s.text(x + NW / 2 + 5, y - 10, str(i), cls='ts mono')


def heap():
    """ヒープ：木の形と、配列での置き方"""
    s = Svg(720, 350, 'ヒープと、配列での置き方',
            '根は 3、その子は 8 と 5。8 の子は 20 と 12、5 の子は 9。どの親も、子より小さいか同じ。'
            '上の段から、左から順に番号を付け、配列の 0〜5 に 3、8、5、20、12、9 と入れる。添字 i の親は (i-1)÷2、子は 2i+1 と 2i+2。')
    s.text(40, 26, '親は、どの子よりも小さいか同じ。左右の子の大小は決まっていない', cls='t tb')
    heap_tree(s, [3, 8, 5, 20, 12, 9])
    s.text(450, 80, '一番小さいものが、いつも根', cls='t tb')
    s.text(450, 128, '添字 i の親  (i - 1) / 2', cls='t')
    s.text(450, 156, '添字 i の子  2i + 1 と 2i + 2', cls='t')
    s.text(450, 204, '番号から計算できるので、', cls='ts')
    s.text(450, 224, '親や子への参照を持たなくてよい', cls='ts')
    s.text(40, 296, '配列', cls='t')
    s.rect(92, 270, 320, 50, cls='purple', rx=8)
    cells(s, 96, 277, [3, 8, 5, 20, 12, 9], index=False)
    for i in range(6):
        s.text(96 + i * 52 + 26, 335, str(i), cls='ts mono', anchor='middle')
    return s


def heap_offer():
    """ヒープに入れる"""
    s = Svg(720, 330, 'ヒープに 4 を入れる',
            '3、8、5、20、12、9 のヒープに 4 を入れる。まず一番後ろの添字6に置く。親の 5 より小さいので入れ替え、添字2へ上がる。次の親の 3 よりは大きいので止まる。配列は 3、8、4、20、12、9、5 になる。')
    s.text(30, 26, '① 一番後ろに置く', cls='t tb')
    heap_tree(s, [3, 8, 5, 20, 12, 9, 4], {6: ('amber', False)}, {(2, 6): 'ln ln-amber'}, dx=-60, marks=False)
    s.text(30, 270, '親の 5 より小さい  →  入れ替える', cls='t')
    s.line(362, 16, 362, 284, cls='grid')
    s.text(386, 26, '② 親より小さいあいだ、上がる', cls='t tb')
    heap_tree(s, [3, 8, 4, 20, 12, 9, 5], {2: ('amber', False)}, {(0, 2): 'ln ln-amber'}, dx=312, marks=False)
    s.text(386, 270, '親の 3 より大きい  →  ここで止まる', cls='t')
    s.text(30, 312, '比べるのは、上へ向かう1本の道だけ  →  段の数（約 log₂n）で終わる', cls='t')
    return s


def heap_poll():
    """ヒープから取り出す"""
    s = Svg(720, 330, 'ヒープから一番小さいものを取り出す',
            '3、8、4、20、12、9、5 のヒープから、根の 3 を取り出す。空いた根に、一番後ろの 5 を移す。子の 8 と 4 のうち小さい 4 と入れ替え、5 は添字2へ下がる。子の 9 よりは小さいので止まる。配列は 4、8、5、20、12、9 になる。')
    s.text(30, 26, '① 3 を取り出し、一番後ろの 5 を根へ', cls='t tb')
    heap_tree(s, [5, 8, 4, 20, 12, 9], {0: ('amber', False)}, {(0, 2): 'ln ln-amber'}, dx=-60, marks=False)
    s.text(30, 270, '子の 8 と 4 のうち、小さい 4 と入れ替える', cls='t')
    s.line(362, 16, 362, 284, cls='grid')
    s.text(386, 26, '② 子より大きいあいだ、下がる', cls='t tb')
    heap_tree(s, [4, 8, 5, 20, 12, 9], {2: ('amber', False)}, {(2, 5): 'ln ln-amber'}, dx=312, marks=False)
    s.text(386, 270, '子の 9 より小さい  →  ここで止まる', cls='t')
    s.text(30, 312, '根には、残った中で一番小さい 4 が来る', cls='t')
    return s


def btree():
    """B-tree：1つのノードに、たくさんのキーを入れる"""
    s = Svg(720, 336, 'B-tree のインデックスで探す',
            '根のページに 40 と 70 があり、40 より小さいもの、40 以上 70 未満、70 以上の3つに分かれる。葉のページは、10・20・30、40・50・60、70・80・90。'
            '50 を探すと、根で真ん中へ進み、2ページ読むだけで見つかる。50 から 80 までの範囲は、50 を見つけたあと、葉を右へ順に読む。')
    s.text(40, 26, '注文番号のインデックスで、50 を探す', cls='t tb')
    s.rect(270, 50, 180, 50, cls='purple', rx=8)
    for i, v in enumerate([40, 70]):
        s.box(302 + i * 62, 57, 54, 36, str(v), cls='amber', mono=True, sw=2)
    s.text(470, 75, '根のページ', cls='ts')
    leaves = [(40, [10, 20, 30]), (270, [40, 50, 60]), (500, [70, 80, 90])]
    notes = ['40 より小さい', '40 以上 70 未満', '70 以上']
    for k, (x, vals) in enumerate(leaves):
        s.line(300 + k * 60, 100, x + 90, 168, cls='ln ln-amber' if k == 1 else 'ln', arrow=True, sw=2.4 if k == 1 else 1.5)
        s.rect(x, 172, 180, 50, cls='purple', rx=8)
        for i, v in enumerate(vals):
            s.box(x + 6 + i * 57, 179, 54, 36, str(v), cls='amber' if v == 50 else 'teal', mono=True, sw=2 if v == 50 else 1.2)
        s.text(x + 90, 240, notes[k], cls='ts', anchor='middle')
    s.line(222, 197, 266, 197, cls='ln', arrow=True)
    s.line(452, 197, 496, 197, cls='ln', arrow=True)
    s.rich(40, 280, [('1件を探す', 'tb'), ('：根 → 葉 と、上から下へ読むだけ', '')])
    s.rich(40, 310, [('50〜80 の範囲', 'tb'), ('：50 を見つけたら、葉を右へ順に読む', '')])
    return s


def composite():
    """複合インデックスの並び順"""
    s = Svg(720, 406, '2つの列のインデックスの並び順',
            '会員 ID、注文日の順に並んだインデックス。M-001 の 4/02、4/15、5/01、M-002 の 4/03、4/15、M-003 の 4/01、4/15。'
            '会員 ID が M-002 のものは続いて並んでいるので、そこだけ読める。注文日が 4/15 のものは離れた場所に散らばっているので、絞れない。')
    s.text(40, 26, 'インデックス（会員 ID, 注文日）は、会員 ID の順。同じ会員の中は、注文日の順', cls='t tb')
    rows = [('M-001', '4/02'), ('M-001', '4/15'), ('M-001', '5/01'), ('M-002', '4/03'), ('M-002', '4/15'), ('M-003', '4/01'), ('M-003', '4/15')]
    for col, x, title in ((0, 40, "会員 ID = 'M-002' で探す"), (1, 390, "注文日 = '4/15' で探す")):
        s.text(x, 60, title, cls='t tb teal' if col == 0 else 't tb coral')
        for i, r in enumerate(rows):
            hit = r[0] == 'M-002' if col == 0 else r[1] == '4/15'
            y = 80 + i * 36
            cls = ('teal' if col == 0 else 'coral') if hit else 'gray'
            s.rect(x, y, 200, 32, cls=cls, dashed=hit and col == 1, sw=2 if hit else 1)
            s.text(x + 50, y + 16, r[0], cls=f't mono {cls}', anchor='middle')
            s.text(x + 150, y + 16, r[1], cls=f't mono {cls}', anchor='middle')
    s.text(252, 204, '続いて', cls='t tb teal')
    s.text(252, 226, '並んでいる', cls='t tb teal')
    s.text(602, 204, '散らばって', cls='t tb coral')
    s.text(602, 226, 'いる', cls='t tb coral')
    s.text(40, 362, '最初の M-002 まで進み、', cls='t')
    s.text(40, 384, '続きを読めばよい', cls='t')
    s.text(390, 362, '4/15 がどこにあるか、', cls='t')
    s.text(390, 384, '並び順からは分からない', cls='t')
    return s


def queue_changed():
    """PriorityQueue に入れたあとで、金額を書き換える"""
    s = Svg(720, 372, 'PriorityQueue に入れたあとで、金額を書き換えると',
            '金額の大きい順に取り出す PriorityQueue。根は A003（5000円）、その子は A004（4000円）と A001（3000円）、A004 の子は A002（1000円）。'
            'A002 の金額を 9000 に書き換えても、場所は一番下のまま。取り出すと、最初に出るのは 9000円の A002 ではなく、5000円の A003 になる。')
    w, h = 104, 46

    def draw(dx, a002, changed):
        pos = [('A003', 5000, 190, 84), ('A004', 4000, 100, 164), ('A001', 3000, 280, 164), ('A002', a002, 60, 244)]
        for a, b in ((0, 1), (0, 2), (1, 3)):
            bad = changed and (a, b) == (1, 3)
            s.line(pos[a][2] + dx, pos[a][3] + h / 2, pos[b][2] + dx, pos[b][3] - h / 2, cls='ln ln-coral' if bad else 'ln', dashed=bad, sw=2 if bad else 1.5)
        for no, amount, x, y in pos:
            bad = changed and no == 'A002'
            s.box(x + dx - w / 2, y - h / 2, w, h, no, cls='coral' if bad else 'teal', sub=f'{amount}円', dashed=bad, sw=2 if bad else 1.2)

    s.text(20, 26, '金額の大きい順に取り出すキュー', cls='t tb')
    draw(12, 1000, False)
    s.text(20, 300, '一番大きい A003 が根にある', cls='t')
    s.line(362, 16, 362, 312, cls='grid')
    s.text(384, 26, 'A002 の金額を 9000 に書き換えた', cls='t tb')
    draw(378, 9000, True)
    s.text(384, 300, '場所は変わらない。親の 4000 より大きい', cls='t coral')
    s.rich(20, 348, [('最初に取り出されるのは、5000円の A003', 'tb coral'), ('。9000円の A002 ではない', '')])
    return s


def summary():
    """Day8 のまとめ図"""
    s = Svg(720, 400, 'Day8 のまとめ',
            '4つのまとめ。1：TreeMap。キーの順に並ぶ。探す・入れるは O(log n)。以下で一番大きいキーや、範囲も取り出せる。'
            '2：PriorityQueue。一番小さいものを見るのは O(1)、入れる・取り出すのは O(log n)。中は並んでいない。'
            '3：落とし穴。二分探索木に小さい順に入れると O(n) になる。PriorityQueue を for 文で見ても順番どおりではない。入れたあとで書き換えると順番が崩れる。'
            '4：B-tree。データベースのインデックス。数段で1件にたどり着き、範囲や並べ替えにも使える。複合インデックスは左の列から使う。')
    cards = [
        (20, 20, 'purple', False, '① TreeMap（釣り合った木）',
         [('探す・入れる', 'O(log n)'), ('x 以下で一番大きいキー', 'floorEntry'), ('範囲', 'subMap')], 'いつもキーの順に並んでいる'),
        (370, 20, 'purple', False, '② PriorityQueue（ヒープ）',
         [('一番小さいものを見る', 'O(1)'), ('入れる・取り出す', 'O(log n)'), ('上位 k 件', 'O(n log k)')], '大きい順に取り出すなら、逆の Comparator'),
        (20, 210, 'coral', True, '③ 落とし穴',
         [('釣り合わない木', 'O(n) になる'), ('キューを for で見る', '順番どおりでない'), ('入れたあとの書き換え', '順番が崩れる')],
         '取り除いてから、書き換えて入れ直す'),
        (370, 210, 'teal', False, '④ B-tree（DB のインデックス）',
         [('1件を探す', '数ページ読むだけ'), ('範囲・並べ替え', '使える'), ('複合インデックス', '左の列から')], '足すほど、追加・更新は遅くなる'),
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
    'bst': bst,
    'skewed': skewed,
    'heap': heap,
    'heap-offer': heap_offer,
    'heap-poll': heap_poll,
    'btree': btree,
    'composite': composite,
    'queue-changed': queue_changed,
    'summary': summary,
}
