"""Day9（グラフ、貪欲法・動的計画法の入口）の図を作る。出力先: assets/figures/day9/"""
from svgkit import Svg

NW, NH = 46, 36    # 頂点の幅と高さ

# 路線図（本文の neighbors と同じ。演習2のテストの pageMap とも同じ）
POS = {'A': (60, 130), 'B': (160, 70), 'C': (160, 190), 'D': (260, 70), 'E': (260, 190), 'F': (360, 130), 'G': (360, 220)}
EDGES = ['AB', 'AC', 'BD', 'CD', 'CE', 'DF', 'EF']


def graph(s, dx=0, dy=0, styles=None, edge_styles=None, pos=None, edges=None):
    """路線図を描く。styles は {頂点: 色}、edge_styles は {辺: 色}"""
    styles, edge_styles = styles or {}, edge_styles or {}
    pos = pos or POS
    for e in edges or EDGES:
        (x1, y1), (x2, y2) = pos[e[0]], pos[e[1]]
        c = edge_styles.get(e)
        s.line(x1 + dx, y1 + dy, x2 + dx, y2 + dy, cls=f'ln ln-{c}' if c else 'ln', sw=3 if c else 1.5)
    for k, (x, y) in pos.items():
        cls = styles.get(k, 'teal')
        s.box(x + dx - NW / 2, y + dy - NH / 2, NW, NH, k, cls=cls, mono=True, sw=2.2 if cls == 'amber' else 1.2)


def graph_map():
    """グラフと、つながりの Map"""
    s = Svg(720, 300, 'グラフと、つながりの Map',
            '左：駅 A〜G の路線図。A は B と C、B は A と D、C は A と D と E、D は B と C と F、E は C と F、F は D と E につながる。G はどこともつながっていない。'
            '右：同じつながりを Map で表したもの。キーが駅、値がその駅から1回で行ける駅のリスト。G の値は空のリスト。')
    s.text(30, 26, '路線図（グラフ）', cls='t tb')
    graph(s)
    s.text(440, 26, 'Map（駅 → 1回で行ける駅）', cls='t tb')
    s.rect(436, 44, 254, 238, cls='purple', rx=8)
    rows = [('A', 'BC'), ('B', 'AD'), ('C', 'ADE'), ('D', 'BCF'), ('E', 'CF'), ('F', 'DE'), ('G', '')]
    for i, (k, vs) in enumerate(rows):
        y = 52 + i * 32
        s.box(446, y, 40, 27, k, cls='teal', mono=True)
        s.line(490, y + 13.5, 522, y + 13.5, arrow=True)
        for j, v in enumerate(vs):
            s.box(530 + j * 46, y, 40, 27, v, cls='gray', mono=True)
        if not vs:
            s.text(530, y + 14, '（空のリスト）', cls='ts')
    return s


def bfs():
    """幅優先探索：近い駅から順に"""
    s = Svg(720, 320, '幅優先探索で、A から近い順に調べる',
            'A から始め、1回で行ける B と C、2回で行ける D と E、3回で行ける F の順に調べる。G には着かない。'
            'キューは、A を取り出すと B・C、B を取り出すと C・D、C を取り出すと D・E、D を取り出すと E・F になる。')
    s.text(30, 26, 'A から、近い順に調べる', cls='t tb')
    pos = {'A': (60, 150), 'B': (160, 100), 'C': (160, 200), 'D': (260, 100), 'E': (260, 200), 'F': (360, 150)}
    for i, x in enumerate((60, 160, 260, 360)):
        s.rect(x - 36, 48, 72, 194, cls='gray', rx=8)
        s.text(x, 64, f'{i} 回', cls='t tb', anchor='middle')
    graph(s, pos=pos)
    s.text(30, 272, '同じ列の駅を全部調べてから、次の列へ進む', cls='t')
    s.text(30, 298, 'G には着かないので、印が付かない', cls='t')
    s.text(440, 26, 'キューの動き', cls='t tb')
    s.text(440, 56, '取り出す', cls='ts')
    s.text(540, 56, '残っているもの（前 → 後ろ）', cls='ts')
    for i, (k, q) in enumerate([('A', 'BC'), ('B', 'CD'), ('C', 'DE'), ('D', 'EF'), ('E', 'F'), ('F', '')]):
        y = 70 + i * 38
        s.box(446, y, 42, 30, k, cls='amber', mono=True, sw=2)
        s.rect(536, y - 2, 110, 34, cls='purple', rx=6)
        for j, v in enumerate(q):
            s.box(541 + j * 50, y + 1, 46, 28, v, cls='teal', mono=True)
        if not q:
            s.text(591, y + 15, '空', cls='ts', anchor='middle')
    return s


def dfs():
    """深さ優先探索：行けるところまで進む"""
    s = Svg(720, 300, '深さ優先探索で、行けるところまで進む',
            '左：深さ優先探索では A、B、D、C、E、F の順に進む。F に着くまでに5回移動している。'
            '右：幅優先探索で見つかる F までの道順は A、B、D、F で、3回の移動で着く。')
    s.text(30, 26, '深さ優先：行けるところまで進む', cls='t tb')
    pos = {k: v for k, v in POS.items() if k != 'G'}
    graph(s, dx=-20, dy=14, pos=pos, edge_styles={e: 'amber' for e in ('AB', 'BD', 'CD', 'CE', 'EF')})
    for i, k in enumerate('ABDCEF'):
        x, y = POS[k]
        s.text(x - 20, y + 14 + (30 if k in 'ACEF' else -28), '①②③④⑤⑥'[i], cls='t tb', anchor='middle')
    s.rich(30, 268, [('F に着くまでに5回移動', 'tb coral'), ('（最短ではない）', '')])
    s.line(384, 16, 384, 284, cls='grid')
    s.text(406, 26, '幅優先：最短の道順', cls='t tb')
    small = {k: (406 + (x - 37) * 0.82, y) for k, (x, y) in pos.items()}
    graph(s, dy=14, pos=small, edge_styles={e: 'amber' for e in ('AB', 'BD', 'DF')})
    s.rich(406, 268, [('3回の移動で着く', 'tb teal')])
    return s


def job_order():
    """前提の順に並べる"""
    s = Svg(720, 350, '前提が全部終わったジョブから、順に動かす',
            '取込は前提なし、単価更新は取込を、集計は単価更新を、請求は取込と集計の両方を待つ。残りの前提の数は、取込 0、単価更新 1、集計 1、請求 2。'
            '取込が終わると、単価更新は 0、請求は 1 になる。請求は、集計も終わって 0 になるまで動かせない。')
    s.text(30, 26, '矢印は「終わったら、次へ」。数字は、まだ終わっていない前提の数', cls='t tb')
    jobs = [('取込', 30), ('単価更新', 206), ('集計', 382), ('請求', 558)]
    counts = [
        (['0', '1', '1', '2'], 0),
        (['済', '0', '1', '1'], 1),
        (['済', '済', '0', '1'], 2),
        (['済', '済', '済', '0'], 3),
    ]
    for i, (name, x) in enumerate(jobs):
        s.box(x, 92, 130, 42, name, cls='teal', bold=True)
        if i < 3:
            s.line(x + 132, 113, x + 172, 113, arrow=True)
    s.path('M95,90 C95,44 623,44 623,86', cls='ln', arrow=True)
    for r, (vals, ready) in enumerate(counts):
        y = 160 + r * 42
        for i, (_, x) in enumerate(jobs):
            cls = 'amber' if i == ready else 'gray'
            s.box(x + 40, y, 50, 28, vals[i], cls=cls, mono=vals[i] != '済', sw=2.2 if i == ready else 1)
    s.text(30, 332, '0 になったジョブ（枠の濃いもの）だけが動かせる。請求は、両方の前提が終わるまで待つ', cls='t')
    return s


def greedy():
    """貪欲法が、一番よい答えにならない例"""
    s = Svg(720, 250, '6個を、4個入り・3個入り・1個入りの箱に詰める',
            '大きい箱から詰める貪欲法では、4個入り1箱と1個入り2箱で、3箱になる。一番少ないのは、3個入り2箱で、2箱。')
    s.text(30, 26, '6個を、4個入り・3個入り・1個入りの箱に、ちょうど詰める', cls='t tb')

    def box(x, y, n, cls, dashed=False):
        w = 14 + n * 36
        s.rect(x, y, w, 50, cls='purple', rx=8)
        for i in range(n):
            s.box(x + 9 + i * 36, y + 10, 32, 30, '', cls=cls, dashed=dashed)
        return x + w + 12

    s.text(30, 66, '大きい箱から詰める（貪欲法）', cls='t tb coral')
    x = 30
    for n in (4, 1, 1):
        x = box(x, 84, n, 'coral', True)
    s.text(x + 16, 110, '3箱', cls='t tb coral')
    s.text(30, 168, '一番少ない詰め方', cls='t tb teal')
    x = 30
    for n in (3, 3):
        x = box(x, 186, n, 'teal')
    s.text(x + 16, 212, '2箱', cls='t tb teal')
    return s


def dp():
    """動的計画法の表"""
    s = Svg(720, 300, '小さい個数から順に、答えを表に入れる',
            '0個から6個までの箱の数の表。0個は0、1個は1、2個は2、3個は1、4個は1、5個は2。6個の答えは、最後の1箱を4個入りにすると2個の答え2に1を足して3、'
            '3個入りにすると3個の答え1に1を足して2、1個入りにすると5個の答え2に1を足して3。一番小さい2になる。')
    s.text(30, 26, '6個の答えは、もう表にある答えから作れる', cls='t tb')
    s.text(30, 66, '個数', cls='t')
    s.text(30, 108, '箱の数', cls='t')
    s.rect(98, 84, 7 * 84 + 8, 50, cls='purple', rx=8)
    vals = ['0', '1', '2', '1', '1', '2', '2']
    for i, v in enumerate(vals):
        x = 104 + i * 84
        s.text(x + 38, 66, str(i), cls='t mono', anchor='middle')
        s.box(x, 91, 76, 36, v, cls='amber' if i == 6 else 'teal', mono=True, sw=2.2 if i == 6 else 1.2)
    rows = [('最後の1箱が4個入り', '残り2個の答え 2 + 1 = 3箱', ''),
            ('最後の1箱が3個入り', '残り3個の答え 1 + 1 = 2箱', '← 一番少ない'),
            ('最後の1箱が1個入り', '残り5個の答え 2 + 1 = 3箱', '')]
    for i, (a, b, c) in enumerate(rows):
        y = 170 + i * 32
        best = bool(c)
        s.text(60, y, a, cls='t tb teal' if best else 't')
        s.text(250, y, b, cls='t tb teal' if best else 't')
        if c:
            s.text(470, y, c, cls='t tb teal')
    s.text(30, 280, '3通りを試して、一番小さい 2 を、表に入れる', cls='t')
    return s


def visited_entity():
    """訪問済みをエンティティで覚えると、終わらない"""
    s = Svg(720, 346, '訪問済みをエンティティで覚えると、終わらない',
            '上：注文 A001 から、つながっている A002 を取り出す。A002 から取り出した A001 は、DB から取り直した別のインスタンスなので、エンティティの Set にはないと判定され、またキューに入る。これが繰り返されて終わらない。'
            '下：注文番号の Set で覚えると、A001 はもう入っているので、キューに入れない。A002 から見つかる A003 までの3件で終わる。')
    s.text(30, 26, 'Set<OrderEntity> で覚える', cls='t tb coral')
    xs = [30, 200, 370, 540]
    for i, (x, t, sub) in enumerate(zip(xs, ['A001', 'A002', 'A001', 'A002'], ['最初の注文', '取り出した注文', '別のインスタンス', '別のインスタンス'])):
        new = i >= 2
        s.box(x, 48, 126, 50, t, cls='coral' if new else 'teal', sub=sub, dashed=new, sw=2 if new else 1.2)
        s.line(x + 128, 73, x + 166, 73, cls='ln ln-coral' if i >= 1 else 'ln', arrow=True, dashed=i >= 1)
    s.text(30, 126, 'equals がないので、取り直した A001 は「まだ調べていない注文」に見える', cls='t coral')
    s.text(30, 150, '→ また調べて、また取り直す。終わらない', cls='t tb coral')
    s.line(30, 176, 690, 176, cls='grid')
    s.text(30, 204, 'Set<String> で、注文番号を覚える', cls='t tb teal')
    for x, t, sub in zip(xs, ['A001', 'A002', 'A001'], ['最初の注文', '取り出した注文', 'もう Set にある']):
        s.box(x, 226, 126, 50, t, cls='gray' if sub.startswith('もう') else 'teal', sub=sub)
    s.line(158, 251, 196, 251, arrow=True)
    s.line(328, 251, 366, 251, arrow=True)
    s.text(514, 251, 'キューに入れない', cls='t tb teal')
    s.text(30, 312, '同じ注文番号なら、何度取り直しても見分けられる → A001・A002・A003 の3件で終わる', cls='t')
    return s


def summary():
    """Day9 のまとめ図"""
    s = Svg(720, 400, 'Day9 のまとめ',
            '4つのまとめ。1：グラフの探索。幅優先探索はキューで近い順に調べ、移動の回数が一番少ない道順が分かる。深さ優先探索は再帰かスタックで行けるところまで進む。どちらも O(V + E)。'
            '2：前提の順に並べる。残りの前提の数を数え、0 になったものから動かす。全部並ばなければ循環している。'
            '3：落とし穴。印を付けないと終わらない。印は ID で覚える。時間や料金の最短は、幅優先探索では求められない。'
            '4：貪欲法と動的計画法。貪欲法は今一番よいものを選ぶ。速いが、正しいとはかぎらない。動的計画法は小さい問題の答えを表に覚えて使う。')
    cards = [
        (20, 20, 'purple', False, '① グラフの探索  O(V + E)',
         [('幅優先（キュー）', '近い順・最少の回数'), ('深さ優先（再帰）', '行けるところまで'), ('つながり', 'Map<駅, List<駅>>')], 'V は頂点の数、E は辺の数'),
        (370, 20, 'teal', False, '② 前提の順に並べる',
         [('数えるもの', '残りの前提の数'), ('動かせるもの', '0 になったもの'), ('全部並ばない', '循環している')], 'バッチの実行順など'),
        (20, 210, 'coral', True, '③ 落とし穴',
         [('印を付けない', '終わらない'), ('エンティティで覚える', '見分けられない'), ('時間・料金の最短', '幅優先では不可')],
         '印は、キューに入れるときに ID で'),
        (370, 210, 'purple', False, '④ 貪欲法と動的計画法',
         [('貪欲法', '今一番よいものを選ぶ'), ('動的計画法', '小さい答えを表に覚える'), ('迷ったら', '全部試して比べる')], '貪欲法は速いが、正しいとはかぎらない'),
    ]
    for x, y, ramp, dashed, title, rows, foot in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 26, title, cls=f't tb {ramp}')
        for i, (a, b) in enumerate(rows):
            yy = y + 60 + i * 28
            s.text(x + 24, yy, a, cls=f't {ramp}')
            s.text(x + 312, yy, b, cls=f't tb {ramp}', anchor='end')
        s.text(x + 24, y + 148, ('→ ' if ramp == 'coral' else '') + foot, cls=f't tb {ramp}' if ramp == 'coral' else f'ts {ramp}')
    return s


FIGURES = {
    'graph-map': graph_map,
    'bfs': bfs,
    'dfs': dfs,
    'job-order': job_order,
    'greedy': greedy,
    'dp': dp,
    'visited-entity': visited_entity,
    'summary': summary,
}
