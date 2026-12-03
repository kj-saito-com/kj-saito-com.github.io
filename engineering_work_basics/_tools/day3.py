"""Day3（図にして、相手の図と比べる）の図を作る。出力先: assets/figures/day3/"""
from svgkit import Svg

W = 400   # 図の幅（スマートフォンでも文字が読める幅）


def _person(s, x, y, w, label, sub=None, h=46):
    """人・役割：角の丸い箱"""
    s.box(x, y, w, h, label, cls='purple', sub=sub, rx=h / 2)


def _thing(s, x, y, w, label, sub=None, h=46):
    """もの：四角い箱"""
    s.box(x, y, w, h, label, cls='teal', sub=sub, rx=2)


def _step(s, x, y, w, label, h=44):
    """すること（流れ図の1手）：四角い箱。誰がするかは、置く段で表す（_lanes）"""
    s.box(x, y, w, h, label, cls='gray', rx=2)


# ---- 2節：通知メールは、経理部にも届くか ----
def _notify(s):
    _thing(s, 10, 44, 130, '通知メール', '備品の申請', h=52)
    _person(s, 290, 8, 100, '上長', h=44)
    _person(s, 290, 92, 100, '経理部', h=44)
    s.line(142, 60, 286, 32, arrow=True)
    s.text(206, 32, '届く', anchor='middle')


def notify_before():
    s = Svg(W, 146, '確かめる前の図',
            '備品申請の通知メールから上長へ、「届く」の矢印。通知メールから経理部へは、点線の矢印と「？ 未確認」。')
    _notify(s)
    s.line(142, 82, 286, 112, cls='ln ln-coral', arrow=True, dashed=True)
    s.text(200, 120, '？ 未確認', cls='t tb coral', anchor='middle')
    return s


def notify_after():
    s = Svg(W, 146, '確かめた後の図',
            '備品申請の通知メールから上長へ、「届く」の矢印。通知メールから経理部への線は途中で止まり、「× 届かない」と書いてある。')
    _notify(s)
    s.line(142, 82, 262, 107)
    s.line(262, 100, 276, 118, sw=2.4)
    s.line(276, 100, 262, 118, sw=2.4)
    s.text(196, 122, '× 届かない', cls='t tb', anchor='middle')
    return s


# ---- 3節：過去の申請も見られるように ----
def template():
    """手が止まった人に渡す枠"""
    s = Svg(W, 74, '図の枠',
            '「画面を開く人？」と書いた角の丸い箱から、「並んでいる申請？」と書いた四角い箱へ、「見る」の矢印。')
    s.box(10, 14, 140, 46, '画面を開く人？', cls='coral', dashed=True, rx=23)
    s.line(152, 37, 222, 37, arrow=True)
    s.text(187, 23, '見る', cls='ts', anchor='middle')
    s.box(226, 14, 164, 46, '並んでいる申請？', cls='coral', dashed=True, rx=2)
    return s


def _screen(s, y, who, role, rows):
    """人が、申請一覧の画面を見ている図。rows は画面に並ぶ申請"""
    h = 38 + 24 * len(rows)
    _person(s, 10, y + h / 2 - 25, 126, who, role, h=50)
    s.line(138, y + h / 2, 200, y + h / 2, arrow=True)
    s.text(169, y + h / 2 - 14, '見る', cls='ts', anchor='middle')
    s.rect(204, y, 186, h, cls='teal', rx=2)
    s.text(216, y + 17, '申請一覧', cls='t tb teal')
    for k, row in enumerate(rows):
        s.text(216, y + 42 + 24 * k, row, cls='ts teal')


def two_readings():
    s = Svg(W, 282, '先輩が描いた2枚の図',
            '図A：申請した本人の佐藤さんが、申請一覧を見る。並んでいるのは、先月の佐藤さんの交通費と、先月の佐藤さんの文房具。'
            '図B：営業部の担当者の田中さんが、申請一覧を見る。並んでいるのは、先月の佐藤さんの交通費、先月の佐藤さんの文房具、'
            '先月の鈴木さんの宿泊費。佐藤さんと鈴木さんは、営業部の人。')
    s.text(10, 16, '図A', cls='t tb')
    _screen(s, 32, '佐藤さん', '申請した本人', ['先月　佐藤　交通費', '先月　佐藤　文房具'])
    s.line(10, 136, 390, 136, cls='grid', sw=1)
    s.text(10, 154, '図B', cls='t tb')
    _screen(s, 164, '田中さん', '営業部の担当者', ['先月　佐藤　交通費', '先月　佐藤　文房具', '先月　鈴木　宿泊費'])
    return s


def redrawn():
    s = Svg(W, 152, '直した図の例',
            '部署の担当者から、自分の部署の先月の申請へ、「見る」の矢印。'
            '部署の担当者から、自分の部署のそれより前の申請へは、点線の矢印と「？ 未確認」。')
    _person(s, 10, 12, 124, '部署の担当者')
    s.line(136, 35, 198, 35, arrow=True)
    s.text(167, 21, '見る', cls='ts', anchor='middle')
    _thing(s, 202, 10, 188, '先月の申請', '自分の部署の分だけ', h=50)
    s.path('M72 60 V117 H198', cls='ln ln-coral', arrow=True, dashed=True)
    s.text(135, 101, '？ 未確認', cls='t tb coral', anchor='middle')
    _thing(s, 202, 92, 188, 'それより前の申請', '自分の部署の分だけ', h=50)
    return s


# ---- 4節・5節：経理で差し戻した分は、すぐ戻るか ----
def _lanes(s, ys, borders):
    """横の段＝誰がするか。同じ人がすることは、同じ段に並べる。ys は各段の箱の上端、borders は段の境目"""
    for y in borders:
        s.line(4, y, 396, y, cls='grid', sw=1)
    for y, who in zip(ys, ('申請者', '上長', '経理部')):
        s.text(32, y + 22, who, cls='t tb purple', anchor='middle')


def _normal(s, ys):
    """差し戻しのない、通常の申請"""
    _step(s, 66, ys[0], 130, '申請を出す')
    s.line(131, ys[0] + 46, 131, ys[1] - 2, arrow=True)
    _step(s, 66, ys[1], 130, '承認する')
    s.line(131, ys[1] + 46, 131, ys[2] - 2, arrow=True)
    _step(s, 66, ys[2], 130, '内容を確認する')
    s.line(198, ys[2] + 22, 258, ys[2] + 22, arrow=True)
    _step(s, 260, ys[2], 130, '完了にする')


def flow_sample():
    """流れ図の見本：差し戻しのない、通常の申請（4節の答えになる、差し戻したあとは描かない）"""
    s = Svg(W, 232, '流れ図の見本：経費の申請が、差し戻されずに完了するまで',
            '横の段は、上から申請者、上長、経理部。申請者が申請を出す。上長が承認する。経理部が内容を確認する。経理部が完了にする。')
    ys = (14, 94, 174)
    _lanes(s, ys, (76, 156))
    _normal(s, ys)
    return s


def _send_back(s):
    """見本の流れに、経理部の差し戻しと、申請者が直して出し直す箱を足す（出し直した先は描かない）"""
    ys = (12, 132, 274)
    _lanes(s, ys, (76, 224))
    _normal(s, ys)
    s.text(228, 262, '問題がない', cls='ts', anchor='middle')
    _step(s, 260, ys[0], 130, '直して、出し直す')
    s.path('M185 272 V238 H374 V58', arrow=True)
    s.text(334, 254, '差し戻す', cls='ts', anchor='middle')


def first_flow():
    s = Svg(W, 332, '確かめる前の図の例',
            '横の段は、上から申請者、上長、経理部。申請者が申請を出す。上長が承認する。経理部が内容を確認する。'
            '問題がなければ、経理部が完了にする。経理部が差し戻すと、申請者が直して出し直す。'
            'そのあとは未確認で、点線の矢印が2本ある。1本は上長の承認へ向かい、推測。もう1本は経理部の確認へ向かい、経理の担当者の想定。')
    _send_back(s)
    s.path('M290 58 V154 H198', cls='ln ln-coral', arrow=True, dashed=True)
    s.text(240, 118, '？ 未確認', cls='t tb coral', anchor='middle')
    s.text(240, 138, '推測', cls='ts', anchor='middle')
    s.path('M332 58 V212 H160 V272', cls='ln ln-coral', arrow=True, dashed=True)
    s.text(264, 176, '？ 未確認', cls='t tb coral', anchor='middle')
    s.text(264, 196, '経理の想定', cls='ts', anchor='middle')
    return s


def fixed_flow():
    s = Svg(W, 332, '確かめた後の図の例',
            '横の段は、上から申請者、上長、経理部。申請者が申請を出す。上長が承認する。経理部が内容を確認する。'
            '問題がなければ、経理部が完了にする。経理部が差し戻すと、申請者が直して出し直し、上長の承認に戻る。')
    _send_back(s)
    s.path('M290 58 V154 H198', arrow=True)
    s.text(284, 176, 'もう一度、上長に届く', cls='t tb', anchor='middle')
    return s


def summary():
    """まとめ：考え方だけを描く（題材の答えは描かない）"""
    s = Svg(W, 288, 'Day 3 のまとめ：図の3つの使い方',
            '1、自分の理解を整理する。分かっていることと、未確認を分ける。'
            '2、相手との違いを見つける。図を並べて、違うところを聞く。'
            '3、相手が判断できるようにする。相手の問いに答える範囲だけを描く。'
            'どの使い方でも、未確認のところは、確かめてから描き直す。')
    rows = [('1  自分の理解を整理する', '分かっていることと「？ 未確認」を分ける'),
            ('2  相手との違いを見つける', '図を並べて、違うところを聞く'),
            ('3  相手が判断できるようにする', '相手の問いに答える範囲だけを描く')]
    for k, (head, sub) in enumerate(rows):
        s.box(10, 8 + k * 68, 380, 54, head, cls='gray', sub=sub, rx=2)
    s.box(10, 226, 380, 54, 'どの使い方でも', cls='coral', sub='「？ 未確認」は、確かめてから描き直す', dashed=True, rx=2)
    return s


FIGURES = {
    'notify-before': notify_before, 'notify-after': notify_after,
    'template': template, 'two-readings': two_readings, 'redrawn': redrawn,
    'flow-sample': flow_sample, 'first-flow': first_flow, 'fixed-flow': fixed_flow, 'summary': summary,
}
