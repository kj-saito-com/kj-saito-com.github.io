"""AI 向けの学習データを作る・確かめるコマンド。使い方は README.md にある。

- build：検証を通ったときだけ、新しいフォルダに書き出す。今あるファイルは、消しも上書きもしない（キャッシュは除く）
- verify：書き出したファイルを検証し、同じ入力から（キャッシュを使わずに）作り直した結果とバイト単位で比べる
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from .cache import check_cache, convert_pages, save_cache
from .diff import STATUSES, build_report, read_previous
from .discover import DiscoveryError, InputError, ScopeError, discover_public, stopped_courses
from .export import ITEM_LISTS, MANIFEST, _json, build_files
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

def check_apart(places):
    """places は、オプション名 → パス。同じ場所や、一方がもう一方の中にある組み合わせは使えない。"""
    # 大文字・小文字を区別しないファイルシステムでも、同じ場所を見つける
    resolved = [(name, Path(str(path.resolve()).casefold())) for name, path in places.items() if path is not None]
    for number, (name, path) in enumerate(resolved):
        for other_name, other in resolved[:number]:
            if path == other or path in other.parents or other in path.parents:
                raise ScopeError(f'{other_name} と重なっている', name)


def check_out(out):
    """出力先は、まだないか空のフォルダだけにする。"""
    if out.is_symlink():
        raise ScopeError('出力先がシンボリックリンク', '--out')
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


def write_report(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'xb') as file:      # 今あるファイルは上書きしない
        file.write(_json(report).encode('utf-8'))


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

def _totals(results, key):
    total = Counter()
    for result in results.values():
        total.update(result['counts'][key])
    return dict(sorted(total.items()))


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
        print(f'{label}: ' + '・'.join(f'{rule} {number}' for rule, number in _totals(results, key).items()))


def _generate(index, courses, commit, cache, reuse):
    """(変換結果, 検証を通ったファイル)"""
    def assemble(conversion):
        files = build_files(courses, conversion.results, commit)
        validate_files(index, courses, files)
        return conversion, files

    first = convert_pages(index, courses, cache, reuse)
    try:
        return assemble(first)
    except ScopeError:
        if not first.reused:
            raise
    # ハッシュまでつじつまを合わせて書き換えたキャッシュなど。教材が原因なら、変換し直しても同じエラーで止まる
    again = convert_pages(index, courses, cache)
    again.warnings = [*first.warnings, ('使い回した結果が検証を通らないので、全ページを変換し直した', 'cache')]
    return assemble(again)


def _print_changes(report):
    print(f'比較元: {report["baseline"]}' + (f'（{report["baseline_reason"]}）' if report['baseline_reason'] else ''))
    for label, key in (('ページ', 'pages'), ('節', 'sections')):
        if report[key]:
            counts = report[key]['counts']
            print(f'{label}の差分: ' + '・'.join(f'{text} {counts[status]}' for status, text in STATUSES.items()))


def build(args, commit):
    repo, site, out = Path(args.repo), Path(args.site), Path(args.out)
    cache, report_file, baseline = (Path(value) if value else None for value in (args.cache, args.report, args.baseline))
    reuse = args.mode == 'incremental'
    if reuse and cache is None:
        raise InputError('差分モードでは、キャッシュのフォルダが要る', '--cache')
    check_out(out)
    check_apart({'--site': site, '--out': out, '--cache': cache, '--report': report_file, '--baseline': baseline})
    if cache:
        check_cache(cache)
    if report_file and os.path.lexists(report_file):
        raise ScopeError('同じ名前のものがすでにある', '--report')
    previous = read_previous(baseline, args.initial)

    courses = discover_public(repo, site)
    index = SiteIndex(site, courses)
    conversion, files = _generate(index, courses, commit, cache, reuse)
    check_collisions(site, files)
    report = build_report(previous, json.loads(files[MANIFEST]), courses, stopped_courses(repo))
    reused = len(conversion.reused)
    report.update({
        'conversion': {'mode': args.mode, 'converted': len(conversion.results) - reused, 'reused': reused},
        'excluded': _totals(conversion.results, 'excluded'),
        'notes': _totals(conversion.results, 'notes'),
        'warnings': [{'rule': rule, 'target': target} for rule, target in conversion.warnings],
    })

    if cache:
        save_cache(cache, index, courses, conversion)
    write_output(out, files)
    if report_file:
        write_report(report_file, report)
    for rule, target in conversion.warnings:
        print(f'警告: {rule}：{target}', file=sys.stderr)
    _summary(courses, conversion.results)
    print(f'変換 {len(conversion.results) - reused}・再利用 {reused}')
    if report_file or baseline or args.initial:
        _print_changes(report)
    print(f'OK: {len(files)} ファイル')


def verify(args, commit):
    actual = read_output(Path(args.out))
    courses = discover_public(args.repo, args.site)
    index = SiteIndex(args.site, courses)
    results = convert_pages(index, courses).results
    files = build_files(courses, results, commit)
    validate_files(index, courses, actual)
    for file, content in files.items():
        if actual[file] != content:
            raise ScopeError('作り直した結果と一致しない', file)
    _summary(courses, results)
    print(f'OK: {len(files)} ファイル')


def run(args):
    commit = args.source_commit or head_commit(args.repo)
    if not COMMIT.fullmatch(commit):
        raise InputError('コミットの書き方が違う', '--source-commit')
    (build if args.command == 'build' else verify)(args, commit)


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
            command.add_argument('--mode', choices=('full', 'incremental'), default='full',
                                 help='full は全ページを変換する。incremental は、入力が同じページの結果を使い回す')
            command.add_argument('--scope', choices=('publish',), default='publish')
            command.add_argument('--cache', help='キャッシュのフォルダ（full では、読まずに保存だけする）')
            command.add_argument('--baseline', help='前回公開した manifest.json のファイル')
            command.add_argument('--initial', action='store_true', help='前回の版がないと確かめた、初回の公開')
            command.add_argument('--report', help='前回との差分と件数を書き出す JSON（まだないファイル）')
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
