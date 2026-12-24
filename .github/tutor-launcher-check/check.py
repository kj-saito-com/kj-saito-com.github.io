#!/usr/bin/env python3
"""質問パネルの起動部品が、公開中の6教材だけに同じ形で入り、ふつうのビルドでは出ないことを確かめる。

使い方：python3 .github/tutor-launcher-check/check.py [--enabled] [組み立てたサイトのフォルダ]
  - フォルダを省くと、レイアウト・設定・共通の JS だけを確かめる
  - --enabled は、有効にして組み立てたサイトを確かめるときに付ける
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COURSES = ('java_sql_spring_curriculum', 'algorithms_data_structures', 'object_memory',
           'engineering_work_basics', 'app_runtime', 'ai_secretary')
MARK = 'tutor-launcher'
BLOCK = '''</script>
  {%- if site.tutor_launcher.enabled == true %}
  <link rel="stylesheet" href="/assets/tutor-launcher/launcher.css?v={{ site.time | date: '%s' }}">
  <script src="/assets/tutor-launcher/launcher.js?v={{ site.time | date: '%s' }}" data-origin="{{ site.tutor_launcher.origin | escape }}" defer></script>
  {%- endif %}
</body>
'''


def check_source():
    for course in COURSES:
        layout = (ROOT / course / '_layouts/default.html').read_text(encoding='utf-8')
        assert layout.count(BLOCK) == 1, f'{course}：レイアウトの読み込み部分が、決めた形と違う'
        assert MARK not in layout.replace(BLOCK, ''), f'{course}：条件の外で読み込んでいる'
        assert 'id="article"' in layout, f'{course}：article#article がない'
    stopped = (ROOT / 'code_design/_layouts/default.html').read_text(encoding='utf-8')
    assert 'tutor' not in stopped, 'code_design：公開停止中の教材に入っている'
    for config in [ROOT / '_config.yml', *ROOT.glob('*/_config.yml')]:
        assert 'tutor_launcher' not in config.read_text(encoding='utf-8'), f'{config.relative_to(ROOT)}：既定で無効になっていない'
    # 教材のソースだけを見る（組み立てた _site/assets/ には、共通の JS・CSS が正しく入るため）
    copies = [p for course in (*COURSES, 'code_design') for p in (ROOT / course).glob('assets/**/launcher.*')]
    assert not copies, f'共通の JS・CSS が教材ごとに複製されている：{copies}'

    script = (ROOT / 'assets/tutor-launcher/launcher.js').read_text(encoding='utf-8')
    for word in ('localStorage', 'sessionStorage', 'indexedDB', 'cookie', 'fetch(', 'XMLHttpRequest', 'sendBeacon',
                 'userAgent', 'innerHTML', "'*'", '"*"'):
        assert word not in script, f'launcher.js：使わないと決めたもの（{word}）がある'
    assert set(re.findall(r'https?://[^\'"\s]+', script)) == {'http://127.0.0.1:8765'}, 'launcher.js：決めた origin 以外の URL がある'
    print('OK  6教材のレイアウトだけに同じ形で入り、既定では無効')


def check_site(site, enabled):
    pages = 0
    for page in site.rglob('*.html'):
        html = page.read_text(encoding='utf-8')
        course = page.relative_to(site).parts[0]
        expected = enabled and course in COURSES and 'id="article"' in html
        assert html.count('/assets/tutor-launcher/launcher.js') == int(expected), f'{page.relative_to(site)}：読み込みが想定と違う'
        assert (MARK in html) == expected, f'{page.relative_to(site)}：起動部品の記述が想定と違う'
        pages += expected
    assert not enabled or pages, '有効にしたページがない'
    print(f'OK  起動部品を読み込むページは {pages} 件（{"有効" if enabled else "無効"}のビルド）')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--enabled']
    check_source()
    if args:
        folder = Path(args[0])
        assert folder.is_dir(), f'フォルダがない：{folder}'
        check_site(folder, '--enabled' in sys.argv)
