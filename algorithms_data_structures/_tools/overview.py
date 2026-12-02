"""トップページの図を作る。出力先: assets/figures/overview/"""
from svgkit import Svg

DAYS = [
    # (Phase の名前, [(Day, 短い名前, 重点か)])
    ('Phase 1  基礎', [(1, '計算量', True), (2, '配列とリスト', True), (3, 'スタック・キュー', False), (4, 'ハッシュ', True)]),
    ('Phase 2  探索と木', [(5, '再帰', False), (6, '探索', False), (7, 'ソート', False), (8, '木とB-tree', True)]),
    ('Phase 3  応用', [(9, 'グラフ', False), (10, '性能改善演習', True)]),
]


def roadmap():
    s = Svg(720, 330, '10日間の全体図と重点 Day',
            'Phase1 基礎はDay1〜4、Phase2 探索と木はDay5〜8、Phase3 応用はDay9〜10。'
            '重点Day（★）はDay1 計算量、Day2 配列とリスト、Day4 ハッシュ、Day8 木とB-tree、Day10 性能改善演習。'
            'それ以外は通常Day。')
    bw, bh, gap, x0 = 124, 58, 14, 160
    for r, (phase, days) in enumerate(DAYS):
        y = 24 + r * 84
        s.text(20, y + bh / 2, phase, cls='t tb')
        for i, (day, name, core) in enumerate(days):
            x = x0 + i * (bw + gap)
            if core:
                s.box(x, y, bw, bh, f'★ Day {day}', cls='teal', sub=name, sw=2)
            else:
                s.box(x, y, bw, bh, f'Day {day}', cls='gray', sub=name, bold=False)
    ly = 290
    s.rect(20, ly - 9, 18, 18, cls='teal', rx=4, sw=2)
    s.text(46, ly, '重点 Day：★の節と演習は短縮時もやる', cls='ts')
    s.rect(370, ly - 9, 18, 18, cls='gray', rx=4)
    s.text(396, ly, '通常 Day：短縮時は要点と★の節だけ読む', cls='ts')
    return s


def bookshelf():
    """同じ本でも、並べ方（データ構造）で速い操作と遅い操作が変わる"""
    s = Svg(720, 400, '同じ本でも、並べ方で速いことと遅いことが変わる',
            '同じ8冊の本を3通りに並べた図。'
            '1：届いた順の配列に並べると、何冊目かで取るのは速いが、ある本を探すには端から全部見る。'
            '2：あいうえお順の配列に並べると、真ん中から半分ずつ絞って探せて速いが、本を足すときは後ろをずらして場所をあける。'
            '3：頭文字の行ごとに箱に分けると、その箱だけ見れば探せて速いが、全部を順番どおりに見るには並べ直しが要る。'
            '箱の中の順番はばらばら。')
    bw, gap, x0, tx = 34, 6, 30, 440
    rows = [
        ('届いた順の配列', list('さたあやかはなま'), None,
         ('速い：番号で取る（3冊目など）', '遅い：本を探す（全部見る）')),
        ('あいうえお順の配列', list('あかさたなはまや'), None,
         ('速い：本を探す（半分ずつ絞る）', '遅い：本を足す（後ろをずらす）')),
        ('頭文字の行ごとの箱（ハッシュ）', None, [('あ・か行', 'かあ'), ('さ・た行', 'たさ'), ('な・は行', 'はな'), ('ま・や行', 'まや')],
         ('速い：本を探す（その箱だけ見る）', '遅い：順番どおりに見る（並べ直す）')),
    ]
    for r, (title, books, buckets, (good, bad)) in enumerate(rows):
        y = 20 + r * 120
        s.text(x0, y + 10, title, cls='t tb')
        top = y + 38
        if books:
            s.rect(x0 - 8, top - 8, len(books) * (bw + gap) - gap + 16, 56, cls='purple', rx=8)
            for i, b in enumerate(books):
                s.box(x0 + i * (bw + gap), top, bw, 40, b, cls='teal')
        else:
            top += 14
            bx = x0 - 8
            for label, bs in buckets:
                w = len(bs) * (bw + gap) - gap + 16
                s.rect(bx, top - 24, w, 72, cls='purple', rx=8)
                s.text(bx + w / 2, top - 12, label, cls='ts', anchor='middle')
                for i, b in enumerate(bs):
                    s.box(bx + 8 + i * (bw + gap), top + 2, bw, 38, b, cls='teal')
                bx += w + 10
            s.text(x0 - 8, top + 66, '箱の中の順番はばらばら（ハッシュは並び順を覚えていない）', cls='ts')
        s.text(tx, top + 7, good, cls='t teal')
        s.text(tx, top + 33, bad, cls='t coral')
    return s


def choose():
    """何をしたいかから、データ構造を選ぶ"""
    s = Svg(720, 490, '何をしたいかから、データ構造を選ぶ',
            '1：全部を順番に見る、i件目を読むなら List（ArrayList）。'
            '2：キーで探すなら Map。並び順が要らなければ HashMap、入れた順なら LinkedHashMap、キーの順なら TreeMap。'
            '3：あるかどうかだけ調べるなら Set（HashSet）。中身はエンティティより ID のことが多い。'
            '4：取り出す順番が決まっているなら、受け付けた順は ArrayDeque、優先度の順は PriorityQueue。')
    qx, qw, ax = 20, 270, 330
    rows = [
        (20, '全部を順番に見る・i件目を読む', None, [('List', 'ArrayList', '例：DB の検索結果を画面に一覧表示')]),
        (100, 'キー（ID など）で探す', None, [('HashMap', '並び順は要らない', '例：会員IDから会員を引く'),
                                         ('LinkedHashMap', '入れた順も要る', '例：ORDER BY の順のまま IDでも引く'),
                                         ('TreeMap', 'キーの順に並べたい', '例：日付順の集計、料金の区分表')]),
        (300, 'あるかどうかだけ調べる', None, [('HashSet', '中身は ID のことが多い', '例：重複チェック、処理済みID')]),
        (384, '取り出す順番が決まっている', None, [('ArrayDeque', '受け付けた順（キュー）', '例：メール送信の待ち行列'),
                                              ('PriorityQueue', '優先度の順', '例：期限の近い順に処理')]),
    ]
    for y, q, _, answers in rows:
        h = 56 if len(answers) == 1 else (len(answers) * 56 + (len(answers) - 1) * 8 if len(answers) > 1 else 56)
        if len(answers) == 2:
            h = 2 * 40 + 8
        s.box(qx, y, qw, 56 if len(answers) == 1 else h if len(answers) == 2 else 3 * 52 + 16, q, cls='gray')
        if len(answers) == 1:
            name, sub, ex = answers[0]
            s.rect(ax, y, 370, 56, cls='purple', rx=8)
            s.text(ax + 16, y + 20, name, cls='t tb purple mono')
            s.text(ax + 150, y + 20, sub, cls='ts purple')
            s.text(ax + 16, y + 42, ex, cls='ts')
            s.line(qx + qw + 4, y + 28, ax - 6, y + 28, cls='ln', arrow=True, sw=1.5)
        else:
            bh = 40 if len(answers) == 2 else 52
            for i, (name, sub, ex) in enumerate(answers):
                yy = y + i * (bh + 8)
                s.rect(ax, yy, 370, bh, cls='purple', rx=8)
                if bh == 52:
                    s.text(ax + 16, yy + 18, name, cls='t tb purple mono')
                    s.text(ax + 150, yy + 18, sub, cls='ts purple')
                    s.text(ax + 16, yy + 38, ex, cls='ts')
                else:
                    s.text(ax + 16, yy + 20, name, cls='t tb purple mono')
                    s.text(ax + 150, yy + 13, sub, cls='ts purple')
                    s.text(ax + 150, yy + 29, ex, cls='ts')
                qh = 56 if len(answers) == 1 else (2 * 40 + 8 if len(answers) == 2 else 3 * 52 + 16)
                s.path(f'M{qx + qw + 4} {y + qh / 2} L{qx + qw + 20} {y + qh / 2} L{qx + qw + 20} {yy + bh / 2} L{ax - 6} {yy + bh / 2}',
                       cls='ln', arrow=True, sw=1.5)
    return s


def shared_refs():
    """List と引く用の Map が、同じ注文を指している。足し引きは入れ物ごと"""
    s = Svg(720, 300, 'List と Map は、同じ注文を指す別々の入れ物',
            'List（表示用）には [0]〜[2] の3つの欄があり、それぞれ注文 A001・B002・C003 を矢印で指している。'
            'Map（引く用）には "A001" と "B002" の2つの欄があり、List と同じ注文 A001・B002 を指している。'
            '注文の実体は1つずつしかないので、注文の中身を書き換えると、どちらからたどっても変わっている。'
            'C003 はあとから List にだけ足したので、Map には C003 の欄がない。入れ物への足し引きは、その入れ物だけに効く。')
    # 左：List
    s.rect(20, 20, 180, 210, cls='purple', rx=10)
    s.text(110, 44, 'List（表示用）', cls='t tb purple', anchor='middle')
    for i in range(3):
        s.box(45, 64 + i * 52, 130, 38, f'[{i}]', cls='gray', mono=True, bold=False)
    # 右：Map
    s.rect(520, 20, 180, 210, cls='purple', rx=10)
    s.text(610, 44, 'Map（引く用）', cls='t tb purple', anchor='middle')
    for i, k in enumerate(['"A001"', '"B002"']):
        s.box(545, 64 + i * 52, 130, 38, k, cls='gray', mono=True, bold=False)
    s.box(545, 168, 130, 38, 'C003 の欄はない', cls='coral', dashed=True, bold=False)
    # 真ん中：注文の実体
    for i, (k, c) in enumerate([('A001', 'teal'), ('B002', 'teal'), ('C003', 'teal')]):
        s.box(285, 61 + i * 52, 150, 44, f'注文 {k}', cls=c)
    for i in range(3):
        y = 83 + i * 52
        s.line(175, y, 279, y, cls='ln', arrow=True)
    for i in range(2):
        y = 83 + i * 52
        s.line(545, y, 441, y, cls='ln', arrow=True)
    s.text(360, 256, '矢印＝参照。注文の実体は1つずつで、List と Map は矢印を持つ別々の入れ物', cls='ts', anchor='middle')
    s.text(360, 280, '中身の書き換えはどちらからも見える。list.add(C003) は List にだけ矢印を足す', cls='ts', anchor='middle')
    return s


FIGURES = {'roadmap': roadmap, 'bookshelf': bookshelf, 'choose': choose, 'shared-refs': shared_refs}
