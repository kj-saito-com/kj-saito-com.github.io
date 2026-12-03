"""Day7（寿命）の図を作る。出力先: assets/figures/day7/"""
from svgkit import Svg


def _arrow(s, a, b, cls='purple'):
    s.line(*a, *b, cls=f'ln ln-{cls}', arrow=True, sw=1.8)


def _dot(s, x, y):
    s.raw(f'<circle class="fill-purple" cx="{x:g}" cy="{y:g}" r="4"/>')
    return x, y


def _sessions(s, y, attr='order', cls='teal'):
    """static の SESSIONS から、佐藤さんのセッションまで。attr の欄の、矢印の出る位置を返す（attr がなければ None）"""
    s.text(20, y + 37, 'SESSIONS', cls='t tb mono')
    s.text(20, y + 57, 'static', cls='ts')
    s.rect(106, y + 32, 40, 30, cls='purple', rx=4)
    a = _dot(s, 126, y + 47)
    s.text(176, y + 14, 'セッションの一覧', cls='ts')
    s.rect(176, y + 27, 100, 40, cls='purple', rx=4)
    s.text(186, y + 47, 'S001', cls='t mono purple')
    b = _dot(s, 254, y + 47)
    s.rect(310, y, 130, 94, cls=cls, rx=8)
    s.text(322, y + 18, 'セッション', cls=f't tb {cls}')
    s.text(322, y + 44, 'user：佐藤', cls=f'ts {cls}')
    _arrow(s, a, (170, y + 47))
    _arrow(s, b, (304, y + 47))
    if not attr:
        return None
    s.rect(320, y + 58, 110, 28, cls='purple', rx=4)
    s.text(330, y + 72, attr, cls='t mono purple')
    return _dot(s, 410, y + 72)


def session():
    """2回目の注文で「追加」を押したあと。1回目の注文に足している"""
    s = Svg(720, 190, '2回目の「追加」は、1回目の注文に明細を足している',
            '2回目の注文で「追加」を押したあとの図。static フィールド SESSIONS から、セッションの一覧、佐藤さんのセッションとたどれる。'
            'セッションの order の欄は、1回目に作った注文を指したままである。そのため、2回目に足したペンは、1回目のノートと同じ注文に入った。')
    c = _sessions(s, 30)
    s.box(480, 75, 84, 54, '注文', cls='teal', sub='1回目に作成')
    s.box(610, 34, 92, 50, 'ノート×2', cls='teal', sub='1回目に追加')
    s.box(610, 116, 92, 50, 'ペン×1', cls='amber', sub='2回目に追加', sw=2)
    _arrow(s, c, (474, 102))
    _arrow(s, (564, 92), (604, 65))
    _arrow(s, (564, 112), (604, 137))
    s.text(20, 174, 'order の欄は、完了したあとも、1回目の注文を指したまま', cls='ts amber')
    return s


def lifetime():
    """要る長さと、実際に残る長さ"""
    s = Svg(720, 300, '要る長さと、実際に残る長さ',
            '左から右へ時間が進む。セッションは、ログインからログアウトまで続く。1回目の注文と2回目の注文が要るのは、それぞれ入力を始めてから完了するまでの短い間だけである。'
            '各リクエストのローカル変数は、もっと短い。ところが、1回目の注文の実体は、セッションが指しているので、入力を始めたときからログアウトまで残っている。')
    s.text(190, 18, 'ログイン', cls='ts')
    s.text(700, 18, 'ログアウト', cls='ts', anchor='end')
    s.line(190, 36, 696, 36, arrow=True)
    rows = [('セッション', '', [(190, 510, '')], 'purple', False),
            ('ローカル変数', 'ボタンを押すたびに', [(230, 18, ''), (290, 18, ''), (350, 18, ''), (500, 18, ''), (580, 18, '')], 'gray', False),
            ('注文が要る間', '入力から完了まで', [(230, 138, '1回目'), (500, 98, '2回目')], 'teal', False),
            ('1回目の注文の実体', '実際に残る間', [(230, 470, '完了したあとも、残っている')], 'coral', True)]
    for i, (a, b, bars, cls, dashed) in enumerate(rows):
        y = 50 + i * 54
        if b:
            s.text(20, y + 12, a, cls='t tb')
            s.text(20, y + 31, b, cls='ts')
        else:
            s.text(20, y + 21, a, cls='t tb')
        for x, w, label in bars:
            s.rect(x, y + 4, w, 34, cls=cls, rx=4, dashed=dashed)
            if label:
                s.text(x + w / 2, y + 21, label, cls=f't {cls}', anchor='middle')
    s.text(20, 284, '要る間が終わっても、長く生きるものが指していれば、実体は残る', cls='ts coral')
    return s


def reachable():
    """1回目の注文を完了したあと。GC ルートから、セッションを経由して注文までたどれる"""
    s = Svg(720, 250, 'GC ルートから、セッションを経由して、注文までたどれる',
            '1回目の注文を完了したあとの図。complete のローカル変数 order は、メソッドが終わって、なくなった。'
            'しかし、GC ルートの1つである static フィールド SESSIONS から、セッションの一覧、佐藤さんのセッション、注文、明細の順に、矢印をたどれる。たどれる間、注文と明細は回収されない。')
    s.text(20, 18, 'GC ルート', cls='t tb')
    c = _sessions(s, 30)
    s.box(480, 75, 84, 54, '注文', cls='amber', sw=2)
    s.box(610, 77, 92, 50, 'ノート×2', cls='teal')
    _arrow(s, c, (474, 102))
    _arrow(s, (564, 102), (604, 102))
    s.text(480, 148, 'たどれるので、回収されない', cls='ts amber')
    s.text(20, 183, 'order', cls='t tb mono')
    s.text(20, 203, 'ローカル変数', cls='ts')
    s.rect(106, 178, 40, 30, cls='gray', rx=4, dashed=True)
    s.text(176, 193, 'メソッドが終わって、変数ごとなくなった', cls='ts')
    s.text(20, 234, 'ローカル変数からの矢印がなくなっても、セッションからの矢印が残っている', cls='ts')
    return s


def tabs():
    """2つのタブが、同じセッションの検索結果を使う"""
    s = Svg(720, 230, '2つのタブが、同じ result の欄を使っている',
            'タブ A で「ノート」を検索し、そのあとタブ B で「ペン」を検索した図。2つのタブは、同じセッションを使う。セッションの result の欄は1つしかないので、'
            'はじめはノートの検索結果35件を指していたが、ペンの検索結果12件へ付け替わった。タブ A で2ページ目を開くと、ペンの2ページ目が出る。')
    s.box(20, 30, 150, 54, 'タブ A', cls='gray', sub='「ノート」の1ページ目')
    s.box(20, 126, 150, 54, 'タブ B', cls='gray', sub='「ペン」の1ページ目')
    s.rect(250, 56, 150, 98, cls='teal', rx=8)
    s.text(262, 76, 'セッション', cls='t tb teal')
    s.rect(262, 100, 126, 34, cls='purple', rx=4)
    s.text(272, 117, 'result', cls='t mono purple')
    d = _dot(s, 366, 117)
    s.line(170, 57, 244, 92, arrow=True)
    s.line(170, 153, 244, 120, arrow=True)
    s.box(500, 30, 200, 54, 'ノートの検索結果', cls='gray', sub='35件', dashed=True)
    s.box(500, 126, 200, 54, 'ペンの検索結果', cls='amber', sub='12件', sw=2)
    s.line(*d, 494, 62, cls='ln', arrow=True, dashed=True, sw=1.6)
    _arrow(s, d, (494, 150))
    s.text(20, 212, 'タブ A で「2ページ目」を押すと、ペンの2ページ目が出る', cls='ts amber')
    return s


def removed():
    """セッションから取り除いたあと"""
    s = Svg(720, 190, 'セッションから取り除くと、注文までの道のりが切れる',
            'セッションから order を取り除き、complete が終わったあとの図。complete のローカル変数 order も、なくなっている。static フィールド SESSIONS から、佐藤さんのセッションまではたどれて、ログインした人の名前も残っている。'
            'しかし、セッションから注文への矢印はなくなった。注文と明細は、GC ルートからたどれないので、回収の対象になる。')
    _sessions(s, 30, attr=None)
    s.box(480, 50, 84, 54, '注文', cls='gray', dashed=True)
    s.box(610, 52, 92, 50, 'ノート×2', cls='gray', dashed=True)
    s.line(564, 77, 604, 77, cls='ln', arrow=True, dashed=True, sw=1.6)
    s.text(702, 126, '回収の対象になる', cls='ts', anchor='end')
    s.text(20, 170, '外したのは、セッションから注文への矢印だけ。ログインは続いている', cls='ts')
    return s


def summary():
    """Day7 のまとめ図"""
    s = Svg(720, 400, 'Day7 のまとめ',
            '4つのまとめ。1：スコープと寿命は別。変数名が使えなくなっても、ほかから指されていれば、実体は残る。'
            '2：GC ルートからたどる。実行中のメソッドのローカル変数や、static フィールドから矢印をたどり、届くものは回収されない。'
            '3：要る長さに合う場所に置く。リクエストで足りるものは、セッションに置かない。セッションは、タブの間で共有される。'
            '4：置くなら、取り除くときも決める。完了と取り消しなど、終わり方のすべてで取り除く。')
    cards = [
        (20, 20, 'gray', '① スコープと寿命は別',
         ['変数名が使えなくなっても、', 'ほかから指されていれば、', '実体は残る']),
        (370, 20, 'teal', '② GC ルートからたどる',
         ['ローカル変数や static から始める', '届くものは、回収されない', '届かないものは、回収の対象']),
        (20, 210, 'purple', '③ 要る長さに合う場所に置く',
         ['リクエストで足りるものは、', 'セッションに置かない', 'セッションは、タブの間で共有']),
        (370, 210, 'coral', '④ 置くなら、取り除くときも決める',
         ['入れた処理だけ書くと、残り続ける', '完了・取り消しなど、', '終わり方のすべてで取り除く']),
    ]
    for x, y, ramp, title, rows in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, sw=1.5, dashed=ramp == 'coral')
        s.text(x + 18, y + 28, title, cls=f't tb {ramp}')
        for i, row in enumerate(rows):
            s.text(x + 24, y + 68 + i * 32, row, cls=f't {ramp}')
    return s


FIGURES = {
    'session': session,
    'lifetime': lifetime,
    'reachable': reachable,
    'tabs': tabs,
    'removed': removed,
    'summary': summary,
}
