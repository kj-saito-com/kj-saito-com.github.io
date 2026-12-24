"""AI 向けの学習データを作る・確かめるコマンド。使い方は README.md にある。

- build：検証を通ったときだけ、新しいフォルダに書き出す。今あるファイルは、消しも上書きもしない
- verify：書き出したファイルを検証し、同じ入力から作り直した結果とバイト単位で比べる
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from .discover import DiscoveryError, InputError, ScopeError, discover_public
from .export import ITEM_LISTS, build_files, convert_page
from .extract import SiteIndex
from .validate import COMMIT, validate_files


def head_commit(repo):
    try:
        done = subprocess.run(['git', '-C', str(repo), 'rev-parse', '--verify', 'HEAD'],
                              capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        raise InputError('コミットを取得できない', '--source-commit') from None
    return done.stdout.strip()


# ---- 出力先 ----

def check_out(site, out):
    """出力先は、まだないか空の、_site と重ならないフォルダだけにする。"""
    site, resolved = site.resolve(), out.resolve()
    if out.is_symlink():
        raise ScopeError('出力先がシンボリックリンク', '--out')
    if resolved == site or site in resolved.parents or resolved in site.parents:
        raise ScopeError('出力先が --site と重なっている', '--out')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ScopeError('出力先が空のフォルダでない', '--out')


def check_collisions(site, files):
    """公開するときに同じ場所へ置くので、サイトに同じ名前のものがあれば止める。"""
    for file in sorted(files):
        path = site / file
        if os.path.lexists(path):
            raise ScopeError('サイトに同じ名前のファイルがある', file)
        for parent in path.parents:
            if parent == site:
                break
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ScopeError('サイトのフォルダに置けない', file)


def write_output(out, files):
    """隣の一時フォルダに全部書いてから、名前を変える。途中で失敗したら、一時フォルダだけを消す。"""
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='.ai-content-', dir=out.parent))
    try:
        for file, content in files.items():
            path = work / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        work.chmod(0o755)
        if out.exists():
            out.rmdir()     # 空でなければ失敗する
        work.rename(out)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise


def read_output(out):
    if out.is_symlink() or not out.is_dir():
        raise InputError('出力のフォルダがない', '--out')

    def stop(error):
        raise error

    files = {}
    for folder, folders, names in os.walk(out, onerror=stop):
        for name in folders + names:
            path = Path(folder) / name
            relative = path.relative_to(out).as_posix()
            if path.is_symlink():
                raise ScopeError('出力にシンボリックリンクがある', relative)
            if name in names:
                files[relative] = path.read_bytes()
    return files


# ---- コマンド ----

def generate(index, courses, source_commit):
    """(ページの ID → 変換結果, パス → バイト列)"""
    results = {page.page_id: convert_page(index, course, page) for course in courses for page in course.pages}
    return results, build_files(courses, results, source_commit)


def _summary(courses, results):
    def count(members):
        pages = [result['page'] for result in members]
        items = {'節': sum(len(page['sections']) for page in pages), 'チャンク': sum(len(r['chunks']) for r in members)}
        for label, name in zip(('学習目標', '演習', '完了チェック'), ITEM_LISTS.values()):
            items[label] = sum(len(page[name]) for page in pages)
        return '・'.join([f'ページ {len(pages)}', *(f'{label} {number}' for label, number in items.items())])

    for course in courses:
        print(f'{course.course_id}: {count([results[page.page_id] for page in course.pages])}')
    print(f'合計 {len(courses)} 教材: {count(list(results.values()))}')
    for label, key in (('除外', 'excluded'), ('未検出など', 'notes')):
        total = Counter()
        for result in results.values():
            total.update(result['counts'][key])
        print(f'{label}: ' + '・'.join(f'{rule} {number}' for rule, number in sorted(total.items())))


def run(args):
    repo, site, out = Path(args.repo), Path(args.site), Path(args.out)
    commit = args.source_commit or head_commit(repo)
    if not COMMIT.fullmatch(commit):
        raise InputError('コミットの書き方が違う', '--source-commit')
    if args.command == 'build':
        check_out(site, out)
    else:
        actual = read_output(out)

    courses = discover_public(repo, site)
    index = SiteIndex(site, courses)
    results, files = generate(index, courses, commit)
    if args.command == 'build':
        check_collisions(site, files)
        validate_files(index, courses, files)
        write_output(out, files)
    else:
        validate_files(index, courses, actual)
        for file, content in files.items():
            if actual[file] != content:
                raise ScopeError('作り直した結果と一致しない', file)
    _summary(courses, results)
    print(f'OK: {len(files)} ファイル')


def main(argv=None):
    parser = argparse.ArgumentParser(prog='python3 -m script.ai_content', description='AI 向けの学習データを作る・確かめる')
    commands = parser.add_subparsers(dest='command', required=True)
    for name, text in (('build', '作って書き出す'), ('verify', '書き出したものを確かめる')):
        command = commands.add_parser(name, help=text)
        command.add_argument('--repo', default='.', help='リポジトリのフォルダ')
        command.add_argument('--site', default='_site', help='Jekyll でビルドした結果のフォルダ')
        command.add_argument('--out', required=True, help='出力のフォルダ（build では、まだないか空のもの）')
        command.add_argument('--source-commit', help='元のコミットの SHA（省くと、リポジトリの HEAD）')
        if name == 'build':
            command.add_argument('--mode', choices=('full',), default='full')
            command.add_argument('--scope', choices=('publish',), default='publish')
    args = parser.parse_args(argv)
    try:
        run(args)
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
