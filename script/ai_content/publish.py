"""公開用ワークフロー（jekyll-gh-pages.yml）で使う、配信の前後のコマンド。使い方と復旧の手順は README.md にある。

- fetch：公開中の manifest.json を取得し、最後に配信を確認できた版の控えと同じときだけ、比較元として書き出す
- place：build の検証を通った出力を、サイトのフォルダに足す。今あるファイルは上書きしない
- check：配信のあとに、全ファイルの SHA-256 と、旧 URL・公開停止中の教材の 404 を、公開先で確かめる

通信先は公開サイトだけで、転送（リダイレクト）には従わない。取得した内容は、比較と、404 を確かめる URL にだけ使う。
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

from .__main__ import check_collisions, read_output
from .diff import STATUSES, _parse
from .discover import PRODUCTION_WORKFLOW, DiscoveryError, InputError, ScopeError, read_builds, stopped_courses
from .export import CATALOG, MANIFEST, ROOT_LLMS, SITE_URL, _json, file_records, sha256
from .validate import MANIFEST_SCHEMA, _load

TIMEOUT = 15                    # 1回の通信の秒数
MAX_BYTES = 50 * 1024 * 1024    # これより大きい応答は途中までしか読まない（ハッシュが合わず、エラーになる）
FETCH_TRIES, FETCH_WAIT = 5, 3
CHECK_ROUNDS, CHECK_WAIT = 12, 10
# このコマンドが配信するファイルの形。前の版に書いてあるパスは、この形のものだけを使う
AI_FILE = re.compile(r'llms\.txt|ai/(?:catalog|manifest)\.json|[A-Za-z0-9][A-Za-z0-9_-]*/(?:llms\.txt|ai/[^\s?#%\\]+)')


# ---- 通信 ----

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None     # 転送先へ進まず、300番台のエラーにする


OPENER = urllib.request.build_opener(_NoRedirect)


def open_url(url):
    """(状態コード, 本文)。つながらないときは (0, b'')"""
    try:
        with OPENER.open(url, timeout=TIMEOUT) as response:
            return response.status, response.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as error:
        error.close()
        return error.code, b''
    except (OSError, http.client.HTTPException):
        return 0, b''


def get(path):
    """公開サイトの中のパスを取得する。古い応答が返らないように、毎回違うクエリを付ける。"""
    return open_url(f'{SITE_URL}{quote("/" + path)}?check={secrets.token_hex(8)}')


# ---- 共通 ----

def _note(text):
    """ログと、Actions の summary に出す。ID・件数・状態だけを渡すこと。"""
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as file:
            file.write(text + '\n\n')


def _write_new(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'xb') as file:      # 今あるファイルは上書きしない
        file.write(content)


def is_ai_file(path):
    return (isinstance(path, str) and AI_FILE.fullmatch(path) is not None
            and not {'', '.', '..'} & set(path.split('/')))


def listed_files(content):
    """manifest.json に書いてあるファイルの一覧。正しい manifest.json でなければ None"""
    try:
        paths = [record['path'] for record in _parse(content)['files']]
    except (ScopeError, ValueError, RecursionError):
        return None
    return paths if len(set(paths)) == len(paths) and all(map(is_ai_file, paths)) else None


# ---- fetch：前の版 ----

def fetch(args):
    """比較できないときも成功で終わる（公開は続けられる）。比較元は書き出さないので、build は「比較不能」とする。"""
    last = Path(args.last)
    copy = last.read_bytes() if last.is_file() and not last.is_symlink() else b''
    for number in range(FETCH_TRIES):
        if number:
            time.sleep(FETCH_WAIT)
        status, live = get(MANIFEST)
        if status in (200, 404):
            break
    copied, listed = listed_files(copy), listed_files(live) if status == 200 else None

    if status == 404:
        problem = '公開中の版がない'
    elif status != 200:
        problem = f'公開中の版を取得できない（状態 {status}）'
    elif listed is None:
        problem = '公開中の版が、正しい manifest.json でない'
    elif copied is None:
        problem = '最後に配信を確認できた版の控えがない'
    elif live != copy:
        problem = '公開中の版が、最後に配信を確認できた版の控えと違う'
    else:
        problem = None
        _write_new(Path(args.out), live)
    # 今回なくなったファイルの 404 を確かめるため、比較に使えない版の分も残す
    _write_new(Path(args.known), _json(sorted({*(copied or []), *(listed or [])})).encode('utf-8'))
    _note(f'前の版：{f"比較不能（{problem}）" if problem else "控えと一致"}')


# ---- place：サイトに足す ----

def _summary(report, files):
    def version(data):
        return f'{data["source_commit"]}（生成の版 {data["generator_version"]}）' if data else 'なし'

    conversion = report['conversion']
    lines = ['### AI 向けの学習データ（配信を確かめる前の予定）', '',
             f'- 比較：{report["baseline"]}', f'- 前の版：{version(report["previous"])}',
             f'- 今回の版：{version(report["current"])}',
             f'- {conversion["mode"]}：変換 {conversion["converted"]}・再利用 {conversion["reused"]}'
             f'・警告 {len(report["warnings"])}',
             f'- 出力：{len(files)} ファイル・{sum(map(len, files.values()))} バイト']
    for label, key in (('ページ', 'pages'), ('節', 'sections')):
        if report[key]:
            counts = report[key]['counts']
            lines.append(f'- {label}：' + '・'.join(f'{text} {counts[status]}' for status, text in STATUSES.items()))
    return '\n'.join(lines)


def place(args):
    site = Path(args.site)
    if site.is_symlink() or not site.is_dir():
        raise InputError('サイトのフォルダがない', '--site')
    files = read_output(Path(args.out))
    if MANIFEST not in files:
        raise InputError('ファイルがない', MANIFEST)
    if _load(files[MANIFEST], MANIFEST_SCHEMA, MANIFEST)['files'] != file_records(files):
        raise ScopeError('検証したあとに、出力が変わっている', MANIFEST)
    check_collisions(site, files)
    for file, content in files.items():
        _write_new(site / file, content)
    _note(_summary(json.loads(Path(args.report).read_bytes()), files))


# ---- check：配信のあと ----

def expected_responses(repo, known, manifest=None):
    """パス → (状態コード, SHA-256 か None)。manifest がなければ、学習データの配信をすべて止めたものとする。"""
    def course_files(name):
        return {f'{name}/llms.txt', f'{name}/ai/course.json', f'{name}/ai/chunks.jsonl'}

    builds = read_builds(repo, PRODUCTION_WORKFLOW)
    gone = {path for path in known if is_ai_file(path)}
    for name in builds if manifest is None else stopped_courses(repo):
        gone |= course_files(name)
    if manifest is None:
        gone |= {ROOT_LLMS, CATALOG, MANIFEST}
    expected = {path: (404, None) for path in sorted(gone)}
    expected[''] = (200, None)
    expected.update({f'{name}/': (200 if enabled else 404, None) for name, enabled in builds.items()})
    if manifest is not None:
        expected[MANIFEST] = (200, sha256(manifest))
        for record in _load(manifest, MANIFEST_SCHEMA, MANIFEST)['files']:
            expected[record['path']] = (200, record['sha256'])
    return expected


def _matches(path, expected):
    status, digest = expected
    actual, content = get(path)
    return actual == status and (digest is None or sha256(content) == digest)


def check(args):
    known = json.loads(Path(args.known).read_bytes())
    manifest = None
    if not args.withdrawn:
        manifest = Path(args.manifest).read_bytes()
        if _load(manifest, MANIFEST_SCHEMA, MANIFEST)['source_commit'] != args.source_commit:
            raise ScopeError('ビルドしたコミットが違う', MANIFEST)
    expected = expected_responses(Path(args.repo), known, manifest)

    # 配信が行き渡るまで時間がかかるので、合わなかったものだけを、間をあけて確かめ直す
    pending = expected
    for number in range(CHECK_ROUNDS):
        if number:
            time.sleep(CHECK_WAIT)
        pending = {path: value for path, value in pending.items() if not _matches(path, value)}
        if not pending:
            break
    for path, (status, _) in pending.items():
        print(f'NG: 期待した応答（{status}）と内容でない：/{path}', file=sys.stderr)
    if pending:
        raise ScopeError('配信した結果が正しくない', f'{len(pending)} 件')
    gone = sum(status == 404 for status, _ in expected.values())
    _note(f'配信の確認：OK（内容・応答 {len(expected) - gone} 件、404 {gone} 件）')


# ---- コマンド ----

def main(argv=None):
    parser = argparse.ArgumentParser(prog='python3 -m script.ai_content.publish', description='配信の前後の処理')
    commands = parser.add_subparsers(dest='command', required=True)

    command = commands.add_parser('fetch', help='公開中の版を取得する')
    command.add_argument('--last', required=True, help='最後に配信を確認できた manifest.json の控え（なくてもよい）')
    command.add_argument('--out', required=True, help='比較元の書き出し先（比較できるときだけ作る）')
    command.add_argument('--known', required=True, help='前の版にあったファイルの一覧の書き出し先')

    command = commands.add_parser('place', help='検証を通った出力を、サイトに足す')
    command.add_argument('--site', default='_site')
    command.add_argument('--out', required=True, help='build の出力のフォルダ')
    command.add_argument('--report', required=True, help='build のレポート')

    command = commands.add_parser('check', help='配信した結果を確かめる')
    command.add_argument('--repo', default='.')
    command.add_argument('--known', required=True, help='fetch で書き出した一覧')
    command.add_argument('--source-commit', required=True, help='配信したコミットの SHA')
    mode = command.add_mutually_exclusive_group(required=True)
    mode.add_argument('--manifest', help='ビルドした manifest.json')
    mode.add_argument('--withdrawn', action='store_true', help='学習データの配信を、すべて止めたことを確かめる')

    args = parser.parse_args(argv)
    try:
        {'fetch': fetch, 'place': place, 'check': check}[args.command](args)
    except DiscoveryError as error:
        print(f'NG: {error}', file=sys.stderr)
        return error.exit_code
    except OSError as error:
        # 手元の絶対パスを出さないように、種類だけを表示する
        print(f'NG: 入出力に失敗した：{type(error).__name__}', file=sys.stderr)
        return 4
    return 0


if __name__ == '__main__':
    sys.exit(main())
