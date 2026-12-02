"""Day3（スタック・キュー・両端キュー）の図を作る。出力先: assets/figures/day3/"""
from svgkit import Svg


def stack():
    """スタック：最後に入れたものから出す（LIFO）"""
    s = Svg(720, 330, 'スタック：最後に入れたものから出す',
            'スタックは、皿を積み重ねるように要素を上に積み、取り出すときも一番上から取る。'
            'A, B, C の順に push すると、pop では C, B, A の順に出てくる。'
            '出し入れはいつも一番上（片方の端）だけ。push はならして O(1)（配列を大きくするときがあるため）、pop は O(1)。')
    bx, bw, bh = 120, 150, 44
    s.text(40, 26, 'push で上に積み、pop で上から取る', cls='t tb')
    # 容器
    s.path(f'M{bx - 10} 70 L{bx - 10} 270 L{bx + bw + 10} 270 L{bx + bw + 10} 70', cls='ln ln-purple', sw=2)
    for i, v in enumerate(['A（最初に入れた）', 'B', 'C（最後に入れた）']):
        y = 216 - i * (bh + 6)
        s.box(bx, y, bw, bh, v, cls='amber' if i == 2 else 'teal', bold=(i == 2), sw=2 if i == 2 else 1.2)
    s.text(bx + bw / 2, 294, 'スタック（積み重ね）', cls='ts purple', anchor='middle')
    # push / pop の矢印
    s.path(f'M{bx + bw + 60} 70 Q{bx + bw + 40} 100 {bx + bw + 16} 126', cls='ln ln-teal', arrow=True, sw=2)
    s.text(bx + bw + 64, 66, 'push(x)：上に積む', cls='t teal')
    s.path(f'M{bx + bw + 16} 140 Q{bx + bw + 60} 150 {bx + bw + 76} 112', cls='ln ln-coral', arrow=True, sw=2)
    s.text(bx + bw + 84, 112, 'pop()：上から取る', cls='t coral')
    s.text(430, 190, '出てくる順：C → B → A', cls='t tb')
    s.text(430, 216, '最後に入れたものが最初に出る', cls='ts')
    s.text(430, 236, '（LIFO：Last In, First Out）', cls='ts')
    return s


def queue():
    """キュー：最初に入れたものから出す（FIFO）"""
    s = Svg(720, 250, 'キュー：最初に入れたものから出す',
            'キューは、レジの行列のように、後ろに並び、前から順に出ていく。'
            'A, B, C の順に offer すると、poll では A, B, C の順に出てくる。'
            '前から出して後ろに入れるので、両方の端を使う。')
    s.text(40, 26, 'offer で後ろに並び、poll で前から出る', cls='t tb')
    x0, bw = 170, 110
    s.rect(x0 - 10, 70, 3 * (bw + 10) + 10, 64, cls='purple', rx=8)
    for i, v in enumerate(['A', 'B', 'C']):
        s.box(x0 + i * (bw + 10), 80, bw, 44, v + ('（最初）' if i == 0 else '（最後）' if i == 2 else ''),
              cls='amber' if i == 0 else 'teal', bold=(i == 0), sw=2 if i == 0 else 1.2)
    s.line(x0 - 16, 102, 60, 102, cls='ln ln-coral', arrow=True, sw=2)
    s.text(40, 150, 'poll()：前から出る', cls='t coral')
    ex = x0 + 3 * (bw + 10)
    s.line(ex + 110, 102, ex + 6, 102, cls='ln ln-teal', arrow=True, sw=2)
    s.text(ex - 10, 150, 'offer(x)：後ろに並ぶ', cls='t teal')
    s.text(40, 200, '出てくる順：A → B → C', cls='t tb')
    s.text(40, 224, '最初に入れたものが最初に出る（FIFO：First In, First Out）', cls='ts')
    return s


def queue_cost():
    """ArrayList の remove(0) は全部ずらす。ArrayDeque は先頭の位置を進めるだけ"""
    s = Svg(720, 350, 'キューの先頭を取り出すとき',
            '上：ArrayList の remove(0) で先頭の A を取り出すと、残りの B から E を全部1つずつ前にずらす（O(n)）。'
            '下：ArrayDeque の poll() は、要素を動かさず、先頭を指す位置 head を1つ進めるだけ（O(1)）。')
    cw, x0 = 64, 60

    s.text(40, 24, 'ArrayList の remove(0)：残りを全部前にずらす', cls='t tb')
    s.rect(x0 - 8, 44, 7 * cw + 16, 60, cls='purple', rx=8)
    for i, v in enumerate('BCDE'):
        s.box(x0 + i * cw + 4, 52, cw - 8, 44, v, cls='coral', dashed=True, sw=1.5)
    s.text(x0 + 7 * cw + 30, 66, 'B〜E を1つずつ前へ', cls='ts')
    s.text(x0 + 7 * cw + 30, 86, '残りの件数だけ動かす', cls='ts')
    s.rich(40, 130, [('1回の取り出しで O(n)', 'tb coral'), ('  →  n 件全部取り出すと ', ''), ('O(n²)', 'tb coral')])

    s.text(40, 184, 'ArrayDeque の poll()：先頭の位置（head）を1つ進めるだけ', cls='t tb')
    s.rect(x0 - 8, 204, 7 * cw + 16, 60, cls='purple', rx=8)
    for i, v in enumerate(['', 'B', 'C', 'D', 'E', '', '']):
        if v:
            s.box(x0 + i * cw + 4, 212, cw - 8, 44, v, cls='teal')
        else:
            s.box(x0 + i * cw + 4, 212, cw - 8, 44, '', cls='gray', dashed=True, bold=False)
    hx = x0 + 1 * cw + cw / 2
    s.line(hx, 296, hx, 272, cls='ln ln-amber', arrow=True, sw=2)
    s.text(hx + 10, 296, 'head（A を取ったので B へ進んだ）', cls='ts amber')
    s.text(x0 + 7 * cw + 30, 226, '要素は動かさない', cls='ts')
    s.rich(40, 332, [('1回の取り出しで O(1)', 'tb teal'), ('  →  n 件全部取り出しても ', ''), ('O(n)', 'tb teal')])
    return s


def ring_buffer():
    """ArrayDeque は配列を輪のように使う"""
    s = Svg(720, 370, 'ArrayDeque は配列を輪のように使う',
            '長さ8の配列に、添字5から順に A, B, C, D, E が入っている。'
            '添字7の次は添字0に戻るので、D は添字0、E は添字1に入る。'
            'head は先頭（添字5）、tail は次に入れる場所（添字2）を指す。'
            '後ろに足すときは tail に入れて tail を進め、前から出すときは head から取って head を進める。'
            '端まで来たら0に戻る。配列がいっぱいになったら、大きい配列を作って並べ直す。')
    cw, x0, y = 72, 70, 90
    vals = {5: 'A', 6: 'B', 7: 'C', 0: 'D', 1: 'E'}
    s.text(40, 26, '長さ8の配列を、端と端がつながった輪として使う', cls='t tb')
    s.rect(x0 - 8, y - 8, 8 * cw + 16, 60, cls='purple', rx=8)
    for i in range(8):
        v = vals.get(i, '')
        if v:
            cls = 'amber' if i == 5 else 'teal'
            s.box(x0 + i * cw + 4, y, cw - 8, 44, v, cls=cls, sw=2 if i == 5 else 1.2)
        else:
            s.box(x0 + i * cw + 4, y, cw - 8, 44, '', cls='gray', dashed=True, bold=False)
        s.text(x0 + i * cw + cw / 2, y - 22, str(i), cls='ts mono', anchor='middle')
    s.text(x0 - 20, y - 22, '添字', cls='ts', anchor='end')
    # 添字7 → 0 に戻る矢印（下を通る）
    x7 = x0 + 7 * cw + cw / 2
    xz = x0 + cw / 2
    s.path(f'M{x7} {y + 54} Q{x7} {y + 150} {(x7 + xz) / 2} {y + 150} Q{xz} {y + 150} {xz} {y + 58}',
           cls='ln ln-coral', arrow=True, sw=1.8, dashed=True)
    s.text((x7 + xz) / 2, y + 168, '添字7 の次は 添字0 に戻る', cls='ts coral', anchor='middle')
    # head と tail
    hx = x0 + 5 * cw + cw / 2
    tx = x0 + 2 * cw + cw / 2
    s.line(hx, y + 82, hx, y + 60, cls='ln ln-amber', arrow=True, sw=2)
    s.text(hx, y + 96, 'head（先頭）', cls='ts amber', anchor='middle')
    s.line(tx, y + 82, tx, y + 60, cls='ln ln-teal', arrow=True, sw=2)
    s.text(tx, y + 96, 'tail（次に入れる場所）', cls='ts teal', anchor='middle')
    s.rich(40, 300, [('後ろに足す', 'tb'), ('：tail に入れて tail を1つ進める　', ''), ('前から出す', 'tb'), ('：head から取って head を1つ進める', '')])
    s.rich(40, 330, [('どちらも要素を動かさないので ', ''), ('O(1)', 'tb teal'), ('。いっぱいになったら大きい配列に並べ直す（ならして ', ''), ('O(1)', 'tb teal'), ('）', '')])
    return s


def brackets():
    """括弧のチェック：開き括弧を積み、閉じ括弧で一番上と比べる"""
    s = Svg(720, 330, 'スタックで括弧の対応を調べる',
            '「( [ ] )」を左から読む。( を積む、[ を積む。] が来たら一番上の [ と対になるので取り出す。'
            ') が来たら一番上の ( と対になるので取り出す。最後にスタックが空なら正しい。'
            '「( [ ) ]」では、) が来たとき一番上は [ なので、対にならず false。')
    s.text(40, 26, '「( [ ] )」を左から1文字ずつ読む', cls='t tb')
    steps = [('(', ['(']), ('[', ['(', '[']), (']', ['(']), (')', [])]
    for k, (ch, st) in enumerate(steps):
        x = 60 + k * 160
        s.box(x + 30, 50, 60, 36, ch, cls='amber', mono=True, sw=2)
        s.text(x + 60, 104, ['積む', '積む', '[ と対 → 取る', '( と対 → 取る'][k], cls='ts', anchor='middle')
        s.path(f'M{x} 130 L{x} 240 L{x + 120} 240 L{x + 120} 130', cls='ln ln-purple', sw=1.5)
        for j, v in enumerate(st):
            s.box(x + 20, 198 - j * 40, 80, 34, v, cls='teal', mono=True)
        if not st:
            s.text(x + 60, 210, '空', cls='ts', anchor='middle')
    s.rich(40, 280, [('最後にスタックが空', 'tb teal'), ('  →  正しく対応している（true）', '')])
    s.rich(40, 310, [('「( [ ) ]」なら', 'tb'), ('、) が来たとき一番上は [ なので対にならない  →  ', ''), ('false', 'tb coral')])
    return s


def undo_copy():
    """Undo の履歴：そのまま積むと履歴も変わる。複製を積めば残る"""
    s = Svg(720, 420, 'Undo の履歴には、複製を積む',
            '上：そのまま積むと、スタックの中の参照と変数 order が、同じ1つの注文を指す。'
            'order の金額を 900 に書き換えると、履歴から見ても 900 になり、1000 に戻せない。'
            '下：複製を積むと、スタックの中の参照は複製した注文を指し、変数 order は元の注文を指す。'
            'order の金額を 900 に書き換えても、履歴の複製は 1000 のまま残る。')

    def stack_and_var(y, var_y):
        s.rect(40, y, 150, 84, cls='purple', rx=10)
        s.text(115, y + 20, 'history（履歴）', cls='ts purple', anchor='middle')
        s.box(60, y + 36, 110, 36, '参照', cls='gray', bold=False)
        s.box(570, var_y, 110, 36, 'order', cls='gray', mono=True, bold=False)

    s.text(40, 24, 'そのまま積む：history.push(order)', cls='t tb')
    stack_and_var(46, 82)
    s.box(280, 72, 200, 56, '注文 A001', cls='coral', sub='金額 1000 → 900', dashed=True, sw=1.5)
    s.line(170, 100, 274, 100, cls='ln', arrow=True)
    s.line(570, 100, 486, 100, cls='ln', arrow=True)
    s.rich(40, 154, [('履歴から見ても 900', 'tb coral'), ('  →  書き換える前に戻せない', '')])

    s.text(40, 208, '複製を積む：同じ値の新しい注文を作って push する', cls='t tb')
    stack_and_var(230, 334)
    s.box(280, 256, 200, 56, '注文 A001（複製）', cls='teal', sub='金額 1000 のまま')
    s.box(280, 324, 200, 56, '注文 A001', cls='teal', sub='金額 1000 → 900')
    s.line(170, 284, 274, 284, cls='ln', arrow=True)
    s.line(570, 352, 486, 352, cls='ln', arrow=True)
    s.rich(40, 404, [('履歴には 1000 が残る', 'tb teal'), ('  →  書き換える前に戻せる', '')])
    return s


def summary():
    """Day3 のまとめ図"""
    s = Svg(720, 400, 'Day3 のまとめ',
            '4つのまとめ。1：スタックは最後に入れたものから出す（LIFO）。push はならして O(1)、pop と peek は O(1)。括弧のチェック、元に戻す（Undo）などに使う。'
            '2：キューは最初に入れたものから出す（FIFO）。offer はならして O(1)、poll と peek は O(1)。順番待ちの処理などに使う。'
            '3：落とし穴。ArrayList の remove(0) でキューを作ると1回 O(n)、全部で O(n²)。Stack クラスは使わない。'
            '4：Java では、スタックもキューも ArrayDeque。配列を輪のように使うので、両端から取り出すのは O(1)、足すのはならして O(1)。null は入れられない。')
    cards = [
        (20, 20, 'purple', False, '① スタック（LIFO）',
         [('push', 'ならして O(1)'), ('pop・peek', 'O(1)'), ('使う場面', '括弧・Undo')], 'Java では Deque<E>'),
        (370, 20, 'purple', False, '② キュー（FIFO）',
         [('offer', 'ならして O(1)'), ('poll・peek', 'O(1)'), ('使う場面', '順番待ち')], 'Java では Queue<E>'),
        (20, 210, 'coral', True, '③ 落とし穴',
         [('ArrayList の remove(0)', '1回 O(n)'), ('それでキューを作る', '全部で O(n²)'), ('Stack クラス', '使わない')],
         'ArrayDeque に替える'),
        (370, 210, 'teal', False, '④ Java では ArrayDeque',
         [('スタックにもキューにも', 'ArrayDeque'), ('両端から取り出す', 'O(1)'), ('両端に足す', 'ならして O(1)')], 'null は入れられない'),
    ]
    for x, y, ramp, dashed, title, rows, foot in cards:
        s.rect(x, y, 330, 170, cls=ramp, rx=10, dashed=dashed, sw=1.5)
        s.text(x + 18, y + 26, title, cls=f't tb {ramp}')
        for i, (a, b) in enumerate(rows):
            yy = y + 60 + i * 28
            s.text(x + 24, yy, a, cls=f't {ramp}')
            s.text(x + 312, yy, b, cls=f't tb {ramp}', anchor='end')
        if foot:
            if ramp == 'coral':
                s.text(x + 24, y + 148, '→ ' + foot, cls=f't tb {ramp}')
            else:
                s.text(x + 24, y + 148, foot, cls=f'ts {ramp}')
    return s


FIGURES = {
    'stack': stack,
    'queue': queue,
    'queue-cost': queue_cost,
    'ring-buffer': ring_buffer,
    'brackets': brackets,
    'undo-copy': undo_copy,
    'summary': summary,
}
