"""Day8（回収とあふれ）の図を作る。出力先: assets/figures/day8/"""
from svgkit import Svg


def _arrow(s, a, b, cls='purple'):
    s.line(*a, *b, cls=f'ln ln-{cls}', arrow=True, sw=1.8)


def _gone(s, a, b):
    s.line(*a, *b, cls='ln', arrow=True, dashed=True, sw=1.6)


def _dot(s, x, y):
    s.raw(f'<circle class="fill-purple" cx="{x:g}" cy="{y:g}" r="4"/>')
    return x, y


def _static(s, y, name):
    """左端の static フィールド。矢印の出る位置を返す"""
    s.text(20, y + 5, name, cls='t tb mono')
    s.text(20, y + 25, 'static', cls='ts')
    s.rect(106, y, 40, 30, cls='purple', rx=4)
    return _dot(s, 126, y + 15)


def grow():
    """検索した言葉の数だけ、結果が残る"""
    s = Svg(720, 290, '検索した言葉の数だけ、検索結果が残っている',
            'static フィールド SEARCH から、商品を検索するサービスの ProductSearch、その中のキャッシュの Map とたどれる。'
            'Map には、商品1、商品2、と検索した言葉の数だけ欄があり、それぞれが検索結果の商品100件を指している。1000人が違う言葉で検索すると、欄も検索結果も1000個ずつ増える。どれも、取り除かれない。')
    a = _static(s, 114, 'SEARCH')
    s.rect(186, 20, 250, 218, cls='teal', rx=8)
    s.text(198, 40, 'ProductSearch', cls='t tb teal')
    s.text(198, 64, 'cache', cls='t mono teal')
    s.rect(256, 56, 168, 170, cls='purple', rx=4)
    _arrow(s, a, (180, 129))
    for i, (k, y) in enumerate((('商品1', 80), ('商品2', 124), ('商品1000', 202))):
        s.text(268, y, k, cls='t mono purple')
        p = _dot(s, 402, y)
        s.box(500, y - 18, 200, 36, '検索結果（商品100件）', cls='amber' if i == 2 else 'teal', bold=False)
        _arrow(s, p, (494, y))
    s.text(340, 163, '⋮', cls='t tb purple', anchor='middle')
    s.text(600, 163, '⋮', cls='t tb', anchor='middle')
    s.text(20, 270, '新しい言葉で検索されるたびに、欄と検索結果が1つずつ増える。減るところはない', cls='ts amber')
    return s


def cycle():
    """互いに指し合っていても、GC ルートからたどれなければ回収の対象"""
    s = Svg(720, 236, '互いに指し合っていても、GC ルートからたどれなければ、回収の対象になる',
            '2つの場面。変数 order があるとき：変数 order から注文へ、注文から明細へ矢印があり、明細からも注文へ矢印が戻っている。どちらもたどれるので、残る。'
            'メソッドが終わったあと：変数 order はなくなった。注文と明細は、互いに指し合ったままだが、GC ルートからはどちらにもたどれないので、両方とも回収の対象になる。')
    for y, live in ((20, True), (128, False)):
        s.text(20, y + 8, 'メソッドの実行中' if live else 'メソッドが終わったあと', cls='t tb')
        s.text(20, y + 46, 'order', cls='t tb mono')
        s.text(20, y + 66, 'ローカル変数', cls='ts')
        cls = 'teal' if live else 'gray'
        s.rect(126, y + 40, 40, 30, cls='purple' if live else 'gray', rx=4, dashed=not live)
        s.box(250, y + 28, 120, 54, '注文', cls=cls, dashed=not live)
        s.box(470, y + 28, 120, 54, '明細', cls=cls, dashed=not live)
        if live:
            _arrow(s, _dot(s, 146, y + 55), (244, y + 55))
            _arrow(s, (370, y + 45), (464, y + 45))
            _arrow(s, (470, y + 65), (376, y + 65))
        else:
            _gone(s, (370, y + 45), (464, y + 45))
            _gone(s, (470, y + 65), (376, y + 65))
    s.text(606, 75, 'たどれる', cls='ts')
    s.text(606, 183, '回収の対象', cls='ts')
    return s


def memory():
    """使っているメモリの移り変わり。正常なときと、リークしているとき"""
    s = Svg(720, 300, '使っているメモリの移り変わり',
            '横軸は時間、縦軸は使っているメモリの、2つのグラフ。どちらも、処理が進むと増え、GC が動くと減るので、のこぎりの歯の形になる。'
            '正常なときの例：同じくらいの忙しさが続く間、GC のあとに残る量は、ほぼ同じである。リークしているときの例：同じくらいの忙しさなのに、GC のあとに残る量が、長い間増え続ける。上限まで届くと、OutOfMemoryError になる。')
    for x0, title, cls, lows in ((40, '正常なときの例', 'teal', (180, 180, 180, 180, 180, 180)), (390, 'リークしているときの例', 'coral', (180, 160, 138, 114, 90, 66))):
        s.text(x0, 18, title, cls=f't tb {cls}')
        s.line(x0, 210, x0 + 296, 210, cls='axis', arrow=True)
        s.line(x0, 210, x0, 40, cls='axis', arrow=True)
        s.line(x0, 58, x0 + 290, 58, cls='grid', dashed=True, sw=1.5)
        s.text(x0 + 290, 46, '使えるメモリの上限', cls='ts', anchor='end')
        x, d = x0 + 4, f'M{x0 + 4} {lows[0]}'
        for i, low in enumerate(lows[1:], 1):
            x += 46
            top = 96 if cls == 'teal' else max(62, lows[i - 1] - 62)
            d += f'L{x} {top}L{x} {low}'
        if cls == 'teal':
            d += f'L{x + 46} 96'
        else:
            d += f'L{x + 12} 58'
            s.text(x0 + 296, 80, 'あふれる', cls='ts coral', anchor='end')
        s.path(d, cls=f'ln ln-{cls}', sw=2)
        s.text(x0 + 290, 226, '時間', cls='ts', anchor='end')
    s.text(40, 252, 'GC のあとに残る量は、ほぼ同じ', cls='ts teal')
    s.text(390, 252, 'GC のあとに残る量が、長い間増え続ける', cls='ts coral')
    s.text(40, 284, 'どちらも、同じくらいの忙しさが続いているとき。見るのは、山の高さではなく、GC のあとの谷の高さ', cls='ts')
    return s


def limited():
    """使った順に並べ、上限を超えたら先頭を取り除く"""
    s = Svg(720, 250, '使った順に並べ、上限を超えたら、先頭を取り除く',
            '上限が4件のキャッシュの例。1：A、B、C、D の順に検索した。A が、いちばん長く使われていない。2：もう一度 A を検索すると、A は最後に移り、B が先頭になる。'
            '3：新しく E を検索すると5件になるので、先頭の B を取り除く。C、D、A、E が残る。')
    s.text(300, 18, '長く使われていない', cls='ts')
    s.text(700, 18, '最近使った', cls='ts', anchor='end')
    s.line(424, 18, 618, 18, arrow=True)
    rows = [('① A・B・C・D の順に検索', ['A', 'B', 'C', 'D'], None, None),
            ('② もう一度 A を検索', ['B', 'C', 'D', 'A'], 'A', None),
            ('③ 新しく E を検索', ['B', 'C', 'D', 'A', 'E'], 'E', 'B')]
    for i, (label, keys, now, out) in enumerate(rows):
        y = 40 + i * 60
        s.text(20, y + 21, label, cls='t tb')
        x = 300 if len(keys) == 5 else 384
        for k in keys:
            s.box(x, y, 68, 42, k, cls='amber' if k == now else 'gray' if k == out else 'purple', dashed=k == out, sw=2 if k == now else 1.2)
            x += 84
    s.text(334, 218, '取り除く', cls='ts', anchor='middle')
    s.text(20, 238, '上限が4件のときの例', cls='ts')
    return s


def quiz():
    """演習2：はじめて見る図。何が注文を残しているか"""
    s = Svg(720, 320, '演習2の図：佐藤さんが、注文の詳細画面を閉じたあと',
            '佐藤さんが、注文の詳細画面を閉じたあとの図。static フィールド NOTIFIER から、お知らせ係を指す矢印がある。お知らせ係の listeners の欄は、閉じた詳細画面を指している。詳細画面の order の欄は、注文を指している。'
            'static フィールド SESSIONS から、セッションの一覧を通って、佐藤さんのセッションへたどれる。セッションの lastOrder の欄も、同じ注文を指している。注文は明細を指し、明細も注文を指している。')
    a = _static(s, 60, 'NOTIFIER')
    s.rect(186, 34, 140, 82, cls='teal', rx=8)
    s.text(198, 54, 'お知らせ係', cls='t tb teal')
    s.rect(196, 74, 120, 30, cls='purple', rx=4)
    s.text(204, 89, 'listeners', cls='t mono purple')
    b = _dot(s, 302, 89)
    s.rect(376, 34, 130, 82, cls='teal', rx=8)
    s.text(388, 54, '閉じた詳細画面', cls='t tb teal')
    s.rect(386, 74, 110, 30, cls='purple', rx=4)
    s.text(394, 89, 'order', cls='t mono purple')
    c = _dot(s, 482, 89)
    d = _static(s, 224, 'SESSIONS')
    s.text(186, 210, 'セッションの一覧', cls='ts')
    s.rect(186, 224, 100, 30, cls='purple', rx=4)
    s.text(196, 239, 'S001', cls='t mono purple')
    e = _dot(s, 264, 239)
    s.rect(336, 190, 170, 82, cls='teal', rx=8)
    s.text(348, 210, '佐藤さんのセッション', cls='t tb teal')
    s.rect(346, 230, 150, 30, cls='purple', rx=4)
    s.text(354, 245, 'lastOrder', cls='t mono purple')
    f = _dot(s, 482, 245)
    s.box(560, 130, 60, 54, '注文', cls='teal')
    s.box(660, 130, 50, 54, '明細', cls='teal')
    _arrow(s, a, (180, 75))
    _arrow(s, b, (370, 89))
    _arrow(s, c, (560, 128))
    _arrow(s, d, (180, 239))
    _arrow(s, e, (330, 239))
    _arrow(s, f, (560, 188))
    _arrow(s, (620, 148), (654, 148))
    _arrow(s, (660, 168), (626, 168))
    s.text(20, 304, '画面は閉じた。変数 NOTIFIER と SESSIONS は、アプリが終わるまである', cls='ts')
    return s


def summary():
    """Day8 のまとめ図"""
    s = Svg(720, 400, 'Day8 のまとめ',
            '4つのまとめ。1：消えるのは、たどれないもの。GC ルートから強参照でたどれなければ、互いに指し合っていても、回収の対象になる。'
            '2：リークは、残り続けるもの。もう使わないのに、たどれるせいで残り、増え続けると OutOfMemoryError になる。'
            '3：出た行が、原因とは限らない。最後に少し足りなくなった場所に出る。増え続けている入れ物を探し、そこまでの道のりをたどる。'
            '4：長く生きる入れ物には、上限を。キーが何種類になりうるかと、いつ減るかを、作るときに決める。')
    cards = [
        (20, 20, 'teal', '① 消えるのは、たどれないもの',
         ['GC ルートから強参照でたどれなければ、', '互いに指し合っていても、', '回収の対象になる']),
        (370, 20, 'coral', '② リークは、残り続けるもの',
         ['もう使わないのに、たどれる', '増え続けると、', 'OutOfMemoryError になる']),
        (20, 210, 'gray', '③ 出た行が、原因とは限らない',
         ['最後に足りなくなった場所に出る', '増え続けている入れ物を探し、', 'そこまでの道のりをたどる']),
        (370, 210, 'purple', '④ 長く生きる入れ物には、上限を',
         ['キーは、何種類になりうるか', 'いつ、減るか', '作るときに決める']),
    ]
    for x, y, ramp, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, sw=1.5, dashed=ramp == 'coral')
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'grow': grow,
    'cycle': cycle,
    'memory': memory,
    'limited': limited,
    'quiz': quiz,
    'summary': summary,
}
