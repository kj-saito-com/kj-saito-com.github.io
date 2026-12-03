"""どの Day の図でも使う箱。形と色の意味は、AGENTS.md の「図の色と形」"""
W = 400   # 図の幅（スマートフォンでも文字が読める幅）


def person(s, x, y, w, label, sub=None, h=46):
    """人・役割：角の丸い箱"""
    s.box(x, y, w, h, label, cls='purple', sub=sub, rx=h / 2)


def thing(s, x, y, w, label, sub=None, h=46):
    """もの：四角い箱"""
    s.box(x, y, w, h, label, cls='teal', sub=sub, rx=2)


def step(s, x, y, w, label, h=44):
    """すること（流れ図の1手）：四角い箱。誰がするかは、置く段で表す"""
    s.box(x, y, w, h, label, cls='gray', rx=2)


def points(s, rows, y=8, gap=68):
    """まとめの図：考え方を、上から順に並べる。rows は（見出し, 説明）のリスト"""
    for k, (head, sub) in enumerate(rows):
        s.box(10, y + k * gap, 380, 54, head, cls='gray', sub=sub, rx=2)
