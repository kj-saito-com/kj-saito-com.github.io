"""トップページの図を作る。出力先: assets/figures/overview/"""
from svgkit import Svg

HALVES = [
    # (前半・後半, 問い, [(Day, 短い名前, 重点か)])
    ('前半', 'どの実体を指し、変更がどこまで見えるか',
     [(1, '参照', True), (2, '同一性', False), (3, '可変と不変', False), (4, '複製', True)]),
    ('後半', '誰が作り、誰と共有し、いつまで保持するか',
     [(5, '生成', False), (6, '共有', True), (7, '寿命', False), (8, '回収とあふれ', True)]),
]


def roadmap():
    """8日間を、前半・後半の2つの問いに分けて示す"""
    s = Svg(720, 330, '8日間の全体図と重点 Day',
            '前半（Day1〜4）の問いは「どの実体を指し、変更がどこまで見えるか」。Day1 参照、Day2 同一性、Day3 可変と不変、Day4 複製。'
            '後半（Day5〜8）の問いは「誰が作り、誰と共有し、いつまで保持するか」。Day5 生成、Day6 共有、Day7 寿命、Day8 回収とあふれ。'
            '重点Day（★）はDay1・4・6・8。それ以外は通常Day。')
    bw, bh, gap, x0 = 156, 58, 14, 27
    for r, (half, question, days) in enumerate(HALVES):
        y = 24 + r * 134
        s.rich(x0, y, [(half, 'tb'), (f'　{question}', '')])
        for i, (day, name, core) in enumerate(days):
            x = x0 + i * (bw + gap)
            if core:
                s.box(x, y + 24, bw, bh, f'★ Day {day}', cls='teal', sub=name, sw=2)
            else:
                s.box(x, y + 24, bw, bh, f'Day {day}', cls='gray', sub=name, bold=False)
    ly = 296
    s.rect(x0, ly - 9, 18, 18, cls='teal', rx=4, sw=2)
    s.text(x0 + 26, ly, '重点 Day：★の節と演習は短縮時もやる', cls='ts')
    s.rect(370, ly - 9, 18, 18, cls='gray', rx=4)
    s.text(396, ly, '通常 Day：短縮時は要点と★の節だけ読む', cls='ts')
    return s


def legend():
    """参照の図の読み方"""
    s = Svg(720, 190, '参照の図の読み方',
            '紫の箱は変数と入れ物（List など）、緑の箱は実体（注文などのオブジェクト）、矢印は参照。'
            '変数 order の箱の中の点から、注文 A001 の実体へ矢印が伸びている。'
            'int の変数 amount の箱には、矢印ではなく 3000 という値がそのまま入っている。')
    s.text(60, 40, 'order', cls='t mono')
    s.rect(126, 18, 64, 44, cls='purple')
    s.raw('<circle class="fill-purple" cx="158" cy="40" r="5"/>')
    s.line(158, 40, 314, 40, cls='ln ln-purple', arrow=True, sw=1.8)
    s.box(320, 14, 150, 52, '注文 A001', cls='teal', sub='3,000円')
    s.text(126, 84, '変数・入れ物', cls='ts')
    s.text(236, 22, '参照', cls='ts', anchor='middle')
    s.text(320, 84, '実体（オブジェクト）', cls='ts')
    s.text(60, 140, 'amount', cls='t mono')
    s.box(126, 118, 64, 44, '3000', cls='gray', mono=True)
    s.text(212, 140, 'int などは、値がそのまま入る（矢印はない）', cls='ts')
    return s


FIGURES = {'roadmap': roadmap, 'legend': legend}
