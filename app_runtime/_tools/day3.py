"""Day 3（ビルドと設定）の図を作る。出力先: assets/figures/day3/"""
from svgkit import Svg


def timing():
    """答えの図：同じ設定を、2つの時点で読む"""
    s = Svg(720, 350, '同じ設定を、2つの時点で読んでいた',
            '上の段はビルドのとき。node web/build.mjs が ENV_LABEL を読み、値を書き込んだ env-label.js を作る。下の段はサーバーの起動のとき。python start.py が ENV_LABEL を読み、プロセスのメモリに持つ。ブラウザには、帯のためのファイルと、題名の入った HTML が届く。')
    for x, text in ((20, '値を読むとき'), (270, '値が残るところ'), (530, 'ブラウザに届くもの')):
        s.text(x, 18, text, cls='t tb')
    rows = (
        (40, 'ビルドのとき', 'node web/build.mjs', 'env-label.js', 'web/dist のファイル', '帯', 'ファイルの中の値', '次にビルドするまで、値は変わらない'),
        (184, 'サーバーの起動のとき', 'python start.py', 'ENV_LABEL の値', 'アプリのプロセスのメモリ', '題名', 'HTML の中の値', '次に起動するまで、値は変わらない'),
    )
    for y, when, command, place, kind, shown, how, note in rows:
        s.rect(8, y, 704, 126, cls='gray', rx=8)
        s.text(20, y + 20, when, cls='t tb gray')
        s.box(20, y + 38, 190, 54, command, cls='teal', mono=True, sub='ENV_LABEL を読む')
        s.box(270, y + 38, 190, 54, place, cls='purple', sub=kind)
        s.box(530, y + 38, 170, 54, shown, cls='gray', sub=how)
        s.line(214, y + 65, 264, y + 65, arrow=True)
        s.line(464, y + 65, 524, y + 65, arrow=True)
        s.text(270, y + 110, note, cls='ts amber')
    s.text(20, 332, 'アプリを起動し直しても、上の段はやり直されない', cls='ts amber')
    return s


def key():
    """答えの図：API キーと契約単価が届く範囲"""
    s = Svg(720, 400, 'API キーと契約単価が届く範囲',
            '上は案A。備品申請アプリが API キー入りのファイルを配り、ブラウザがカタログを直接呼ぶ。API キーと契約単価がブラウザに届く。下は案B。ブラウザは備品申請アプリに聞き、アプリがカタログを呼ぶ。API キーと契約単価はアプリまでで、ブラウザに届くのは品名だけ。')
    s.text(20, 18, '案A：ブラウザから、カタログを直接呼ぶ', cls='t tb')
    s.rect(20, 36, 130, 144, cls='gray', rx=8)
    s.text(85, 58, 'ブラウザ', cls='t tb gray', anchor='middle')
    for i, text in enumerate(('API キー', '品名', '契約単価')):
        s.text(85, 90 + i * 24, text, cls='t tb amber' if i != 1 else 't gray', anchor='middle')
    s.box(330, 80, 150, 54, '備品申請アプリ', cls='teal', sub='ファイルを配る')
    s.box(580, 36, 120, 144, 'カタログ', cls='gray')
    s.line(324, 107, 154, 107, arrow=True)
    s.text(239, 93, 'API キー入りのファイル', cls='ts amber', anchor='middle')
    s.line(154, 64, 574, 64, arrow=True)
    s.text(364, 50, 'API キーを付けて聞く', cls='ts', anchor='middle')
    s.line(574, 164, 154, 164, arrow=True)
    s.text(364, 150, '品名と契約単価', cls='ts', anchor='middle')
    s.text(20, 206, '案B：備品申請アプリが、カタログを呼ぶ', cls='t tb')
    s.rect(20, 224, 130, 124, cls='gray', rx=8)
    s.text(85, 246, 'ブラウザ', cls='t tb gray', anchor='middle')
    s.text(85, 286, '品名', cls='t gray', anchor='middle')
    s.rect(270, 224, 150, 124, cls='teal', rx=8)
    s.text(345, 246, '備品申請アプリ', cls='t tb teal', anchor='middle')
    for i, text in enumerate(('API キー', '品名', '契約単価')):
        s.text(345, 274 + i * 24, text, cls='t teal', anchor='middle')
    s.box(580, 224, 120, 124, 'カタログ', cls='gray')
    s.line(154, 264, 264, 264, arrow=True)
    s.text(209, 250, '聞く', cls='ts', anchor='middle')
    s.line(264, 316, 154, 316, arrow=True)
    s.text(209, 302, '品名だけ', cls='ts', anchor='middle')
    s.line(424, 264, 574, 264, arrow=True)
    s.text(499, 250, 'API キーを付けて聞く', cls='ts', anchor='middle')
    s.line(574, 316, 424, 316, arrow=True)
    s.text(499, 302, '品名と契約単価', cls='ts', anchor='middle')
    s.text(20, 378, '案A では、API キーと契約単価がブラウザに届く。案B では、API キーと契約単価はアプリまでで止まる', cls='ts amber')
    return s


FIGURES = {'timing': timing, 'key': key}
