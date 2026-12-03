"""Day5（生成）の図を作る。出力先: assets/figures/day5/"""
from svgkit import Svg


def _slot(s, x, y):
    """矢印の出る欄を描く。中央の位置を返す"""
    s.rect(x, y, 56, 32, cls='purple', rx=4)
    s.raw(f'<circle class="fill-purple" cx="{x + 28:g}" cy="{y + 16:g}" r="4"/>')
    return x + 28, y + 16


def _import(s):
    """取り込みと2つのチェックを描く。取り込み・商品のチェック・数量のチェックの、エラーの欄の位置を返す"""
    s.rect(20, 20, 180, 196, cls='teal', rx=8)
    s.text(34, 40, '1回の取り込み', cls='t tb teal')
    s.text(34, 76, 'エラー', cls='t teal')
    out = [_slot(s, 126, 60)]
    for k, (name, label) in enumerate((('商品のチェック', '商品'), ('数量のチェック', '数量'))):
        sy, wy = 110 + k * 50, 92 + k * 82
        s.text(34, sy + 16, label, cls='t teal')
        dx, dy = _slot(s, 126, sy)
        s.rect(260, wy, 180, 70, cls='teal', rx=8)
        s.text(274, wy + 18, name, cls='t tb teal')
        s.text(274, wy + 48, 'エラー', cls='t teal')
        s.line(dx, dy, 254, wy + 35, cls='ln ln-purple', arrow=True, sw=1.8)
        out.append(_slot(s, 366, wy + 32))
    return out


def separate():
    """取り込みと2つのチェックが、それぞれ入れ物を new した"""
    s = Svg(720, 286, 'それぞれが new したので、エラーの入れ物が3つある',
            '取り込みが、エラーの入れ物・商品のチェック・数量のチェックの3つを指している。取り込みが指す入れ物は、0件のまま。'
            '商品のチェックは自分で作った別の入れ物を指し、2行目のエラーが入っている。数量のチェックも自分で作った別の入れ物を指し、3行目のエラーが入っている。'
            '入れ物の実体は3つある。')
    own, product, quantity = _import(s)
    s.box(530, 20, 170, 56, 'エラーの入れ物', cls='amber', sub='0件', sw=2)
    s.box(530, 100, 170, 56, 'エラーの入れ物', cls='teal', sub='2行目のエラー')
    s.box(530, 180, 170, 56, 'エラーの入れ物', cls='teal', sub='3行目のエラー')
    s.line(*own, 524, 46, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*product, 524, 130, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*quantity, 524, 210, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(20, 264, 'エラーは見つかっているが、取り込みが見ている入れ物には、誰も足していない', cls='ts amber')
    return s


def shared():
    """取り込みが1つ作り、両方のチェックに渡した"""
    s = Svg(720, 286, '1つを作って渡すと、エラーが同じ入れ物に集まる',
            '取り込みがエラーの入れ物を1つ作り、商品のチェックと数量のチェックに渡している。取り込みと2つのチェックから出る矢印は、どれも同じ入れ物を指す。'
            '入れ物には、2行目と3行目のエラーが入っている。')
    own, product, quantity = _import(s)
    s.box(530, 36, 170, 64, 'エラーの入れ物', cls='amber', sub='2行目・3行目のエラー', sw=2)
    s.line(*own, 524, 56, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*product, 524, 86, cls='ln ln-purple', arrow=True, sw=1.8)
    s.line(*quantity, 580, 106, cls='ln ln-purple', arrow=True, sw=1.8)
    s.text(20, 264, '取り込みが1つだけ作り、両方のチェックに渡した。どこから足しても、取り込みから見える', cls='ts amber')
    return s


def makers():
    """誰が作るかと、いくつできるか"""
    s = Svg(720, 296, '誰が作るかと、いくつできるか',
            '作り方は3つ。new は、使う側が自分で作り、動くたびに新しい実体ができる。ファクトリメソッドは、作るメソッドに頼み、新しいことも使い回すこともある。'
            'DI コンテナは、設定のとおりにコンテナが作って渡す。Spring では、何も指定しなければ、1つのコンテナの中で、登録した部品（Bean の定義）ごとに1つを使い回す。')
    for x, t in ((20, '作り方'), (250, '誰が作るか'), (480, 'いくつできるか')):
        s.text(x, 20, t, cls='ts')
    rows = [
        ('new', 'new ErrorList()', '使う側', '自分で作る', '動くたびに、新しい実体', '', 'teal'),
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
            '2：Factory。作る役目のことで、毎回新しく作るものも、使い回すものもある。'
            '3：使い回すもの。理由は、状態をみんなで使うためと、作るのに手間がかかるため。範囲を決めて1つ作り、使う側に渡す。'
            '4：DI コンテナ。作る・取っておく・渡すを引き受ける、大きな Factory。')
    cards = [
        (20, 20, 'gray', '① new',
         ['動いた回数だけ、新しい実体', '同じ引数でも、別々の実体', '使う側を並べて、数を確かめる']),
        (370, 20, 'teal', '② Factory',
         ['「作る役目」のこと', '毎回新しいものも、使い回しもある', 'どちらかは、説明で確かめる']),
        (20, 210, 'amber', '③ 使い回すもの',
         ['状態をみんなで使う・作る手間', '範囲を決めて、1つ作る', '使う側は、作らずに受け取る']),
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
