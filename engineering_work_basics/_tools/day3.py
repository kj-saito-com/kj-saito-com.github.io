"""Day3（図にして、相手の図と比べる）の図を作る。出力先: assets/figures/day3/"""
from svgkit import Svg

W = 400   # 図の幅（スマートフォンでも文字が読める幅）


def _person(s, x, y, w, label, sub=None, h=46):
    """人・役割：角の丸い箱"""
    s.box(x, y, w, h, label, cls='purple', sub=sub, rx=h / 2)


def _thing(s, x, y, w, label, sub=None, h=46):
    """もの：四角い箱"""
    s.box(x, y, w, h, label, cls='teal', sub=sub, rx=2)


def _step(s, x, y, w, label, who=None, h=48):
    """すること（流れ図の1手）：四角い箱。下の行に、誰がするかを書く"""
    s.box(x, y, w, h, label, cls='gray', sub=who, rx=2)


def _differ(s, x, y, w, h, r):
    """比べて違うところ：外側に太い枠を付ける（中の箱の色と形は残す）"""
    s.rect(x - 5, y - 5, w + 10, h + 10, cls='amber', rx=r, sw=3)


def legend():
    """箱・線・色の意味"""
    s = Svg(W, 334, '図の箱と線の読み方',
            '人・役割は紫で、角の丸い箱。ものは緑で、四角い箱。すること（流れ図の1手）は灰色の四角い箱で、誰がするかも書く。'
            '関係・順序は矢印で、関係図では動詞を書く。未確認はオレンジの点線と「？」。比べて違うところは琥珀色の太い枠と「違う」の文字。')
    y = 10
    _person(s, 14, y, 130, '申請者', h=40)
    s.text(164, y + 20, '人・役割：角の丸い箱')
    y += 54
    _thing(s, 14, y, 130, '申請', h=40)
    s.text(164, y + 20, 'もの：四角い箱')
    y += 54
    _step(s, 14, y, 130, '申請を出す', '申請者', h=44)
    s.text(164, y + 13, 'すること：四角い箱')
    s.text(164, y + 34, '誰がするかも書く', cls='ts')
    y += 60
    s.text(79, y + 8, '出す', cls='ts', anchor='middle')
    s.line(18, y + 24, 140, y + 24, arrow=True)
    s.text(164, y + 10, '関係・順序：矢印')
    s.text(164, y + 31, '関係図では、動詞を書く', cls='ts')
    y += 54
    s.box(14, y, 130, 40, '上長？', cls='coral', dashed=True, rx=20)
    s.text(164, y + 20, '未確認：点線と「？」')
    y += 58
    _differ(s, 19, y, 120, 34, 6)
    _thing(s, 19, y, 120, '申請', h=34)
    s.text(164, y + 8, '比べて違うところ：')
    s.text(164, y + 29, '太い枠と「違う」の文字')
    return s


def demo_relation():
    """実演の関係図：お知らせは誰に届くか"""
    s = Svg(W, 140, '関係図：備品の申請のお知らせは、誰に届くか',
            '申請者から備品の申請へ、「出す」の矢印。備品の申請から上長へ、「知らせる」の矢印。経理部の担当者へは矢印がない。')
    _person(s, 8, 14, 84, '申請者')
    s.line(94, 37, 140, 37, arrow=True)
    s.text(117, 23, '出す', cls='ts', anchor='middle')
    _thing(s, 144, 14, 104, '備品の申請')
    s.line(250, 37, 312, 37, arrow=True)
    s.text(281, 23, '知らせる', cls='ts', anchor='middle')
    _person(s, 316, 14, 76, '上長')
    _person(s, 252, 84, 140, '経理部の担当者')
    s.text(242, 107, '矢印がない＝知らせは届かない', cls='ts', anchor='end')
    return s


def demo_flow():
    """実演の流れ図：上長が申請を開くまで"""
    s = Svg(W, 262, '流れ図：上長が、お知らせのメールから申請を開くまで',
            '1手目は、上長がメールのリンクを押す。ログインしていれば、そのまま、上長が申請の詳細を見る。'
            'ログインしていなければ、上長がログインしてから、申請の詳細を見る。')
    _step(s, 30, 10, 340, 'メールのリンクを押す', '上長')
    s.line(80, 60, 80, 202, arrow=True)
    s.text(90, 130, 'ログインしている', cls='ts')
    s.line(310, 60, 310, 104, arrow=True)
    s.text(300, 81, 'ログインしていない', cls='ts', anchor='end')
    _step(s, 250, 106, 120, 'ログインする', '上長')
    s.line(310, 156, 310, 202, arrow=True)
    _step(s, 30, 204, 340, '申請の詳細を見る', '上長')
    return s


def _views(s, differ=False):
    """新人の図と、経理部の担当者の図を上下に並べる"""
    rows = [(16, '新人の図', '申請者本人', '自分の申請'),
            (134 if differ else 116, '経理部の担当者の図', '部署の担当者', '自部署の申請')]
    for y, name, who, what in rows:
        s.text(12, y, name, cls='t tb')
        if differ:
            _differ(s, 15, y + 22, 126, 46, 28)
            _differ(s, 247, y + 22, 136, 46, 6)
        _person(s, 15, y + 22, 126, who)
        s.line(150 if differ else 144, y + 45, 238 if differ else 243, y + 45, arrow=True)
        s.text(194, y + 31, '見られる', cls='ts', anchor='middle')
        _thing(s, 247, y + 22, 136, what)


def two_views():
    s = Svg(W, 196, '二人が思い浮かべていた図',
            '新人の図：申請者本人から、自分の申請へ、「見られる」の矢印。'
            '経理部の担当者の図：部署の担当者から、自部署の申請へ、「見られる」の矢印。')
    _views(s)
    return s


def two_views_differ():
    s = Svg(W, 216, '二人の図の、違うところ',
            '2つの図で、人の箱（申請者本人と、部署の担当者）と、ものの箱（自分の申請と、自部署の申請）に、「違う」の印の太い枠が付いている。'
            '矢印の動詞「見られる」は、どちらも同じ。')
    _views(s, differ=True)
    s.text(78, 111, '↑ 違う ↓', cls='t tb', anchor='middle')
    s.text(315, 111, '↑ 違う ↓', cls='t tb', anchor='middle')
    return s


def redrawn():
    """答えをもらって描き直した図"""
    s = Svg(W, 222, '描き直した図の例',
            '部署の担当者から、自部署の過去の申請へ、「見られる」の矢印。ここまでは確かめた。'
            '未確認は2つで、点線で描いてある。ほかの部署の申請も見られる役割を作るか。「過去」は何年分か。')
    s.text(12, 16, '確かめたこと', cls='t tb')
    _person(s, 10, 34, 118, '部署の担当者')
    s.line(130, 57, 218, 57, arrow=True)
    s.text(174, 43, '見られる', cls='ts', anchor='middle')
    _thing(s, 222, 34, 168, '自部署の過去の申請')
    s.text(12, 112, '未確認', cls='t tb')
    s.box(10, 130, 118, 40, '別の役割？', cls='coral', dashed=True, rx=20)
    s.line(130, 150, 218, 150, cls='ln ln-coral', arrow=True, dashed=True)
    s.text(174, 136, '見られる？', cls='ts', anchor='middle')
    s.box(222, 130, 168, 40, 'ほかの部署の申請？', cls='coral', dashed=True, rx=2)
    s.box(222, 178, 168, 36, '「過去」は何年分？', cls='coral', dashed=True, rx=2, bold=False)
    return s


def _main_flow(s):
    """申請が完了するまでの、まっすぐ進む流れ（左の列）"""
    for k, (label, who) in enumerate([('申請を出す', '申請者'), ('申請を確認する', '上長'),
                                      ('内容を確認する', '経理部'), ('申請を完了にする', '経理部')]):
        y = 10 + k * 84
        _step(s, 10, y, 170, label, who)
        if k:
            s.line(95, y - 34, 95, y - 2, arrow=True)
    s.text(105, 159, '承認する', cls='ts', anchor='start')
    s.text(105, 243, '問題なし', cls='ts', anchor='start')


def _return_to_boss(s):
    """上長が差し戻したとき：直して出し直し、上長の確認へ"""
    _step(s, 236, 10, 154, '直して、出し直す', '申請者')
    s.path('M180 130 H290 V62', arrow=True)
    s.text(216, 142, '差し戻す', cls='ts')
    s.path('M236 34 H208 V106 H184', arrow=True)


def receiver_flow():
    """経理部の担当者が思い浮かべていた流れ"""
    s = Svg(W, 320, '経理部の担当者の図',
            '申請者が申請を出す。上長が申請を確認する。承認すると、経理部が内容を確認する。問題がなければ、経理部が申請を完了にする。'
            '経理部が差し戻すと、申請者が直して出し直し、経理部の確認へ戻る。上長は通らない。')
    _main_flow(s)
    _step(s, 236, 262, 154, '直して、出し直す', '申請者')
    s.path('M180 192 H313 V260', arrow=True)
    s.text(216, 180, '差し戻す', cls='ts')
    s.path('M236 286 H208 V214 H184', arrow=True)
    return s


def first_flow():
    """回答例：最初の図。メモにないところは未確認"""
    s = Svg(W, 320, '最初の図の例',
            '申請者が申請を出す。上長が申請を確認する。承認すると、経理部が内容を確認する。問題がなければ、経理部が申請を完了にする。'
            '上長が差し戻すと、申請者が直して出し直し、上長の確認へ戻る。'
            '経理部が差し戻したあと、どこから再開するかは未確認で、点線で描いてある。')
    _main_flow(s)
    _return_to_boss(s)
    s.path('M180 202 H313 V234', cls='ln ln-coral', arrow=True, dashed=True)
    s.text(216, 190, '差し戻す', cls='ts')
    s.box(236, 236, 154, 48, 'どこから再開？', cls='coral', sub='未確認', dashed=True, rx=2)
    return s


def fixed_flow():
    """回答例：確かめて直した図"""
    s = Svg(W, 320, '直した図の例',
            '申請者が申請を出す。上長が申請を確認する。承認すると、経理部が内容を確認する。問題がなければ、経理部が申請を完了にする。'
            '上長が差し戻しても、経理部が差し戻しても、申請者が直して出し直し、上長の確認へ戻る。')
    _main_flow(s)
    _return_to_boss(s)
    s.path('M180 202 H350 V62', arrow=True)
    s.text(216, 190, '差し戻す', cls='ts')
    return s


def summary():
    """まとめ：考え方だけを描く（題材の答えは描かない）"""
    s = Svg(W, 372, 'Day 3 のまとめ',
            '1、何を伝える図かを一文で書く。2、一文に要る箱だけを選ぶ。3、矢印の意味を1つに決める。'
            '4、相手の図と比べる。5、違うところを質問で確かめてから、描き直す。')
    rows = [('1  何を伝える図かを、一文で書く', '一文に関係ない箱は、描かない'),
            ('2  箱を選ぶ', '人・もの・すること。分からないものは、点線と「？」'),
            ('3  矢印の意味を、1つに決める', '関係図は動詞を書く。流れ図は「次に進む」だけ'),
            ('4  相手の図と比べる', '人・もの・矢印を、1つずつ見比べる'),
            ('5  確かめてから、描き直す', '質問して、答えをもらってから直す')]
    for k, (head, sub) in enumerate(rows):
        y = 8 + k * 74
        s.box(10, y, 380, 54, head, cls='gray', sub=sub, rx=2)
        if k:
            s.line(200, y - 18, 200, y - 2, arrow=True)
    return s


FIGURES = {
    'legend': legend, 'demo-relation': demo_relation, 'demo-flow': demo_flow,
    'two-views': two_views, 'two-views-differ': two_views_differ, 'redrawn': redrawn,
    'receiver-flow': receiver_flow, 'first-flow': first_flow, 'fixed-flow': fixed_flow, 'summary': summary,
}
