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
            '1：届いた順に1列に並べると、何冊目かで取るのは速いが、ある本を探すには端から全部見る。'
            '2：あいうえお順に並べると、真ん中から半分ずつ絞って探せて速いが、本を足すときは後ろをずらして場所をあける。'
            '3：頭文字の行ごとに箱に分けると、その箱だけ見れば探せて速いが、全部を順番どおりに見るには並べ直しが要る。'
            '箱の中の順番はばらばら。')
    bw, gap, x0, tx = 34, 6, 30, 440
    rows = [
        ('届いた順に1列（配列・リスト）', list('さたあやかはなま'), None,
         ('速い：番号で取る（3冊目など）', '遅い：本を探す（全部見る）')),
        ('あいうえお順（並んだ配列・木）', list('あかさたなはまや'), None,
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


FIGURES = {'roadmap': roadmap, 'bookshelf': bookshelf}
