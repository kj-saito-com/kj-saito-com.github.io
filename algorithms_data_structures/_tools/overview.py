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
    s.text(46, ly, '重点 Day：短縮して実施するときも必ずやる', cls='ts')
    s.rect(370, ly - 9, 18, 18, cls='gray', rx=4)
    s.text(396, ly, '通常 Day：短縮時は要点と★の節だけ読む', cls='ts')
    return s


FIGURES = {'roadmap': roadmap}
