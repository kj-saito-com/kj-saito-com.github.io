"""Day7（寿命）の図を作る。出力先: assets/figures/day7/"""
from svgkit import Svg


def _slot(s, x, y, cls='purple', w=56):
    """矢印の出る欄を描く。中央の位置を返す"""
    s.rect(x, y, w, 30, cls=cls, rx=4)
    s.raw(f'<circle class="fill-{cls}" cx="{x + w / 2:g}" cy="{y + 15:g}" r="4"/>')
    return x + w / 2, y + 15


def _arrow(s, a, b, cls='purple', dashed=False):
    s.line(*a, *b, cls=f'ln ln-{cls}', arrow=True, dashed=dashed, sw=1.8)


def _variable(s, y, name, kind, null=False):
    """左端の変数。矢印の出る位置を返す"""
    s.text(20, y + 10, name, cls='t tb mono')
    s.text(20, y + 30, kind, cls='ts')
    if null:
        s.box(126, y + 5, 56, 30, 'null', cls='gray', mono=True, bold=False, rx=4)
        return None
    return _slot(s, 126, y + 5)


def _cache(s, y, label='A001'):
    """OrderCache と、その中の Map。欄の位置を返す（label がなければ空）"""
    s.rect(230, y, 150, 84, cls='teal', rx=8)
    s.text(242, y + 18, 'OrderCache', cls='t tb teal')
    s.rect(242, y + 34, 126, 40, cls='purple', rx=4)
    if not label:
        s.text(305, y + 54, '空', cls='t purple', anchor='middle')
        return None
    s.text(252, y + 54, label, cls='t mono purple')
    s.raw(f'<circle class="fill-purple" cx="340" cy="{y + 54:g}" r="4"/>')
    return 340, y + 54


def shared():
    """画面とキャッシュが、同じ注文を指している"""
    s = Svg(720, 286, '画面とキャッシュが、同じ注文を指している',
            '変数 screen は編集画面を、static フィールド INSTANCE は OrderCache を指している。編集画面の order の欄と、OrderCache の Map の欄から出る矢印は、'
            'どちらも同じ1つの注文 A001 を指す。画面からノートの数量を 2 から 5 に変えると、キャッシュからたどっても 5 になっている。')
    a = _variable(s, 36, 'screen', 'ローカル変数')
    s.rect(230, 20, 150, 72, cls='teal', rx=8)
    s.text(242, 38, '編集画面', cls='t tb teal')
    s.text(242, 69, 'order', cls='t mono teal')
    b = _slot(s, 312, 54)
    c = _variable(s, 180, 'INSTANCE', 'static')
    d = _cache(s, 158)
    s.box(436, 100, 110, 54, '注文 A001', cls='teal')
    s.box(600, 68, 100, 50, 'ノート', cls='amber', sub='数量 2 → 5', sw=2)
    s.box(600, 136, 100, 50, 'ペン', cls='teal', sub='数量 1')
    _arrow(s, a, (224, 56))
    _arrow(s, b, (430, 114))
    _arrow(s, c, (224, 200))
    _arrow(s, d, (430, 142))
    _arrow(s, (546, 120), (594, 95))
    _arrow(s, (546, 134), (594, 159))
    s.text(20, 268, 'キャッシュに入れたのは、注文の複製ではなく、同じ注文を指す矢印', cls='ts amber')
    return s


def reachable():
    """画面を閉じたあと。GC ルートから、キャッシュを経由して注文までたどれる"""
    s = Svg(720, 300, 'GC ルートから、キャッシュを経由して、注文までたどれる',
            '画面を閉じたあとの図。変数 screen は null になり、編集画面を指す矢印はなくなった。編集画面は、どこからもたどれないので、回収の対象になる。'
            '一方、GC ルートの1つである static フィールド INSTANCE から、OrderCache、その中の Map、注文 A001、明細の順に、矢印をたどれる。たどれる間、注文と明細は回収されない。')
    s.text(20, 18, 'GC ルート', cls='t tb')
    c = _variable(s, 60, 'INSTANCE', 'static')
    d = _cache(s, 38)
    s.box(436, 65, 110, 54, '注文 A001', cls='amber', sw=2)
    s.box(600, 34, 100, 50, 'ノート', cls='teal', sub='数量 5')
    s.box(600, 102, 100, 50, 'ペン', cls='teal', sub='数量 1')
    _arrow(s, c, (224, 80))
    _arrow(s, d, (430, 92))
    _arrow(s, (546, 86), (594, 61))
    _arrow(s, (546, 98), (594, 127))
    s.text(470, 170, 'たどれるので、回収されない', cls='ts amber')
    _variable(s, 206, 'screen', 'ローカル変数', null=True)
    s.box(230, 198, 150, 54, '編集画面', cls='gray', dashed=True)
    s.line(365, 198, 440, 125, cls='ln', arrow=True, dashed=True, sw=1.6)
    s.text(396, 226, 'GC ルートからたどれないので、回収の対象になる', cls='ts')
    s.text(20, 282, '画面から出ている矢印は、数えない。画面まで、たどり着けないから', cls='ts')
    return s


def snapshot():
    """写しを取っておき、閉じたら取り除く"""
    s = Svg(720, 444, '写しを取っておき、閉じたら取り除く',
            '2つの場面。編集中：変数 screen から編集画面、注文 A001 へとたどれる。キャッシュは、注文ではなく、開いたときの内容の写しを指している。'
            '写しのノートの数量は 2 のままで、注文のノートの数量だけが 5 になる。'
            '閉じたあと：変数 screen は null で、キャッシュの Map も空になった。編集画面・注文 A001・写しのどれにも、GC ルートからたどる矢印がないので、回収の対象になる。')
    s.text(20, 18, '編集中', cls='t tb')
    a = _variable(s, 44, 'screen', 'ローカル変数')
    s.box(230, 36, 150, 54, '編集画面', cls='teal')
    s.box(470, 36, 230, 54, '注文 A001', cls='teal', sub='ノート×5, ペン×1')
    c = _variable(s, 138, 'INSTANCE', 'static')
    d = _cache(s, 116)
    s.box(470, 143, 230, 54, '写し A001', cls='amber', sub='ノート×2, ペン×1（不変）', sw=2)
    _arrow(s, a, (224, 64))
    _arrow(s, (380, 64), (464, 64))
    _arrow(s, c, (224, 158))
    _arrow(s, d, (464, 170))
    s.line(20, 222, 700, 222, cls='grid', sw=1)
    s.text(20, 244, '閉じたあと', cls='t tb')
    _variable(s, 270, 'screen', 'ローカル変数', null=True)
    s.box(230, 262, 150, 54, '編集画面', cls='gray', dashed=True)
    s.box(470, 262, 230, 54, '注文 A001', cls='gray', dashed=True)
    s.line(380, 289, 464, 289, cls='ln', arrow=True, dashed=True, sw=1.6)
    c = _variable(s, 356, 'INSTANCE', 'static')
    _cache(s, 334, None)
    _arrow(s, c, (224, 376))
    s.box(470, 349, 230, 54, '写し A001', cls='gray', dashed=True)
    s.text(20, 434, '点線の3つは、GC ルートからたどれないので、回収の対象になる', cls='ts')
    return s


def lifetime():
    """持つ場所と、そこから指し続ける長さ"""
    s = Svg(720, 268, '持つ場所で、どれだけ長く指し続けるかが決まる',
            '左から右へ時間が進む。アプリの起動から終了まで続くのは、static フィールドとシングルトンのフィールド。'
            '画面のフィールドは、画面を使っている間だけ。ローカル変数は、メソッドが動いている間だけで、呼ぶたびに短い区間ができる。')
    s.text(190, 18, 'アプリの起動', cls='ts')
    s.text(700, 18, 'アプリの終了', cls='ts', anchor='end')
    s.line(190, 36, 696, 36, arrow=True)
    rows = [('static フィールド', 'シングルトンのフィールド', [(190, 510)], 'amber', 'アプリが動いている間'),
            ('画面のフィールド', '画面は、開くたびに作る', [(230, 170), (470, 150)], 'teal', '画面を使っている間'),
            ('ローカル変数・引数', '', [(240, 30), (290, 50), (360, 24), (484, 36), (540, 60)], 'gray', '')]
    for i, (a, b, bars, cls, label) in enumerate(rows):
        y = 56 + i * 62
        if b:
            s.text(20, y + 12, a, cls='t tb')
            s.text(20, y + 32, b, cls='ts')
        else:
            s.text(20, y + 21, a, cls='t tb')
        for x, w in bars:
            s.rect(x, y + 4, w, 34, cls=cls, rx=4)
            if label:
                s.text(x + w / 2, y + 21, label, cls=f't {cls}', anchor='middle')
    s.text(20, 250, '長く生きるものが指し続けると、短いはずの注文も、同じだけ長く残る', cls='ts amber')
    return s


def summary():
    """Day7 のまとめ図"""
    s = Svg(720, 400, 'Day7 のまとめ',
            '4つのまとめ。1：変数と実体は別。変数がなくなっても、別のところから指されていれば、実体は残る。'
            '2：GC ルートからたどる。実行中のメソッドのローカル変数や、static フィールドから矢印をたどり、届くものは回収されない。'
            '3：寿命の長いものに注意する。static やシングルトンが指したものは、外すまで残る。'
            '4：取っておくときに決めること。何を（必要な内容の写し）、いつまで（取り除くとき）。')
    cards = [
        (20, 20, 'gray', '① 変数と実体は別',
         ['変数がなくなっても、', '別のところから指されていれば、', '実体は残る']),
        (370, 20, 'teal', '② GC ルートからたどる',
         ['ローカル変数や static から始める', '届くものは、回収されない', '届かないものは、回収の対象']),
        (20, 210, 'coral', '③ 寿命の長いものに注意',
         ['static・シングルトンが指すと、', '外すまで残る', '画面を閉じただけでは消えない']),
        (370, 210, 'purple', '④ 取っておくときに決める',
         ['何を：必要な内容の、不変の写し', 'いつまで：取り除くとき', '入れる処理と、対で書く']),
    ]
    for x, y, ramp, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, sw=1.5, dashed=ramp == 'coral')
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'shared': shared,
    'lifetime': lifetime,
    'reachable': reachable,
    'snapshot': snapshot,
    'summary': summary,
}
