"""Day6（依頼を作業に分け、見積もり、目的に照らして報告する）の図を作る。出力先: assets/figures/day6/"""
from parts import W, points
from svgkit import Svg


def plan():
    """もっと知りたい人へ：結果で変わる、2通りの予定。1段が1日"""
    s = Svg(W, 396, '2通りの予定',
            '左：見分けられるとき。火曜の午後に調べる。水曜と木曜に作る。金曜にレビューをして検証環境に入れる。月曜に経理部が確かめる。火曜に本番に入れる。水曜の朝から使える見込み。'
            '右：見分けられないとき。火曜の午後に調べる。水曜・木曜・金曜・月曜に作る。火曜にレビューをして検証環境に入れる。経理部が確かめる時間がなく、水曜の朝に間に合わない。')
    s.text(126, 12, '見分けられるとき', cls='t tb', anchor='middle')
    s.text(308, 12, '見分けられないとき', cls='t tb', anchor='middle')
    days = ['火', '水', '木', '金', '月', '火', '水']
    top, gap = 28, 52
    for k, d in enumerate(days):
        y = top + k * gap
        s.text(18, y + 22, d, cls='t tb', anchor='middle')
        if k:
            s.line(4, y - 4, 396, y - 4, cls='grid', sw=1)

    def put(x, k, n, label, sub=None, cls='gray', dashed=False):
        s.box(x, top + k * gap, 172, n * gap - 8, label, cls=cls, sub=sub, dashed=dashed, rx=2)
    for x in (40, 222):
        put(x, 0, 1, '調べる', '13時〜17時')
    put(40, 1, 2, '作って、自分で試す', '2日')
    put(40, 3, 1, 'レビュー・検証環境')
    put(40, 4, 1, '経理部が確かめる', '午前')
    put(40, 5, 1, '本番に入れる', '夕方')
    put(40, 6, 1, '朝から使える見込み', cls='teal')
    put(222, 1, 4, '作って、自分で試す', '4日')
    put(222, 5, 1, 'レビュー・検証環境')
    put(222, 6, 1, '朝に間に合わない', '経理部の確認がまだ', cls='coral', dashed=True)
    return s


def summary():
    s = Svg(W, 206, 'Day 6 のまとめ：見通しが変わりそうなときに、伝えること',
            '1、期日への影響から書く。相手が次に決めることに合わせる。'
            '2、どのくらいかを、数字で書く。「半分」「大幅に」では伝わらない。'
            '3、次の報告と、決まらないときにすること。相手の返事がいつ来るかは、約束しない。')
    points(s, [('1  期日への影響から書く', '相手が次に決めることに合わせる'),
               ('2  どのくらいかを、数字で書く', '「半分」「大幅に」では伝わらない'),
               ('3  次の報告と、決まらないときにすること', '相手の返事がいつ来るかは、約束しない')])
    return s


FIGURES = {'plan': plan, 'summary': summary}
