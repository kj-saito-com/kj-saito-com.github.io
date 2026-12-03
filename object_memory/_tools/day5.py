"""Day5（生成）の図を作る。出力先: assets/figures/day5/"""
from svgkit import Svg


def _slot(s, x, y):
    """矢印の出る欄を描く。中央の位置を返す"""
    s.rect(x, y, 56, 32, cls='purple', rx=4)
    s.raw(f'<circle class="fill-purple" cx="{x + 28:g}" cy="{y + 16:g}" r="4"/>')
    return x + 28, y + 16


def _reception(s, y):
    """受付処理と2つの窓口を描く。窓口の採番器の欄の位置を返す"""
    s.rect(20, y, 180, 140, cls='teal', rx=8)
    s.text(34, y + 20, '受付処理 0410', cls='t tb teal')
    out = []
    for k, (name, wy) in enumerate((('Web の窓口', y - 4), ('電話の窓口', y + 76))):
        sy = y + 42 + k * 46
        s.text(34, sy + 16, ('Web', '電話')[k], cls='t teal')
        dx, dy = _slot(s, 126, sy)
        s.rect(260, wy, 180, 68, cls='teal', rx=8)
        s.text(274, wy + 18, name, cls='t tb teal')
        s.text(274, wy + 46, '採番器', cls='t teal')
        s.line(dx, dy, 254, wy + 34, cls='ln ln-purple', arrow=True, sw=1.8)
        out.append(_slot(s, 366, wy + 30))
    return out


def separate():
    """窓口がそれぞれ採番器を new した"""
    s = Svg(720, 210, '窓口がそれぞれ new したので、採番器が2つある',
            '受付処理が、Web の窓口と電話の窓口を指している。Web の窓口は自分で作った採番器を指し、最後の番号は 2。'
            '電話の窓口は自分で作った別の採番器を指し、最後の番号は 1。採番器の実体は2つあり、互いの番号を知らない。')
    web, phone = _reception(s, 18)
    s.box(530, 20, 170, 56, '採番器', cls='amber', sub='最後の番号 2', sw=2)
    s.box(530, 100, 170, 56, '採番器', cls='amber', sub='最後の番号 1', sw=2)
    s.line(*web, 524, 52, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*phone, 524, 132, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(260, 186, '窓口が自分で new したので、採番器は2つ。互いの番号を知らない', cls='ts amber')
    return s


def shared():
    """受付処理が1つ作り、両方の窓口に渡した"""
    s = Svg(720, 210, '1つを作って渡すと、どちらの窓口も同じ採番器を使う',
            '受付処理が採番器を1つ作り、Web の窓口と電話の窓口に渡している。2つの窓口から出る矢印は、どちらも同じ採番器を指す。'
            '最後の番号は 3 で、どちらの窓口で受け付けても、続きの番号になる。')
    web, phone = _reception(s, 18)
    s.box(530, 60, 170, 56, '採番器', cls='amber', sub='最後の番号 3', sw=2)
    s.line(*web, 524, 78, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*phone, 524, 98, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(260, 186, '受付処理が1つだけ作り、両方の窓口に渡した。番号は続きになる', cls='ts amber')
    return s


def makers():
    """誰が作るかと、いくつできるか"""
    s = Svg(720, 296, '誰が作るかと、いくつできるか',
            '作り方は3つ。new は、使う側が自分で作り、動くたびに新しい実体ができる。ファクトリメソッドは、作るメソッドに頼み、新しいことも使い回すこともある。'
            'DI コンテナは、設定のとおりにコンテナが作って渡す。Spring では、何も指定しなければ、1つのコンテナの中で、登録した部品（Bean の定義）ごとに1つを使い回す。')
    for x, t in ((20, '作り方'), (250, '誰が作るか'), (480, 'いくつできるか')):
        s.text(x, 20, t, cls='ts')
    rows = [
        ('new', 'new Counter()', '使う側', '自分で作る', '動くたびに、新しい実体', '', 'teal'),
        ('ファクトリメソッド', 'List.of(…) など', '呼ばれたメソッド', '作り方を知っている', '新しいことも、', '使い回すこともある', 'teal'),
        ('DI コンテナ', 'Spring など', 'コンテナ', '設定のとおりに作って渡す', '登録した部品ごとに、', '1つを使い回す（Spring）', 'teal'),
    ]
    for i, (a, a2, b, b2, c, c2, cls) in enumerate(rows):
        y = 40 + i * 84
        s.box(20, y, 190, 64, a, cls='purple', sub=a2)
        s.box(250, y, 190, 64, b, cls='gray', sub=b2)
        s.rect(480, y, 220, 64, cls=cls)
        if c2:
            s.text(590, y + 22, c, cls=f't {cls}', anchor='middle')
            s.text(590, y + 43, c2, cls=f't {cls}', anchor='middle')
        else:
            s.text(590, y + 32, c, cls=f't {cls}', anchor='middle')
        s.line(210, y + 32, 244, y + 32, arrow=True)
        s.line(440, y + 32, 474, y + 32, arrow=True)
    return s


def summary():
    """Day5 のまとめ図"""
    s = Svg(720, 400, 'Day5 のまとめ',
            '4つのまとめ。1：new。動いた回数だけ、新しい実体ができる。'
            '2：ファクトリメソッド。新しく作ることも使い回すこともあるので、比べるときは equals を使う。'
            '3：状態をみんなで使うもの。どの範囲で1つにするかを決め、組み立てる場所で1つ作って渡す。'
            '4：DI コンテナ。作る・取っておく・渡すを引き受ける、大きな Factory。')
    cards = [
        (20, 20, 'gray', '① new',
         ['動いた回数だけ、新しい実体', '同じ引数でも、別々の実体', '使う側を並べて、数を確かめる']),
        (370, 20, 'teal', '② ファクトリメソッド',
         ['List.of(…)・valueOf(…) など', '新しいことも、使い回しもある', '比べるときは equals']),
        (20, 210, 'amber', '③ 状態をみんなで使うもの',
         ['どの範囲で1つにするかを決める', '組み立てる場所で、1つ作る', '使う側は、作らずに受け取る']),
        (370, 210, 'purple', '④ DI コンテナ',
         ['作る・取っておく・渡す', 'まとめて引き受ける', '大きな Factory と考える']),
    ]
    for x, y, ramp, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, sw=1.5)
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'separate': separate,
    'shared': shared,
    'makers': makers,
    'summary': summary,
}
