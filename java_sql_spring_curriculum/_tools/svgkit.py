"""教材の図（SVG）を作るための小さな部品集。

図の見た目をそろえるため、色・線・文字の決まりはここにまとめる。
- 色の意味（全 Day 共通）
    gray   : 外にあるもの（ブラウザ、データベース）・ふつうのもの
    purple : フレームワークが用意するもの・入れ物（セッションなど）・インタフェース
    teal   : 自分で作るもの・サーバの側。返事の矢印もこの色
    coral  : 注意点・落とし穴。枠は点線にする
    amber  : 強調したい1か所・3つ目の区分
- 画面がダークモードのときは、SVG の中の CSS（prefers-color-scheme）で色を切り替える
- 背景も SVG の中に描き、文字と一緒に色を切り替える。画像として読み込んだ SVG の prefers-color-scheme が効かないブラウザでも、
  明るい背景に暗い文字のままになるので読める（背景の色は、style.scss の --surface と合わせる）
- 文字の大きさは 15px（本文）と 13px（補足）の2つだけ使う
- 文字の縦の位置は dominant-baseline を使わず、dy="0.35em"（ふつうの基準線から少し下げる）で中央に見せる。
  Safari は dominant-baseline="central" を tspan ごとに、そのフォント（太字・英字など）の高さで計算するため、
  1行の中で太字や英字が混ざると、文字の高さがずれて見える
"""
import html

FONT = '"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Noto Sans CJK JP","Yu Gothic UI",Meiryo,sans-serif'
MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,"Noto Sans Mono",monospace'

# (明るい画面: 塗り, 線, 文字) / (暗い画面: 塗り, 線, 文字)
RAMPS = {
    'gray':   (('#F1EFE8', '#888780', '#444441'), ('#3a3a37', '#B4B2A9', '#F1EFE8')),
    'purple': (('#EEEDFE', '#534AB7', '#3C3489'), ('#2e2870', '#AFA9EC', '#EEEDFE')),
    'teal':   (('#E1F5EE', '#0F6E56', '#085041'), ('#08463a', '#5DCAA5', '#E1F5EE')),
    'coral':  (('#FAECE7', '#D85A30', '#712B13'), ('#5e2410', '#F0997B', '#FAECE7')),
    'amber':  (('#FAEEDA', '#BA7517', '#633806'), ('#553005', '#EF9F27', '#FAEEDA')),
}


def _style():
    light = []
    dark = []
    for name, ((f, s, t), (df, ds, dt)) in RAMPS.items():
        light.append(f'.{name}>rect,.{name}>circle,rect.{name},circle.{name}{{fill:{f};stroke:{s}}}'
                     f'.{name}>text,text.{name}{{fill:{t}}}.ln-{name}{{stroke:{s}}}.fill-{name}{{fill:{s}}}')
        dark.append(f'.{name}>rect,.{name}>circle,rect.{name},circle.{name}{{fill:{df};stroke:{ds}}}'
                    f'.{name}>text,text.{name}{{fill:{dt}}}.ln-{name}{{stroke:{ds}}}.fill-{name}{{fill:{ds}}}')
    return (
        '.bg{fill:#ffffff}'
        f'text{{font-family:{FONT};fill:#1f2328}}'
        '.t{font-size:15px}.ts{font-size:13px;fill:#59636e}.tb{font-weight:700}'
        f'.mono{{font-family:{MONO}}}'
        '.ln{stroke:#59636e;fill:none}.axis{stroke:#8c959f;fill:none}.grid{stroke:#d8dee4;fill:none}'
        '.mk{fill:#59636e}'
        + ''.join(light) +
        '@media (prefers-color-scheme:dark){'
        '.bg{fill:#151c1b}text{fill:#e6edf3}.ts{fill:#9aa7b1}.ln{stroke:#9aa7b1}.axis{stroke:#6e7781}.grid{stroke:#2b3633}.mk{fill:#9aa7b1}'
        + ''.join(dark) + '}'
    )


def text_width(s, size):
    """文字列のおおよその幅（px）。全角は size、半角は 0.6×size で数える"""
    w = 0.0
    for ch in s:
        w += size if ord(ch) > 0x2000 and ch not in '→←↑↓×²' else size * 0.6
    return w


# 矢印の先の形。線のクラスごとに用意する（context-stroke は古いブラウザで効かないため）
MARKERS = {'arr': 'ln', **{f'arr-{n}': f'ln-{n}' for n in RAMPS}}


def _marker_for(cls):
    for c in cls.split():
        if c.startswith('ln-'):
            return 'arr-' + c[3:]
    return 'arr'


class Svg:
    def __init__(self, width, height, title, desc):
        self.w = width
        self.h = height
        self.title = title
        self.desc = desc
        self.items = []

    # ---- 基本の図形 ----
    def raw(self, s):
        self.items.append(s)

    def rect(self, x, y, w, h, cls='gray', rx=6, dashed=False, sw=1.2):
        dash = ' stroke-dasharray="5 4"' if dashed else ''
        self.items.append(f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" stroke-width="{sw}"{dash}/>')

    def box(self, x, y, w, h, label, cls='gray', sub=None, dashed=False, mono=False, bold=True, rx=6, sw=1.2):
        """色つきの箱と、その中央の文字（sub があれば2行）"""
        dash = ' stroke-dasharray="5 4"' if dashed else ''
        m = ' mono' if mono else ''
        b = ' tb' if bold else ''
        cx, cy = x + w / 2, y + h / 2
        parts = [f'<g class="{cls}"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" stroke-width="{sw}"{dash}/>']
        if sub:
            parts.append(f'<text class="t{b}{m}" x="{cx:g}" y="{cy - 9:g}" text-anchor="middle" dy="0.35em">{html.escape(label)}</text>')
            parts.append(f'<text style="font-size:13px" x="{cx:g}" y="{cy + 11:g}" text-anchor="middle" dy="0.35em">{html.escape(sub)}</text>')
        else:
            parts.append(f'<text class="t{b}{m}" x="{cx:g}" y="{cy:g}" text-anchor="middle" dy="0.35em">{html.escape(label)}</text>')
        parts.append('</g>')
        self.items.append(''.join(parts))

    def text(self, x, y, s, cls='t', anchor='start', extra=''):
        self.items.append(f'<text class="{cls}" x="{x:g}" y="{y:g}" text-anchor="{anchor}" dy="0.35em"{extra}>{html.escape(s)}</text>')

    def rich(self, x, y, spans, anchor='start', cls='t'):
        """色や太さを途中で変える1行。spans は (文字列, クラス) のリスト"""
        inner = ''.join(f'<tspan class="{c}">{html.escape(s)}</tspan>' if c else html.escape(s) for s, c in spans)
        self.items.append(f'<text class="{cls}" x="{x:g}" y="{y:g}" text-anchor="{anchor}" dy="0.35em">{inner}</text>')

    def line(self, x1, y1, x2, y2, cls='ln', arrow=False, dashed=False, sw=1.5):
        mk = f' marker-end="url(#{_marker_for(cls)})"' if arrow else ''
        dash = ' stroke-dasharray="5 4"' if dashed else ''
        self.items.append(f'<line class="{cls}" x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke-width="{sw}"{dash}{mk}/>')

    def path(self, d, cls='ln', arrow=False, dashed=False, sw=1.5):
        mk = f' marker-end="url(#{_marker_for(cls)})"' if arrow else ''
        dash = ' stroke-dasharray="5 4"' if dashed else ''
        self.items.append(f'<path class="{cls}" d="{d}" fill="none" stroke-width="{sw}"{dash}{mk} stroke-linecap="round" stroke-linejoin="round"/>')

    def render(self):
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">'
            f'<title>{html.escape(self.title)}</title><desc>{html.escape(self.desc)}</desc>'
            f'<style>{_style()}</style>'
            '<defs>' + ''.join(
                f'<marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path class="{mcls}" d="M1 1L8 5L1 9" fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker>'
                for mid, mcls in MARKERS.items()) + '</defs>'
        )
        head += f'<rect class="bg" width="{self.w}" height="{self.h}" rx="8"/>'
        return head + '\n'.join(self.items) + '</svg>\n'

    def save(self, path):
        with open(path, 'w', encoding='utf-8') as f:
            f.write(self.render())
