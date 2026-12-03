"""Day6（共有）の図を作る。出力先: assets/figures/day6/"""
from svgkit import Svg


def _slot(s, x, y):
    """矢印の出る欄を描く。中央の位置を返す"""
    s.rect(x, y, 56, 30, cls='purple', rx=4)
    s.raw(f'<circle class="fill-purple" cx="{x + 28:g}" cy="{y + 15:g}" r="4"/>')
    return x + 28, y + 15


def _screens(s):
    """2つの画面と2人の会員を描く。それぞれの画面の、サービスの欄の位置を返す"""
    out = []
    for name, y, member_y, service_y, my, where in (
            ('佐藤', 20, 48, 86, 36, '東京'), ('鈴木', 210, 280, 242, 268, '大阪')):
        s.rect(20, y, 190, 112 if y == 20 else 116, cls='teal', rx=8)
        s.text(34, y + 16, f'{name}さんの画面', cls='t tb teal')
        s.text(34, member_y + 15, '会員', cls='t teal')
        s.text(34, service_y + 15, 'サービス', cls='t teal')
        mx, my2 = _slot(s, 136, member_y)
        out.append(_slot(s, 136, service_y))
        s.box(570, my, 130, 54, f'会員 {name}', cls='teal', sub=where)
        s.line(mx, my2, 564, my2, cls='ln ln-purple', arrow=True, sw=1.8)
    return out


def shared():
    """1つのサービスが、最後に受付を始めた会員を指している"""
    s = Svg(720, 366, '1つの OrderService を、2つの画面で使っている',
            '佐藤さんの画面と鈴木さんの画面は、別々の実体で、それぞれの会員を指している。しかし、サービスの欄から出る矢印は、どちらも同じ1つの OrderService を指す。'
            'OrderService の member の欄は1つしかない。はじめは佐藤さんを指していたが、鈴木さんの画面を開いたときに、鈴木さんへ付け替わった。')
    a, b = _screens(s)
    s.rect(300, 122, 190, 84, cls='teal', rx=8)
    s.text(314, 140, 'OrderService（1つ）', cls='t tb teal')
    s.text(314, 178, 'member', cls='t mono teal')
    s.rect(416, 163, 56, 30, cls='amber', rx=4, sw=2)
    s.raw('<circle class="fill-amber" cx="444" cy="178" r="4"/>')
    s.line(*a, 294, 146, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*b, 294, 188, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(444, 178, 584, 96, cls='ln ln-coral', arrow=True, dashed=True, sw=1.6)
    s.line(444, 178, 584, 262, cls='ln ln-amber', arrow=True, sw=2)
    s.text(560, 136, 'はじめに指していた', cls='ts coral')
    s.text(560, 214, 'いま指している', cls='ts amber')
    s.text(20, 350, 'member の欄は1つだけ。あとから画面を開いた人の会員に、付け替わる', cls='ts amber')
    return s


def passed():
    """会員は画面が持ち、呼び出しごとに引数で渡す"""
    s = Svg(720, 366, '会員は画面が持ち、呼び出しごとに引数で渡す',
            '佐藤さんの画面と鈴木さんの画面は、どちらも同じ1つの OrderService を指す。OrderService には、会員を入れる欄がない。'
            '会員を指しているのは、それぞれの画面だけ。画面は、OrderService を呼ぶたびに、自分の会員を引数で渡す。')
    a, b = _screens(s)
    s.rect(300, 122, 190, 84, cls='teal', rx=8)
    s.text(314, 140, 'OrderService（1つ）', cls='t tb teal')
    s.text(314, 178, '会員の欄はない', cls='t teal')
    s.line(*a, 294, 146, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*b, 294, 188, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(228, 96, '佐藤さんを引数で渡す', cls='ts')
    s.text(228, 244, '鈴木さんを引数で渡す', cls='ts')
    s.text(20, 350, 'サービスは1つのまま。会員は、画面ごとに別々に持っている', cls='ts amber')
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
            '2：利用者ごとに覚えておくもの。画面など、利用者ごとの実体に置き、サービスを呼ぶときに引数で渡す。'
            '3：みんなで使うもの。1つの実体のフィールドに置ける。変わらないものは、そのまま置く。変わるものは、同時に使える作りにする。'
            '4：気づき方。シングルトンと Bean のフィールドを見て、人や処理によって違うものがないかを確かめる。2人が交互に使うテストを書く。')
    cards = [
        (20, 20, 'gray', '① 1回の呼び出しの間だけ',
         ['引数と、ローカル変数に置く', '呼び出しごとに、別々になる', '例：計算中の合計']),
        (370, 20, 'teal', '② 利用者ごとに覚えておく',
         ['画面など、利用者ごとの実体に置く', 'サービスには、引数で渡す', '例：注文する会員']),
        (20, 210, 'purple', '③ みんなで使う',
         ['1つの実体のフィールドに置ける', '変わるなら、同時に使える作りに', '例：全員の受付件数']),
        (370, 210, 'amber', '④ 間違いに気づくには',
         ['1つのもののフィールドを見る', '人や処理で違うものはないか', '2人が交互に使うテストを書く']),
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
