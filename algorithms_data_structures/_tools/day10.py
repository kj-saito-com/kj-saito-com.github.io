"""Day10（総合演習：遅い業務コードを計測して直す）の図を作る。出力先: assets/figures/day10/"""
from svgkit import Svg


def cycle():
    """直す手順"""
    s = Svg(720, 250, '遅い処理を直す手順',
            '測る、一番遅いところを選ぶ、コードを読んで計算量を見積もる、1か所だけ直す、結果が同じか確かめる、の順に進み、また測るに戻る。目標の時間に収まったら終わる。')
    s.text(30, 24, '1周で直すのは、1か所だけ', cls='t tb')
    steps = [('① 測る', '部分ごとの時間'), ('② 選ぶ', '一番遅いところ'), ('③ 読む', '計算量を見積もる'),
             ('④ 直す', '1か所だけ'), ('⑤ 確かめる', '結果が同じか')]
    for i, (a, b) in enumerate(steps):
        x = 16 + i * 141
        s.box(x, 50, 122, 62, a, cls='amber' if i == 0 else 'teal', sub=b, sw=2.2 if i == 0 else 1.2)
        if i < 4:
            s.line(x + 124, 81, x + 139, 81, arrow=True)
    s.path('M641,114 L641,156 L77,156 L77,118', arrow=True)
    s.text(359, 178, 'もう一度測る（一番遅いところは、直すたびに変わる）', cls='t', anchor='middle')
    s.text(30, 222, '目標の時間に収まったら、そこで終わる', cls='t tb teal')
    return s


def time_share():
    """どこを直すと、全体がどれだけ速くなるか"""
    s = Svg(720, 290, 'どこを直すと、全体がどれだけ速くなるか',
            '直す前は、読み込み3秒、突き合わせ80秒、並べ替え5秒、書き出し12秒で、合わせて100秒。並べ替えを5秒から1秒にしても、全体は96秒。突き合わせを80秒から1秒にすると、全体は21秒になる。')
    rows = [('直す前', [3, 80, 5, 12], '100秒'),
            ('並べ替えを 5秒 → 1秒', [3, 80, 1, 12], '96秒'),
            ('突き合わせを 80秒 → 1秒', [3, 1, 5, 12], '21秒')]
    names = ['読み込み', '突き合わせ', '並べ替え', '書き出し']
    cls = ['gray', 'coral', 'purple', 'teal']
    for i, (n, c) in enumerate(zip(names, cls)):
        s.rect(30 + i * 130, 16, 18, 18, cls=c, rx=3, dashed=c == 'coral')
        s.text(54 + i * 130, 25, n, cls='t')
    for r, (label, vals, total) in enumerate(rows):
        y = 64 + r * 76
        s.text(30, y, label, cls='t tb')
        x = 30
        for v, c in zip(vals, cls):
            s.rect(x, y + 16, v * 5.8, 32, cls=c, rx=2, dashed=c == 'coral' and v > 10)
            x += v * 5.8
        s.text(x + 12, y + 32, total, cls='t tb teal' if r == 2 else 't tb')
    return s


def n_plus_one():
    """N+1 と、まとめて取り出す形"""
    s = Svg(720, 330, 'N+1 問題と、まとめて取り出す形',
            '上：注文の一覧を1回で取り出したあと、注文1件ごとに明細の SQL を送る。注文が1,000件なら、1 + 1,000 = 1,001回。'
            '下：注文の一覧を1回で取り出し、注文番号をまとめて渡して、明細を1回で取り出す。合わせて2回。')

    def lane(y, calls):
        s.text(30, y, 'アプリ', cls='t')
        s.text(30, y + 70, 'DB', cls='t')
        s.line(90, y, 560, y, cls='axis')
        s.line(90, y + 70, 560, y + 70, cls='axis')
        for x, c in calls:
            s.line(x, y + 2, x + 10, y + 66, cls=f'ln ln-{c}', arrow=True)
            s.line(x + 16, y + 68, x + 26, y + 4, cls=f'ln ln-{c}', arrow=True)

    s.text(30, 26, '注文1件ごとに、明細の SQL を送る（N+1）', cls='t tb coral')
    lane(58, [(100, 'teal')] + [(150 + i * 42, 'coral') for i in range(9)])
    s.text(575, 80, '1 + 1,000', cls='t')
    s.text(575, 106, '= 1,001回', cls='t tb coral')
    s.text(30, 168, '明細を、まとめて取り出す', cls='t tb teal')
    lane(200, [(100, 'teal'), (150, 'teal')])
    s.text(206, 235, '注文の一覧で1回、明細で1回', cls='t')
    s.text(575, 235, '2回', cls='t tb teal')
    s.text(30, 308, '下向きの矢印が SQL、上向きが結果。1往復ごとに、待ち時間がかかる', cls='t')
    return s


def first_last():
    """同じコードが2件あるとき、ループと Map で選ぶものが違う"""
    s = Svg(720, 250, '同じ商品コードが2件あると、選ばれるものが変わる',
            '商品のリストに、P-01 の100円、P-02 の300円、P-01 の120円がある。前から探して見つかったら止めるループでは、最初の100円が選ばれる。'
            'put で Map に入れると、あとの120円で上書きされ、120円が選ばれる。putIfAbsent で入れると、最初の100円が選ばれる。')
    s.text(30, 26, '商品のリスト（P-01 が2件ある）', cls='t tb')
    s.rect(30, 44, 480, 54, cls='purple', rx=8)
    for i, t in enumerate(['P-01  100円', 'P-02  300円', 'P-01  120円']):
        s.box(40 + i * 156, 52, 148, 38, t, cls='teal' if i != 2 else 'coral', dashed=i == 2)
    rows = [('前から探し、見つかったら止める', 'P-01 は 100円（最初の1件）', 'teal'),
            ('put で Map に入れて引く', 'P-01 は 120円（あとの1件で上書き）', 'coral'),
            ('putIfAbsent で Map に入れて引く', 'P-01 は 100円（最初の1件）', 'teal')]
    for i, (a, b, c) in enumerate(rows):
        y = 134 + i * 40
        s.text(30, y, a, cls='t')
        s.line(310, y, 350, y, cls=f'ln ln-{c}', arrow=True)
        s.text(364, y, b, cls=f't tb {c}')
    return s


def cached_entity():
    """使い回したエンティティを書き換えると、次の結果が変わる"""
    s = Svg(720, 300, '使い回した注文を書き換えると、次に使うときの金額が変わる',
            '上：毎回取り直すと、A001 はいつも3000円から始まり、500円を足して3500円になる。下：Map に入れて使い回すと、同じインスタンスに500円を足し続けるので、3500円、4000円、4500円になる。')
    s.line(30, 132, 690, 132, cls='grid')
    for top, title, step, ramp in ((26, '毎回、データベースから取り直す', 0, 'teal'), (160, 'Map に入れて使い回す', 500, 'coral')):
        s.text(30, top, title, cls=f't tb {ramp}')
        for i in range(3):
            x = 30 + i * 226
            bad = step > 0 and i > 0
            c = 'coral' if bad else 'teal'
            s.text(x, top + 26, f'A001 の {i + 1}回目', cls='ts')
            s.box(x, top + 40, 80, 40, str(3000 + i * step), cls=c, mono=True, dashed=bad)
            s.line(x + 83, top + 60, x + 115, top + 60, arrow=True)
            s.box(x + 119, top + 40, 80, 40, str(3500 + i * step), cls=c, mono=True, dashed=bad)
    s.text(30, 274, '前の回に書き換えた金額から始まるので、500円が積み重なる', cls='t coral')
    return s


def summary():
    """Day10 のまとめ図"""
    s = Svg(720, 400, 'Day10 のまとめ',
            '4つのまとめ。1：手順。測って一番遅いところを選び、1回に1か所だけ直し、結果が同じか確かめる。目標の時間に収まったら終わる。'
            '2：原因と直し方。探すループは HashMap か HashSet、remove(0) は ArrayDeque、毎回の sort は1回だけの sort、文字列の += は StringBuilder。'
            '3：データベース。1件ごとの SQL は IN か JOIN でまとめる。1回の SQL が遅いなら EXPLAIN を見る。列を計算した条件は、列をそのまま残す形に直す。'
            '4：落とし穴。HashMap に替えると並び順が変わる。put に替えると、重なったときに最後が残る。使い回したエンティティは、書き換えが残る。直す前と結果を比べる。')
    cards = [
        (20, 20, 'teal', False, '① 手順',
         [('測る・選ぶ', '一番遅いところから'), ('直す', '1回に1か所'), ('確かめる', '結果が同じか')], '目標の時間に収まったら終わる'),
        (370, 20, 'purple', False, '② 原因と直し方',
         [('探すループ', 'HashMap・HashSet'), ('remove(0)', 'ArrayDeque'), ('毎回の sort', '1回だけ sort')], '文字列の += は StringBuilder'),
        (20, 210, 'purple', False, '③ データベース',
         [('1件ごとの SQL', 'IN・JOIN でまとめる'), ('1回の SQL が遅い', 'EXPLAIN を見る'), ('列を計算した条件', '列をそのまま残す')], '回数と、1回の時間を分けて見る'),
        (370, 210, 'coral', True, '④ 落とし穴',
         [('HashMap に替えた', '並び順が変わる'), ('put に替えた', '重なると最後が残る'), ('使い回した', '書き換えが残る')], '直す前と、結果を比べる'),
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
    'cycle': cycle,
    'time-share': time_share,
    'n-plus-one': n_plus_one,
    'first-last': first_last,
    'cached-entity': cached_entity,
    'summary': summary,
}
