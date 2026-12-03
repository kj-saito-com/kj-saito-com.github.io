"""Day8（回収とあふれ）の図を作る。出力先: assets/figures/day8/"""
from svgkit import Svg


def _arrow(s, a, b, cls='purple'):
    s.line(*a, *b, cls=f'ln ln-{cls}', arrow=True, sw=1.8)


def _dot(s, x, y):
    s.raw(f'<circle class="fill-purple" cx="{x:g}" cy="{y:g}" r="4"/>')
    return x, y


def _static(s, y, name):
    """左端の static フィールド。矢印の出る位置を返す"""
    s.text(20, y + 5, name, cls='t tb mono')
    s.text(20, y + 25, 'static', cls='ts')
    s.rect(106, y, 40, 30, cls='purple', rx=4)
    return _dot(s, 126, y + 15)


def scene():
    """通販サイトのアプリが、商品 API を呼び出し、かかった時間を記録する"""
    s = Svg(720, 250, '通販サイトのアプリが、商品 API を呼び出す',
            '左から、利用者のブラウザ、通販サイトのアプリ、商品 API の順に並んでいる。利用者が商品ページを開くと、通販サイトのアプリが、商品 API を呼び出す。'
            '通販サイトのアプリのメモリの中に、記録カードがある。カードには、パス、回数、合計の時間を書く欄がある。')
    s.box(20, 60, 130, 64, '利用者', cls='gray', sub='ブラウザ')
    s.rect(240, 20, 250, 200, cls='teal', rx=8)
    s.text(365, 44, '通販サイトのアプリ', cls='t tb teal', anchor='middle')
    s.text(365, 92, '商品ページを作る', cls='t teal', anchor='middle')
    s.box(590, 60, 110, 64, '商品 API', cls='gray', sub='別のアプリ')
    s.line(150, 92, 234, 92, arrow=True)
    s.text(192, 74, '開く', cls='ts', anchor='middle')
    s.line(490, 92, 584, 92, arrow=True)
    s.text(537, 74, '呼び出す', cls='ts', anchor='middle')
    s.rect(262, 124, 206, 80, cls='amber', rx=4)
    s.text(274, 144, '記録カード', cls='t tb amber')
    s.text(274, 166, 'パス', cls='ts amber')
    s.text(274, 188, '回数・合計の時間', cls='ts amber')
    s.text(506, 164, 'メモリの中にある', cls='ts')
    s.text(506, 184, '呼び出すたびに書き足す', cls='ts')
    return s


def cards():
    """商品の数だけ、記録カードが残る"""
    s = Svg(720, 350, '商品は残らず、記録カードだけが残っている',
            'static フィールド REGISTRY から、登録簿、その中の Map とたどれる。Map には、/products/1、/products/1/stock、/products/2、と、商品番号の入ったパスの数だけ欄があり、'
            'それぞれが、別の記録カード（Timer の実体）を指している。Timer に書いてある回数は、商品1のものが1001回、ほかは1回である。商品1000まで表示すると、Timer は2000個になる。'
            '取得した商品（Product）は、どこからも指されていないので、回収の対象になっている。')
    a = _static(s, 114, 'REGISTRY')
    s.rect(186, 20, 290, 250, cls='teal', rx=8)
    s.text(198, 40, '登録簿（MeterRegistry）', cls='t tb teal')
    s.text(198, 64, 'Map', cls='t mono teal')
    s.rect(246, 56, 218, 202, cls='purple', rx=4)
    _arrow(s, a, (180, 129))
    rows = (('/products/1', 78, '1001回'), ('/products/1/stock', 118, '1001回'), ('/products/2', 158, '1回'), ('/products/1000/stock', 236, '1回'))
    for k, y, n in rows:
        s.text(256, y, k, cls='t mono purple')
        p = _dot(s, 448, y)
        s.box(540, y - 16, 160, 32, f'Timer：{n}', cls='amber' if '1000/' in k else 'teal', bold=False)
        _arrow(s, p, (534, y))
    s.text(620, 40, '記録カード（Timer）', cls='t tb teal', anchor='middle')
    s.text(350, 197, '⋮', cls='t tb purple', anchor='middle')
    s.text(620, 197, '⋮', cls='t tb', anchor='middle')
    s.box(186, 292, 160, 36, '商品（Product）', cls='gray', dashed=True, bold=False)
    s.text(360, 310, 'どこからも指されていない。回収の対象', cls='ts')
    return s


def after():
    """showPage の実行中と、終わったあと。商品は消え、Timer は残る"""
    s = Svg(720, 400, 'showPage が終わると、商品への道のりだけがなくなる',
            '商品2のページを表示する showPage の、実行中と、終わったあとの、2つの場面。商品と在庫を取得して、ページを作っているところ：ローカル変数 product は、商品2を指している。static フィールド REGISTRY から、登録簿を通って、パスが /products/2 の Timer へたどれる。商品2も Timer も、たどれる。在庫の Timer は省いている。'
            '終わったあと：ローカル変数 product はなくなり、商品2へは、たどれなくなった。商品2は、回収の対象になる。REGISTRY からの矢印は変わらないので、Timer は、たどれるまま残っている。')
    for y, live in ((20, True), (214, False)):
        s.text(20, y + 4, 'showPage(2) が、商品と在庫を取得して、ページを作っているところ' if live else 'showPage(2) が終わったあと', cls='t tb')
        s.text(20, y + 46, 'product', cls='t tb mono')
        s.text(20, y + 66, 'ローカル変数', cls='ts')
        s.rect(126, y + 40, 40, 30, cls='purple' if live else 'gray', rx=4, dashed=not live)
        s.box(430, y + 34, 130, 42, '商品2', cls='teal' if live else 'gray', dashed=not live)
        s.text(580, y + 55, 'たどれる' if live else '回収の対象', cls='ts')
        if live:
            _arrow(s, _dot(s, 146, y + 55), (424, y + 55))
        s.text(20, y + 118, 'REGISTRY', cls='t tb mono')
        s.text(20, y + 138, 'static', cls='ts')
        s.rect(126, y + 112, 40, 30, cls='purple', rx=4)
        s.box(236, y + 106, 120, 42, '登録簿', cls='teal')
        s.box(430, y + 104, 130, 46, 'Timer', sub='/products/2', cls='teal' if live else 'amber', sw=1.2 if live else 2)
        _arrow(s, _dot(s, 146, y + 127), (230, y + 127))
        _arrow(s, (356, y + 127), (424, y + 127))
        s.text(580, y + 127, 'たどれる' if live else 'たどれるまま残る', cls='ts' if live else 'ts amber')
    s.line(20, 192, 700, 192, cls='grid')
    return s


def cycle():
    """互いに指し合っていても、GC ルートからたどれなければ回収の対象"""
    s = Svg(720, 236, '互いに指し合っていても、GC ルートからたどれなければ、回収の対象になる',
            '2つの場面。メソッドの実行中：ローカル変数 product から商品へ、商品からレビューへ矢印があり、レビューからも商品へ矢印が戻っている。どちらもたどれるので、残る。'
            'メソッドが終わったあと：変数 product と、そこから商品への矢印がなくなった。商品とレビューの間の2本の矢印は、前と同じように残っているが、GC ルートからはどちらにもたどれないので、両方とも回収の対象になる。')
    for y, live in ((20, True), (128, False)):
        s.text(20, y + 8, 'メソッドの実行中' if live else 'メソッドが終わったあと', cls='t tb')
        s.text(20, y + 46, 'product', cls='t tb mono')
        s.text(20, y + 66, 'ローカル変数', cls='ts')
        cls = 'teal' if live else 'gray'
        s.rect(126, y + 40, 40, 30, cls='purple' if live else 'gray', rx=4, dashed=not live)
        s.box(250, y + 28, 120, 54, '商品', cls=cls, dashed=not live)
        s.box(470, y + 28, 120, 54, 'レビュー', cls=cls, dashed=not live)
        if live:
            _arrow(s, _dot(s, 146, y + 55), (244, y + 55))
        _arrow(s, (370, y + 45), (464, y + 45))
        _arrow(s, (470, y + 65), (376, y + 65))
    s.text(606, 75, 'たどれる', cls='ts')
    s.text(606, 183, '回収の対象', cls='ts')
    return s


def memory():
    """使っているメモリの移り変わり。正常なときと、リークしているとき"""
    s = Svg(720, 300, '使っているヒープの移り変わり',
            '横軸は時間、縦軸は使っているヒープの量の、2つのグラフ。どちらも、処理が進むと増え、GC が動くと減るので、のこぎりの歯の形になる。'
            '正常なときの例：同じくらいの忙しさが続く間、GC のあとに残る量は、ほぼ同じである。リークしているときの例：同じくらいの忙しさなのに、GC のあとに残る量が、長い間増え続ける。このまま増え続けると、新しい実体を置けなくなり、OutOfMemoryError になる。')
    for x0, title, cls, lows in ((40, '正常なときの例', 'teal', (180, 180, 180, 180, 180, 180)), (390, 'リークしているときの例', 'coral', (180, 160, 138, 114, 90, 66))):
        s.text(x0, 11, title, cls=f't tb {cls}')
        s.line(x0, 210, x0 + 296, 210, cls='axis', arrow=True)
        s.line(x0, 210, x0, 40, cls='axis', arrow=True)
        s.line(x0, 58, x0 + 290, 58, cls='grid', dashed=True, sw=1.5)
        s.text(x0 + 290, 46, 'ヒープの上限', cls='ts', anchor='end')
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
    s.text(48, 34, '使っているヒープ', cls='ts')
    s.text(398, 34, '使っているヒープ', cls='ts')
    s.text(40, 252, 'GC のあとに残る量は、ほぼ同じ', cls='ts teal')
    s.text(390, 252, 'GC のあとに残る量が、長い間増え続ける', cls='ts coral')
    s.text(40, 284, '同じくらいの忙しさで、ヒープ全体を片付ける GC のあとを比べる。見るのは、山ではなく谷の高さ', cls='ts')
    return s


def quiz():
    """演習2：はじめて見る図。何が注文を残しているか"""
    s = Svg(720, 320, '演習2の図：佐藤さんが、注文の詳細画面を閉じたあと',
            '佐藤さんが、注文の詳細画面を閉じたあとの図。static フィールド NOTIFIER から、お知らせ係を指す矢印がある。お知らせ係は、listeners という一覧（List）を持っていて、一覧の0番が、閉じた詳細画面を指している。詳細画面の order の欄は、注文を指している。'
            'static フィールド SESSIONS から、セッションの一覧を通って、佐藤さんのセッションへたどれる。セッションの lastOrder の欄も、同じ注文を指している。注文は明細を指し、明細も注文を指している。')
    a = _static(s, 60, 'NOTIFIER')
    s.rect(186, 12, 140, 104, cls='teal', rx=8)
    s.text(198, 31, 'お知らせ係', cls='t tb teal')
    s.text(198, 58, 'listeners（List）', cls='ts teal')
    s.rect(196, 74, 120, 30, cls='purple', rx=4)
    s.text(206, 89, '0', cls='t mono purple')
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
            '3：出た行が、原因とは限らない。最後に足りなくなった場所に出る。残っているものから、矢印を逆にたどって、持っているものを探す。'
            '4：何種類まで増えるかを考える。長く生きる入れ物には、自分で作っていないものもある。種類に限りがないなら、残す単位を見直す。')
    cards = [
        (20, 20, 'teal', '① 消えるのは、たどれないもの',
         ['GC ルートから強参照でたどれなければ、', '互いに指し合っていても、', '回収の対象になる']),
        (370, 20, 'coral', '② リークは、残り続けるもの',
         ['もう使わないのに、たどれる', '増え続けると、', 'OutOfMemoryError になる']),
        (20, 210, 'gray', '③ 出た行が、原因とは限らない',
         ['最後に足りなくなった場所に出る', '残っているものから、矢印を逆に', 'たどって、持っているものを探す']),
        (370, 210, 'purple', '④ 何種類まで増えるかを考える',
         ['長く生きる入れ物は、部品の中にもある', '種類に限りがないなら、', '残す単位を見直す']),
    ]
    for x, y, ramp, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, sw=1.5, dashed=ramp == 'coral')
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'scene': scene,
    'cards': cards,
    'after': after,
    'cycle': cycle,
    'memory': memory,
    'quiz': quiz,
    'summary': summary,
}
