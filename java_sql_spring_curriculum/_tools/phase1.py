"""Phase1 の図を作る。出力先: assets/figures/phase1/"""
from svgkit import Svg


def exceptions():
    """Day4：例外の階層"""
    s = Svg(720, 560, '例外の階層',
            '一番上は Throwable。その下に Error と Exception がある。'
            'Error はシステムエラーで、通常はキャッチしない。OutOfMemoryError、StackOverflowError などがある。'
            'Exception はアプリケーションで処理可能な例外。IOException と SQLException などはチェック例外。'
            'RuntimeException と、その下の NullPointerException、IllegalArgumentException などは非チェック例外。')
    # (段, 名前, 色, 補足)。名前が「など」の行は、箱を描かない
    rows = [
        (0, 'Throwable', 'gray', ''),
        (1, 'Error', 'gray', 'システムエラー、通常はキャッチしない'),
        (2, 'OutOfMemoryError', 'gray', ''),
        (2, 'StackOverflowError', 'gray', ''),
        (2, 'など', '', ''),
        (1, 'Exception', 'purple', 'アプリケーションで処理可能な例外'),
        (2, 'IOException', 'purple', 'チェック例外'),
        (2, 'SQLException', 'purple', 'チェック例外'),
        (2, 'RuntimeException', 'teal', '非チェック例外'),
        (3, 'NullPointerException', 'teal', ''),
        (3, 'IllegalArgumentException', 'teal', ''),
        (3, 'など', '', ''),
        (2, 'など', '', ''),
    ]
    x0, y0, dx, dy, h = 30, 20, 52, 41, 32
    parent = {}    # 段ごとの、今の親の行
    for k, (lv, name, cls, note) in enumerate(rows):
        x, y = x0 + lv * dx, y0 + k * dy
        if lv > 0:
            px, py = x0 + (lv - 1) * dx + 20, y0 + parent[lv - 1] * dy + h
            s.path(f'M{px} {py} L{px} {y + h / 2} L{x - 3} {y + h / 2}', cls='ln', sw=1.3)
        if not cls:
            s.text(x + 6, y + h / 2, name, cls='ts')
            continue
        w = 22 + len(name) * 9.4
        s.box(x, y, w, h, name, cls=cls, mono=True)
        if note:
            s.text(x + w + 14, y + h / 2, note, cls=f't {cls}')
        parent[lv] = k
    return s


FIGURES = {
    'exceptions': exceptions,
}
