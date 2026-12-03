"""Day6（共有）の図を作る。出力先: assets/figures/day6/"""
from svgkit import Svg


def _slot(s, x, y):
    """矢印の出る欄を描く。中央の位置を返す"""
    s.rect(x, y, 56, 30, cls='purple', rx=4)
    s.raw(f'<circle class="fill-purple" cx="{x + 28:g}" cy="{y + 15:g}" r="4"/>')
    return x + 28, y + 15


def _tasks(s, ids):
    """2つの ReportTask を描く。それぞれの writer の欄の位置を返す"""
    out = []
    for name, y, number in (('東京店', 20, ids[0]), ('大阪店', 206, ids[1])):
        h = 124 if number else 88
        s.rect(20, y, 190, h, cls='teal', rx=8)
        s.text(34, y + 20, f'{name}の ReportTask', cls='t tb teal')
        s.text(34, y + 57, 'writer', cls='t mono teal')
        out.append(_slot(s, 138, y + 42))
        if number:
            s.text(34, y + 98, 'documentId', cls='t mono teal')
            s.box(138, y + 83, 56, 30, number, cls='gray', mono=True, rx=4)
    return out


def _store(s, rows):
    """文書サービス（DocumentStore）と、2つの文書を描く"""
    s.rect(516, 60, 190, 224, cls='teal', rx=8)
    s.text(530, 82, 'DocumentStore', cls='t tb teal')
    s.text(611, 46, '1つだけ', cls='ts', anchor='middle')
    for i, (title, sub, cls) in enumerate(rows):
        s.box(530, 104 + i * 86, 162, 72, title, cls=cls, sub=sub, sw=2 if cls == 'amber' else 1.2)


def shared():
    """1つの DocumentWriter が、あとから作った文書の番号だけを覚えている"""
    s = Svg(720, 372, '1つの DocumentWriter を、2つの ReportTask で使っている',
            '東京店の ReportTask と大阪店の ReportTask は、別々の実体。しかし、writer の欄から出る矢印は、どちらも同じ1つの DocumentWriter を指す。'
            'static フィールドの AppParts.WRITER も、同じ DocumentWriter を指す。'
            'DocumentWriter の documentId の欄は1つしかない。はじめは 1 だったが、大阪店の文書を作ったときに、2 で上書きされた。'
            'DocumentWriter は、1つの DocumentStore を指している。DocumentStore の1番の文書は題名だけで、2番の文書に、東京店と大阪店の売上が両方入っている。')
    a, b = _tasks(s, (None, None))
    s.rect(270, 112, 190, 128, cls='teal', rx=8)
    s.text(284, 133, 'DocumentWriter', cls='t tb teal')
    s.text(412, 94, '1つだけ', cls='ts', anchor='middle')
    s.text(365, 18, 'AppParts.WRITER', cls='t mono', anchor='middle')
    s.line(*_slot(s, 337, 32), 365, 106, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(284, 172, 'documentId', cls='t mono teal')
    s.box(388, 157, 56, 30, '2', cls='amber', mono=True, rx=4, sw=2)
    s.text(284, 212, 'store', cls='t mono teal')
    c = _slot(s, 388, 197)
    s.line(*a, 264, 140, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*b, 264, 216, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*c, 510, 212, cls='ln ln-purple', arrow=True, sw=1.8)
    _store(s, (('1番の文書', '東京店の題名だけ', 'teal'), ('2番の文書', '両方の店の売上', 'amber')))
    s.text(284, 262, 'はじめは 1', cls='ts amber')
    s.text(284, 284, '→ 大阪店が 2 で上書き', cls='ts amber')
    s.text(20, 350, 'documentId の欄は1つだけ。どちらの ReportTask が書き足しても、2番の文書に入る', cls='ts amber')
    return s


def passed():
    """文書の番号は ReportTask が持ち、書き足すときに引数で渡す"""
    s = Svg(720, 372, '文書の番号は ReportTask が持ち、書き足すときに引数で渡す',
            '東京店の ReportTask と大阪店の ReportTask は、どちらも、AppParts.WRITER と同じ1つの DocumentWriter を指す。DocumentWriter には、番号を入れる欄がない。'
            '番号は、それぞれの ReportTask の documentId の欄にあり、東京店は 1、大阪店は 2。書き足すたびに、自分の番号を引数で渡す。'
            'DocumentStore の1番の文書には東京店の売上、2番の文書には大阪店の売上が入っている。')
    a, b = _tasks(s, ('1', '2'))
    s.rect(270, 112, 190, 128, cls='teal', rx=8)
    s.text(284, 133, 'DocumentWriter', cls='t tb teal')
    s.text(412, 94, '1つだけ', cls='ts', anchor='middle')
    s.text(365, 18, 'AppParts.WRITER', cls='t mono', anchor='middle')
    s.line(*_slot(s, 337, 32), 365, 106, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(284, 172, '番号の欄はない', cls='t teal')
    s.text(284, 212, 'store', cls='t mono teal')
    c = _slot(s, 388, 197)
    s.line(*a, 264, 140, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*b, 264, 216, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*c, 510, 212, cls='ln ln-purple', arrow=True, sw=1.8)
    _store(s, (('1番の文書', '東京店の売上', 'teal'), ('2番の文書', '大阪店の売上', 'teal')))
    s.text(240, 290, '東京店は append(1, …)', cls='ts')
    s.text(240, 310, '大阪店は append(2, …) と呼ぶ', cls='ts')
    s.text(20, 350, 'DocumentWriter は1つのまま。番号は、レポートごとに別々に持っている', cls='ts amber')
    return s


def lost():
    """count++ の途中に、ほかの処理が入る"""
    s = Svg(720, 330, 'count++ の途中に、ほかの処理が入る',
            '時間の順に4つのことが起きる。count は、はじめ 10。1：佐藤さんの処理が 10 を読む。2：鈴木さんの処理も 10 を読む。'
            '3：佐藤さんの処理が、1を足した 11 を書く。4：鈴木さんの処理も、1を足した 11 を書く。2人分を数えたのに、count は 12 ではなく 11 になる。')
    for x, t in ((175, '佐藤さんの処理'), (385, 'count（1つ）'), (595, '鈴木さんの処理')):
        s.text(x, 22, t, cls='t tb', anchor='middle')
    s.line(34, 48, 34, 272, arrow=True)
    s.text(20, 22, '時間', cls='ts')
    rows = [('left', '10 を読む', '10'), ('right', '10 を読む', '10'),
            ('left', '1を足して 11 を書く', '11'), ('right', '1を足して 11 を書く', '11')]
    for i, (side, label, value) in enumerate(rows):
        y = 46 + i * 58
        last = i == 3
        s.box(350, y, 70, 42, value, cls='amber' if last else 'gray', mono=True, sw=2 if last else 1.2)
        x = 80 if side == 'left' else 500
        s.box(x, y, 190, 42, label, cls='teal', bold=False)
        read = i < 2
        near, far = (270, 344) if side == 'left' else (500, 426)
        if read:   # 読む：count から処理へ
            s.line(350 if side == 'left' else 420, y + 21, near + (6 if side == 'left' else -6), y + 21, arrow=True)
        else:      # 書く：処理から count へ
            s.line(near, y + 21, far, y + 21, arrow=True)
    s.text(20, 308, '2人分を数えたのに、12 ではなく 11 になる。佐藤さんの分が、上書きされて消えた', cls='ts amber')
    return s


def summary():
    """Day6 のまとめ図"""
    s = Svg(720, 400, 'Day6 のまとめ',
            '4つのまとめ。1：1回の呼び出しの間だけ使うもの。引数とローカル変数に置く。呼び出しごとに別々になる。'
            '2：1回の処理の間、呼び出しをまたいで使うもの。その処理のために作った実体に置き、みんなで使う部品には引数で渡す。'
            '3：みんなで使うもの。1つの実体のフィールドに置ける。変わらないものは、そのまま置く。変わるものは、同時に使える作りにする。'
            '4：ときどき起きる間違い。再現しなくても、フィールドを見て、人や処理で違うものがないかを確かめる。2つの処理を交互に進めるテストを書く。')
    cards = [
        (20, 20, 'gray', '① 1回の呼び出しの間だけ',
         ['引数と、ローカル変数に置く', '呼び出しごとに、別々になる', '例：計算中の合計']),
        (370, 20, 'teal', '② 1回の処理の間',
         ['その処理のための実体に置く', '1つの部品には、引数で渡す', '例：作った文書の番号']),
        (20, 210, 'purple', '③ みんなで使う',
         ['1つの実体のフィールドに置ける', '変わるなら、同時に使える作りに', '例：作ったレポートの数']),
        (370, 210, 'amber', '④ ときどき起きる間違い',
         ['再現しなくても、フィールドを見る', '人や処理で違うものはないか', '2つの処理を交互に進めて試す']),
    ]
    for x, y, ramp, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, sw=1.5)
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'shared': shared,
    'passed': passed,
    'lost': lost,
    'summary': summary,
}
