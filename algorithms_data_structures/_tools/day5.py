"""Day5（再帰）の図を作る。出力先: assets/figures/day5/"""
from svgkit import Svg


def sum_chain():
    """sumTo(3)：呼び出すたびに n が小さくなり、0 で止まって、答えを返しながら戻る"""
    s = Svg(720, 400, '再帰の行きと帰り：sumTo(3)',
            'sumTo(3) は sumTo(2) を、sumTo(2) は sumTo(1) を、sumTo(1) は sumTo(0) を呼ぶ。呼び出すたびに n が1つ小さくなる。'
            'sumTo(0) は終了条件なので、呼び出さずに 0 を返す。'
            'そこから、sumTo(1) は 1 + 0 で 1、sumTo(2) は 2 + 1 で 3、sumTo(3) は 3 + 3 で 6 を返しながら戻る。')
    s.text(40, 26, 'sumTo(3)：1 から 3 までの合計', cls='t tb')
    w, h, dx, dy = 130, 44, 152, 84
    sums = {3: '3 + 3 = 6', 2: '2 + 1 = 3', 1: '1 + 0 = 1'}
    for k, n in enumerate([3, 2, 1, 0]):
        x, y = 40 + k * dx, 50 + k * dy
        last = n == 0
        s.box(x, y, w, h, f'sumTo({n})', cls='amber' if last else 'gray', mono=True, sw=2 if last else 1.2)
        if last:
            continue
        # 行き：右の端から出て、次の箱の上へ
        nx, ny = x + dx, y + dy
        s.path(f'M{x + w + 2} {y + 14} L{nx + 80} {y + 14} L{nx + 80} {ny - 4}', cls='ln', arrow=True)
        s.text(nx + 90, y + 30, f'sumTo({n - 1}) を呼ぶ', cls='ts')
        # 帰り：次の箱の左の端から出て、この箱の下へ
        s.path(f'M{nx - 2} {ny + 24} L{x + 60} {ny + 24} L{x + 60} {y + h + 6}', cls='ln ln-teal', arrow=True, sw=2)
        s.text(x + 70, ny + 8, f'{[0, 1, 3][n - 1]} を返す', cls='ts teal')
        s.text(x + 56, ny - 12, sums[n], cls='ts teal mono', anchor='end')
    s.text(496, 366, '終了条件：0 なら', cls='ts amber')
    s.text(496, 384, '呼び出さずに 0 を返す', cls='ts amber')
    s.rich(40, 354, [('行き', 'tb'), ('：呼び出すたびに n が小さくなる', '')])
    s.rich(40, 380, [('帰り', 'tb teal'), ('：返ってきた答えに n を足して返す', '')])
    return s


def department_tree():
    """部署の木：それぞれの部署が「自分から下の合計」を返す"""
    s = Svg(720, 400, '部署の人数を、再帰で合計する',
            '本社（1人）の下に開発部（2人）と営業部（8人）があり、開発部の下に開発1課（5人）と開発2課（4人）がある。'
            '開発1課は子がないので 5、開発2課は 4 を返す。開発部は 2 + 5 + 4 で 11 を返す。営業部は子がないので 8 を返す。'
            '本社は 1 + 11 + 8 で 20 になる。')
    s.text(40, 26, 'どの部署も、「自分から下の合計」を親に返す', cls='t tb')
    w, h = 130, 52
    pos = {'本社': (350, 56, '1人'), '開発部': (200, 166, '2人'), '営業部': (500, 166, '8人'),
           '開発1課': (90, 276, '5人'), '開発2課': (310, 276, '4人')}
    edges = [('本社', '開発部', '11', -1), ('本社', '営業部', '8', 1), ('開発部', '開発1課', '5', -1), ('開発部', '開発2課', '4', 1)]
    for a, b, ret, side in edges:
        ax, ay, _ = pos[a]
        bx, by, _ = pos[b]
        # 子から親へ、答えを返す矢印
        x1, y1, x2, y2 = bx, by - 3, ax + side * 34, ay + h + 6
        s.line(x1, y1, x2, y2, cls='ln ln-teal', arrow=True, sw=2)
        s.text((x1 + x2) / 2 + side * 30, (y1 + y2) / 2, f'{ret} を返す', cls='ts teal', anchor='end' if side < 0 else 'start')
    for name, (cx, y, sub) in pos.items():
        s.box(cx - w / 2, y, w, h, name, cls='teal', sub=sub)
    s.text(430, 82, '1 + 11 + 8 = 20', cls='t tb teal')
    s.text(126, 192, '2 + 5 + 4 = 11', cls='t tb teal', anchor='end')
    s.text(580, 182, '子がないので、', cls='ts')
    s.text(580, 202, '8 をそのまま返す', cls='ts')
    s.text(390, 292, '子がないので、', cls='ts')
    s.text(390, 312, '4 をそのまま返す', cls='ts')
    s.rich(40, 374, [('子がない部署で止まる', 'tb'), ('。子に進むたびに、調べる範囲が小さくなる', '')])
    return s


def call_stack():
    """呼び出しのスタック：呼び出すと積まれ、戻ると取り除かれる"""
    s = Svg(720, 320, '呼び出しのスタック',
            'sumTo(2) を呼んだときの、呼び出しのスタックの変化。1：sumTo(2) が積まれる。2：その上に sumTo(1) が積まれる。'
            '3：さらに sumTo(0) が積まれ、一番高くなる。4：sumTo(0) が 0 を返して取り除かれ、sumTo(1) の続きに戻る。'
            '5：sumTo(1) が 1 を返して取り除かれ、sumTo(2) の続きに戻る。n は、呼び出しごとに別々に持っている。')
    s.text(40, 26, 'sumTo(2) を呼んだときの、呼び出しのスタック', cls='t tb')
    steps = [([2], '呼び出す'), ([2, 1], '呼び出す'), ([2, 1, 0], '呼び出す'), ([2, 1], '0 が返ってきた'), ([2], '1 が返ってきた')]
    w = 112
    for k, (st, label) in enumerate(steps):
        x = 40 + k * 134
        s.path(f'M{x} 66 L{x} 220 L{x + w} 220 L{x + w} 66', cls='ln ln-purple', sw=1.8)
        for j, n in enumerate(st):
            top = j == len(st) - 1
            s.box(x + 8, 170 - j * 48, w - 16, 42, f'sumTo({n})', cls='amber' if top else 'gray', sub=f'n は {n}', sw=2 if top else 1.2)
        s.text(x + w / 2, 240, f'{"①②③④⑤"[k]} {label}', cls='ts teal' if k > 2 else 'ts', anchor='middle')
    s.rich(40, 276, [('一番上', 'tb amber'), ('が、今動いている呼び出し。下の呼び出しは、上が終わるのを待っている', '')])
    s.text(40, 302, 'n は呼び出しごとに別々に持っているので、戻ってきたときに、自分の n が残っている', cls='ts')
    return s


def fib_calls():
    """fib(5) の呼び出し：同じ計算を何度もしている"""
    s = Svg(720, 410, 'fib(5) の呼び出し',
            'fib(5) は fib(4) と fib(3) を呼び、fib(4) は fib(3) と fib(2) を呼ぶ。こうして2つずつに枝分かれし、全部で15回呼び出す。'
            'fib(3) は2回、fib(2) は3回、最初から計算し直している。')
    s.text(40, 26, 'fib(5) を求めるときの呼び出し（数字は n）', cls='t tb')
    # (n, x の中心, 段, 親の番号)
    nodes = [(5, 400, 0, None),
             (4, 250, 1, 0), (3, 560, 1, 0),
             (3, 150, 2, 1), (2, 340, 2, 1), (2, 500, 2, 2), (1, 620, 2, 2),
             (2, 100, 3, 3), (1, 200, 3, 3), (1, 300, 3, 4), (0, 380, 3, 4), (1, 460, 3, 5), (0, 540, 3, 5),
             (1, 60, 4, 7), (0, 140, 4, 7)]
    w, h = 54, 34

    def y_of(level):
        return 50 + level * 62

    for n, cx, lv, parent in nodes:
        if parent is not None:
            _, px, plv, _ = nodes[parent]
            s.line(px, y_of(plv) + h, cx, y_of(lv) - 3, cls='ln', arrow=True, sw=1.2)
    for n, cx, lv, _ in nodes:
        again = n in (2, 3)
        s.box(cx - w / 2, y_of(lv), w, h, str(n), cls='coral' if again else 'gray', dashed=again, bold=again, sw=1.5 if again else 1.2)
    s.rich(40, 360, [('n が 3 の計算は2回、2 の計算は3回', 'tb coral'), ('  →  同じ計算を、最初からやり直している', '')])
    s.text(40, 388, '全部で15回。n を1増やすごとに、呼び出しは約1.6倍になる', cls='ts')
    return s


def tostring_cycle():
    """注文と明細が互いを指し、どちらの toString も相手の toString を呼ぶ"""
    s = Svg(720, 390, '互いに参照し合うエンティティの toString',
            '上：注文 A001 は明細のリストを持ち、明細 P001 は注文を持つ。注文の toString は明細の toString を呼び、明細の toString は注文の toString を呼ぶので、終わらず StackOverflowError になる。'
            '下：明細の toString では、注文の toString を呼ばず、注文番号だけを出す。そこで止まる。')

    def pair(y, bad):
        cls = 'coral' if bad else 'teal'
        s.box(70, y, 190, 56, '注文 A001', cls=cls, sub='明細のリストを持つ', dashed=bad, sw=1.5 if bad else 1.2)
        s.box(460, y, 190, 56, '明細 P001', cls=cls, sub='注文を持つ', dashed=bad, sw=1.5 if bad else 1.2)
        s.line(266, y + 14, 454, y + 14, cls='ln ln-coral' if bad else 'ln', arrow=True, sw=2 if bad else 1.5)
        s.text(360, y - 2, '明細の toString を呼ぶ', cls='ts', anchor='middle')
        if bad:
            s.line(454, y + 42, 266, y + 42, cls='ln ln-coral', arrow=True, sw=2)
            s.text(360, y + 60, '注文の toString を呼ぶ', cls='ts', anchor='middle')

    s.text(40, 26, '自動生成のまま：すべてのフィールドを出す', cls='t tb')
    pair(62, True)
    s.rich(40, 158, [('終わらない', 'tb coral'), ('  →  ログに出しただけで StackOverflowError', '')])
    s.text(40, 216, '明細のほうは、注文番号だけを出す', cls='t tb')
    pair(252, False)
    s.text(360, 312, '注文の toString は呼ばない', cls='ts teal', anchor='middle')
    s.rich(40, 358, [('明細で止まる', 'tb teal'), ('  →  終了条件のある再帰と同じ形になった', '')])
    return s


def summary():
    """Day5 のまとめ図"""
    s = Svg(720, 400, 'Day5 のまとめ',
            '4つのまとめ。1：再帰の基本。終了条件があり、呼び出すたびに問題が小さくなる。小さい問題の答えを使って、自分の答えを作る。'
            '2：使いどころ。部署やカテゴリのような入れ子のデータ。n 件を1回ずつたどるなら O(n)。まっすぐな繰り返しは、ループで書く。'
            '3：落とし穴。止まらない再帰、深すぎる再帰、循環したデータは StackOverflowError になる。互いを指すエンティティの toString も同じ。'
            '4：同じ計算の繰り返し。同じ計算を何度もやり直す再帰は、呼び出しが爆発的に増える。結果を Map に覚えておけば、fib は O(n)。')
    cards = [
        (20, 20, 'purple', False, '① 再帰の基本',
         [('終了条件', '呼び出さずに返す'), ('呼び出すたびに', '問題が小さくなる'), ('自分の答え', '小さい答えから作る')], '呼び出しは、スタックに積まれる'),
        (370, 20, 'teal', False, '② 使いどころ',
         [('部署・カテゴリの入れ子', '再帰'), ('n 件を1回ずつたどる', 'O(n)'), ('まっすぐな繰り返し', 'ループ')], 'Day 8 の木も、同じ形でたどる'),
        (20, 210, 'coral', True, '③ StackOverflowError',
         [('終了条件に着かない', '止まらない'), ('件数の分だけ深くなる', '深すぎる'), ('データが循環している', '止まらない')],
         '互いを指す toString にも注意'),
        (370, 210, 'coral', True, '④ 同じ計算の繰り返し',
         [('何度もやり直す', '爆発的に増える'), ('結果を Map に覚える', 'fib は O(n)')], '求める前に、覚えていないか調べる'),
    ]
    for x, y, ramp, dashed, title, rows, foot in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 26, title, cls=f't tb {ramp}')
        for i, (a, b) in enumerate(rows):
            yy = y + 60 + i * 28
            s.text(x + 24, yy, a, cls=f't {ramp}')
            s.text(x + 312, yy, b, cls=f't tb {ramp}', anchor='end')
        if ramp == 'coral':
            s.text(x + 24, y + 148, '→ ' + foot, cls=f't tb {ramp}')
        else:
            s.text(x + 24, y + 148, foot, cls=f'ts {ramp}')
    return s


FIGURES = {
    'sum-chain': sum_chain,
    'department-tree': department_tree,
    'call-stack': call_stack,
    'fib-calls': fib_calls,
    'tostring-cycle': tostring_cycle,
    'summary': summary,
}
