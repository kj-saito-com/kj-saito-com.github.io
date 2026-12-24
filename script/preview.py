#!/usr/bin/env python3
"""今のフォルダ（worktree も含む）のサイトを本番と同じ手順で組み立て、手元のブラウザで見られるようにする。

使い方：python3 script/preview.py [--tutor] [教材のフォルダ名] [ポート番号]
  - --tutor を付けると、公開中の6教材で質問パネルの起動部品を有効にして組み立てる（_config.yml は書き換えない）
  - 教材のフォルダ名（例：algorithms_data_structures）を書くと、その教材だけを組み立てる（早く終わる）。
    省くと、トップページとすべての教材を組み立てる
  - ポート番号を省くと、4000 から順に空いている番号を使う（別の worktree と同時に動かせる）
  - コミットしていない変更も入る。直したら Ctrl+C で止めて、もう一度実行する
  - 必要なもの：Docker（起動しておく）と Python 3.9 以上。Ruby は要らない

組み立てた結果は一時フォルダに置き、止めると消す（リポジトリの中には何も作らない）。
"""
import http.server
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
# 何をどの順に組み立てるかは、公開用のワークフローから読む（教材が増えても、ここを直さなくてよい）
WORKFLOW = ROOT / '.github/workflows/jekyll-gh-pages.yml'
# actions/jekyll-build-pages@v1 が使っているイメージ（同じアクションの action.yml に書いてある）
IMAGE = 'ghcr.io/actions/jekyll-build-pages:v1.0.13'
REPOSITORY = 'kj-saito-com/kj-saito-com.github.io'
SITE_HOST = 'kj-saito-com.github.io'
FIRST_PORT = 4000
# 質問パネルの起動部品（--tutor）。対象は公開中の教材だけで、トップページと公開停止中の教材には出さない
TUTOR_COURSES = ('java_sql_spring_curriculum', 'algorithms_data_structures', 'object_memory',
                 'engineering_work_basics', 'app_runtime', 'ai_secretary')
TUTOR_ORIGIN = 'http://127.0.0.1:8765'
TUTOR_ASSETS = 'assets/tutor-launcher'


def fail(message):
    sys.exit(f'NG: {message}')


def read_builds():
    """ワークフローの source と destination の組を、書いてある順に返す。"""
    text = WORKFLOW.read_text(encoding='utf-8')
    builds = re.findall(r'^ +source: \./(\S*)\n +destination: \./_site(?:/(\S+))?$', text, re.M)
    if not builds or len(builds) != text.count('uses: actions/jekyll-build-pages@'):
        fail(f'組み立てるサイトの一覧を読み取れませんでした：{WORKFLOW}')
    return builds


def run_container(name, options):
    """コンテナを動かして終わりを待つ。途中で止められたら、コンテナも止めてから抜ける。"""
    try:
        return subprocess.run(['docker', 'run', '--rm', '--name', name, *options],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace')
    except BaseException:
        # docker コマンドだけが止まると、コンテナは動き続けて、消すはずの一時フォルダに書き込む
        subprocess.run(['docker', 'rm', '--force', name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raise


def mount(source, target, *options):
    # --mount の値はカンマ区切り（CSV）で読まれるので、パスにカンマがあってもよいように、項目を引用符で囲む
    quoted = f'source={source}'.replace('"', '""')
    return ['--mount', ','.join(['type=bind', f'"{quoted}"', f'target={target}', *options])]


def tutor_config(source, configs):
    """起動部品を有効にした _config.yml を一時フォルダに作り、元のファイルに重ねるためのオプションを返す。"""
    text = (ROOT / source / '_config.yml').read_text(encoding='utf-8')
    config = configs / f'{source}.yml'
    config.write_text(f'{text.rstrip()}\ntutor_launcher:\n  enabled: true\n  origin: "{TUTOR_ORIGIN}"\n', encoding='utf-8')
    return mount(config, f'/work/src/{source}/_config.yml', 'readonly')


def build(site, builds, rootless, configs=None):
    """configs（一時フォルダ）を渡すと、質問パネルの起動部品を有効にする。"""
    # Linux では、指定しないと結果が root のものになり、書き換えも削除もできない。
    # rootless の Docker では、コンテナの中の root が実行したユーザーにあたるので、指定しない（Windows でも指定しない）
    user = []
    if hasattr(os, 'getuid') and not rootless:
        user = ['--user', f'{os.getuid()}:{os.getgid()}', '-e', 'HOME=/tmp']
    for source, destination in builds:
        print(f'組み立て中：{source or "トップページ"}', flush=True)
        result = run_container(site.name, [
            '--platform', 'linux/amd64', *user,
            # 元のファイルは読み取り専用で渡す（組み立てで書き換わらないように）
            *mount(ROOT, '/work/src', 'readonly'),
            *(tutor_config(source, configs) if configs and source in TUTOR_COURSES else []),
            *mount(site, '/work/site'),
            '-e', 'GITHUB_WORKSPACE=/work',
            '-e', f'GITHUB_REPOSITORY={REPOSITORY}',
            # 外につながず組み立てる。つなぐと GitHub の認証が必要になる
            # （トップページの題名は API ではなく GITHUB_REPOSITORY の所有者名から決まり、本番と同じになる）
            # --dns は、名前の問い合わせがエラーで止まらず「つながらない」と判定されるようにするため
            '--network', 'none', '--dns', '127.0.0.1',
            # github.com のサイトとして、トップページの URL（CSS の場所など）を決める
            '-e', 'PAGES_ENV=dotcom',
            '-e', f'INPUT_SOURCE=src/{source}',
            '-e', f'INPUT_DESTINATION=site/{destination}',
            IMAGE,
        ])
        if result.returncode != 0:
            print(result.stdout)
            fail(f'組み立てに失敗しました：{source or "トップページ"}')
    # 共通の JS・CSS はトップページのビルドで入る。1つの教材だけのときは、ここで足す
    if configs and not (site / TUTOR_ASSETS).exists():
        shutil.copytree(ROOT / TUTOR_ASSETS, site / TUTOR_ASSETS)


def keep_links_local(site):
    """本番の URL を直接書いたリンクを、プレビューの中で開くようにする（気づかずに本番を見ないように）。"""
    for page in site.rglob('*.html'):
        html = page.read_bytes()
        page.write_bytes(re.sub(rf'href="https?://{re.escape(SITE_HOST)}/'.encode(), b'href="/', html))


class Handler(http.server.SimpleHTTPRequestHandler):
    """GitHub Pages と同じように返す：/day1 で day1.html を開く。フォルダの中の一覧は出さない。"""
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        '.html': 'text/html; charset=utf-8',
        '.sql': 'application/sql',
    }

    def translate_path(self, path):
        found = super().translate_path(path)
        if not os.path.exists(found) and not urlsplit(path).path.endswith('/') and os.path.isfile(found + '.html'):
            return found + '.html'
        return found

    def list_directory(self, path):
        self.send_error(404)

    def end_headers(self):
        # 組み立て直したあとや、別のブランチに替えたあとに、前の内容が出ないようにする
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_request(self, code='-', size='-'):
        # 見つからないページや図だけを表示する
        if str(getattr(code, 'value', code)).startswith(('4', '5')):
            super().log_request(code, size)


class Server(http.server.ThreadingHTTPServer):
    # Windows では、True にすると使用中のポートでも開けてしまう
    allow_reuse_address = os.name != 'nt'
    # 初期値の5では、ブラウザが図などを同時に読み込んだときに、接続が切られることがある
    request_queue_size = 128


def open_server(port, handler):
    """ポートが使用中なら None を返す。"""
    try:
        # localhost は IPv4 と IPv6 の両方を指す。どちらかで別のソフトが動いていたら使わない
        socket.create_connection(('localhost', port), timeout=0.5).close()
        return None
    except OSError:
        pass
    try:
        # 自分のパソコンからだけ開けるようにする
        return Server(('127.0.0.1', port), handler)
    except OSError:
        return None


def main():
    args = [a for a in sys.argv[1:] if a != '--tutor']
    tutor = '--tutor' in sys.argv[1:]
    port = int(args.pop()) if args and re.fullmatch(r'[0-9]+', args[-1]) else None
    # Tab キーで補完すると最後に / が付くので、取り除く
    name = args.pop().rstrip('/') if args else None
    if args:
        print('使い方：python3 script/preview.py [--tutor] [教材のフォルダ名] [ポート番号]', file=sys.stderr)
        sys.exit(2)
    if port is not None and not 1024 <= port <= 65535:
        fail('ポート番号は 1024〜65535 で指定してください')
    builds = read_builds()
    if name is not None:
        names = [source for source, _ in builds if source]
        # まだ公開していない教材（公開用のワークフローにない）も、名前を指定すれば1つだけ組み立てられる
        if name not in names and re.fullmatch(r'\w+', name) and (ROOT / name / '_config.yml').is_file():
            builds.append((name, name))
            names.append(name)
        if name not in names:
            fail(f'教材のフォルダ名が違います：{name}（指定できるのは {"、".join(names)}）')
        builds = [b for b in builds if b[0] == name]
        if tutor and name not in TUTOR_COURSES:
            fail(f'--tutor は、公開中の教材だけで使えます：{name}')
    if not shutil.which('docker'):
        fail('docker コマンドが見つかりません。Docker Desktop を入れてください')
    info = subprocess.run(['docker', 'info', '--format', '{{json .SecurityOptions}}'],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8')
    if info.returncode != 0:
        fail('Docker が動いていません。Docker Desktop を起動してから、もう一度実行してください')

    # kill で止めたときも、一時フォルダを消してから終わる
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    with tempfile.TemporaryDirectory(prefix='site-preview-') as tmp, \
            tempfile.TemporaryDirectory(prefix='site-preview-config-') as config_tmp:
        site = Path(tmp).resolve()

        def handler(*a, **kw):
            return Handler(*a, directory=str(site), **kw)

        # 組み立てを待ったあとで「使用中」と分かることがないように、先にポートを取る
        # 番号の指定がなく、候補がすべて使えなければ、0 を渡して OS に空いている番号を選んでもらう
        ports = [port] if port else [*range(FIRST_PORT, FIRST_PORT + 20), 0]
        server = next((s for s in (open_server(p, handler) for p in ports) if s), None)
        if server is None:
            fail(f'ポート {ports[0]} は使用中です' if port else '空いているポートが見つかりませんでした')
        with server:
            build(site, builds, rootless='name=rootless' in info.stdout,
                  configs=Path(config_tmp).resolve() if tutor else None)
            keep_links_local(site)
            branch = subprocess.run(['git', '-C', str(ROOT), 'branch', '--show-current'],
                                    stdout=subprocess.PIPE, encoding='utf-8').stdout.strip()
            top = f'{builds[0][1]}/' if name else ''
            print(f'\nOK  http://localhost:{server.server_port}/{top} で開けます（止めるときは Ctrl+C）')
            if name:
                print('    この教材だけを組み立てました（トップページとほかの教材は開けません）')
            if tutor:
                print(f'    質問パネルの起動部品を有効にしました（つなぐ先：{TUTOR_ORIGIN}）')
            print(f'    フォルダ：{ROOT}')
            print(f'    ブランチ：{branch or "（なし）"}', flush=True)
            server.serve_forever()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n止めました')
