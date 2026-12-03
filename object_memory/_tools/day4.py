"""Day4（複製）の図を作る。出力先: assets/figures/day4/"""
from day1 import _var
from svgkit import Svg


def _order(s, y, name, date, n, label):
    """変数 → 注文 → リスト を横に並べて描く。n は欄の数。欄の中央の位置を返す"""
    ax, ay = _var(s, 90, y + 18, name)
    s.rect(200, y, 160, 76, cls='teal', rx=8)
    s.text(212, y + 18, f'A001　納品日 {date}', cls='ts teal')
    s.text(216, y + 52, '明細', cls='t teal')
    s.rect(280, y + 34, 64, 34, cls='purple', rx=4)
    s.raw(f'<circle class="fill-purple" cx="312" cy="{y + 51:g}" r="4"/>')
    s.line(ax, ay, 194, y + 38, cls='ln ln-purple', arrow=True, sw=1.8)
    w = n * 86 + 14
    s.rect(420, y, w, 76, cls='purple', rx=8)
    s.text(432, y + 16, label, cls='ts purple')
    s.line(312, y + 51, 414, y + 51, cls='ln ln-purple', arrow=True, sw=1.8)
    dots = []
    for k in range(n):
        bx = 430 + k * 86
        s.rect(bx, y + 32, 80, 34, cls='purple', rx=4)
        s.raw(f'<circle class="fill-purple" cx="{bx + 40:g}" cy="{y + 49:g}" r="4"/>')
        dots.append((bx + 40, y + 49))
    return dots


def _item(s, x, y, name, sub, cls='teal'):
    s.box(x, y, 100, 48, name, cls=cls, sub=sub, sw=2 if cls == 'amber' else 1.2)


def shallow():
    """リストだけ複製した下書き。明細は共有したまま"""
    s = Svg(720, 366, '注文とリストは別になったが、明細は共有したまま',
            '変数 original は元の注文を、変数 draft は複製した注文を指している。2つの注文は別の実体で、明細のリストも別になっている。'
            'しかし、リストの欄から出る矢印は、どちらも同じノートとペンの明細を指している。'
            '下書きから足した消しゴムは、下書きのリストだけにある。下書きからノートの数量を 5 に変えると、元の注文から見ても 5 になる。')
    d1 = _order(s, 14, 'original', '4/10', 2, '元のリスト')
    d2 = _order(s, 254, 'draft', '4/20', 3, '')
    _item(s, 382, 146, 'ノート', '数量 2 → 5', 'amber')
    _item(s, 494, 146, 'ペン', '数量 1・包装')
    _item(s, 606, 146, '消しゴム', '数量 1')
    s.line(*d1[0], 432, 140, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(*d1[1], 544, 140, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(*d2[0], 432, 200, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(*d2[1], 544, 200, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(*d2[2], 656, 200, cls='ln ln-purple', arrow=True, sw=1.4)
    s.text(432, 346, '下書きのリスト', cls='ts purple')
    s.text(20, 160, 'ノートとペンは、1つずつしかない。', cls='ts amber')
    s.text(20, 180, '下書きから変えると、元の注文から見ても変わる', cls='ts amber')
    return s


def deep():
    """明細まで複製した下書き"""
    s = Svg(720, 420, '明細まで複製すると、別々に変えられる',
            '元の注文と下書きは、注文・リスト・明細がすべて別の実体になっている。'
            '元のリストは元のノートとペンを、下書きのリストは複製したノートとペンと、足した消しゴムを指している。'
            '下書きのノートの数量を 5 に変えても、元のノートは 2 のまま。')
    d1 = _order(s, 14, 'original', '4/10', 2, '元のリスト')
    _item(s, 382, 130, 'ノート', '数量 2')
    _item(s, 494, 130, 'ペン', '数量 1・包装')
    s.line(*d1[0], 432, 124, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(*d1[1], 544, 124, cls='ln ln-purple', arrow=True, sw=1.4)
    s.text(20, 154, '元の注文の明細は、変わらない', cls='ts')
    s.line(20, 202, 700, 202, cls='grid', sw=1)
    d2 = _order(s, 222, 'draft', '4/20', 3, '下書きのリスト')
    _item(s, 382, 340, 'ノート', '数量 2 → 5', 'amber')
    _item(s, 494, 340, 'ペン', '数量 1・包装')
    _item(s, 606, 340, '消しゴム', '数量 1')
    s.line(*d2[0], 432, 334, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(*d2[1], 544, 334, cls='ln ln-purple', arrow=True, sw=1.4)
    s.line(*d2[2], 656, 334, cls='ln ln-purple', arrow=True, sw=1.4)
    s.text(20, 354, '明細も、新しく作った別の実体。', cls='ts amber')
    s.text(20, 374, '変わるのは、下書きの明細だけ', cls='ts amber')
    return s


def how_deep():
    """どこまで複製するか。可変なら複製、不変なら共有"""
    s = Svg(720, 330, 'どこまで複製するか：可変なら複製し、不変なら共有する',
            '注文から順に中をたどり、可変か不変かで決める。注文は可変なので複製する。注文番号（String）と納品日（LocalDate）は不変なので共有してよい。'
            '明細のリストは可変なので複製する。リストの中の明細は可変なので複製する。明細の商品名（String）は不変なので共有してよい。'
            '中身まで不変なら、そこで止めてよい。変更できないリストでも、要素が可変なら、要素まで見る。')
    s.box(20, 20, 200, 52, '注文', cls='amber', sub='可変：複製する', sw=2)
    s.box(270, 20, 200, 52, '注文番号（String）', cls='teal', sub='不変：共有してよい')
    s.box(270, 88, 200, 52, '納品日（LocalDate）', cls='teal', sub='不変：共有してよい')
    s.box(270, 156, 200, 52, '明細のリスト', cls='amber', sub='可変：複製する', sw=2)
    s.box(500, 156, 200, 52, '明細（OrderItem）', cls='amber', sub='可変：複製する', sw=2)
    s.box(500, 232, 200, 52, '商品名（String）', cls='teal', sub='不変：共有してよい')
    s.line(220, 46, 264, 46, arrow=True)
    s.path('M120 72 L120 114 L264 114', arrow=True)
    s.path('M120 114 L120 182 L264 182', arrow=True)
    s.line(470, 182, 494, 182, arrow=True)
    s.line(600, 208, 600, 226, arrow=True)
    s.text(20, 250, '外側から順に、中をたどっていく。', cls='ts')
    s.text(20, 270, '可変のものは複製し、さらに中を見る。', cls='ts')
    s.text(20, 290, '中身まで不変なら、そこで止めてよい。', cls='ts')
    s.text(20, 310, '変更できないリストでも、要素が可変なら、要素まで見る', cls='ts')
    return s


def summary():
    """Day4 のまとめ図"""
    s = Svg(720, 400, 'Day4 のまとめ',
            '4つのまとめ。1：矢印のコピー。draft = original。実体は増えない。'
            '2：シャローコピー。new ArrayList、stream().toList() など。入れ物だけ別になり、中の明細は共有したまま。'
            '3：ディープコピー。コピーコンストラクタで、変えられる中身も別の実体にする。'
            '4：どこまで複製するか。可変で、片方だけを変えたいものは複製する。中身まで不変なものは共有してよい。')
    cards = [
        (20, 20, 'gray', False, '① 矢印のコピー',
         ['draft = original', '実体は増えない', 'どちらから変えても、両方に見える']),
        (370, 20, 'coral', True, '② シャローコピー',
         ['new ArrayList<>(list)・toList()', '入れ物だけ、別になる', '中の明細は、共有したまま']),
        (20, 210, 'teal', False, '③ ディープコピー',
         ['コピーコンストラクタで作る', 'map(OrderItem::new)', '変えられる中身も、別の実体にする']),
        (370, 210, 'purple', False, '④ どこまで複製するか',
         ['可変で、片方だけ変えたい：複製', '中身まで不変：共有してよい', 'フィールドの写し忘れに注意']),
    ]
    for x, y, ramp, dashed, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'shallow': shallow,
    'deep': deep,
    'how-deep': how_deep,
    'summary': summary,
}
