"""ページ単位のキャッシュ。入力の指紋が同じページだけ、前に変換した結果を使い回す。

- convert_pages(index, courses, folder, reuse)：全ページの結果をそろえる。reuse でなければ、キャッシュは読まない
- save_cache(folder, index, courses, conversion)：検証を通った結果を保存し、今の一覧にないページの分を消す

保存するのは、公開してよい変換結果と、指紋・ハッシュだけ。元の HTML や、除外した内容は保存しない。
キャッシュは速くするためだけのもので、欠けても壊れても、出力は変わらない。
"""
from __future__ import annotations

import json
import os
import platform
import re
import shutil
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

import bs4
import soupsieve
import yaml

from .discover import ScopeError
from .export import _digest, convert_page, sha256
from .extract import references
from .validate import CHUNK_SCHEMA, COURSE_SCHEMA, MANIFEST_SCHEMA, TEXT, check_schema

ENTRY_NAME = re.compile(r'[0-9a-f]{64}\.json')
MARKER = 'ai-content-cache.txt'     # このコマンドが作ったフォルダの目印（識別ファイル）
MARKER_CONTENT = b'script/ai_content cache v1\n'
RESULT_SCHEMA = {
    'page': COURSE_SCHEMA['pages'][0], 'chunks': [CHUNK_SCHEMA], 'markdown': TEXT,
    'manifest': MANIFEST_SCHEMA['pages'][0], 'counts': {'excluded': {}, 'notes': {}},
}


@dataclass
class Conversion:
    results: dict = field(default_factory=dict)         # ページの ID → convert_page の結果
    fingerprints: dict = field(default_factory=dict)    # ページの ID → 入力の指紋（公開物にもレポートにも出さない）
    reused: list = field(default_factory=list)          # 使い回したページの ID
    warnings: list = field(default_factory=list)        # (規則名, 対象の ID)


# ---- 入力の指紋 ----

def converter_digest():
    """変換のコードと、結果に影響する実行環境。どれかが変われば、全ページを変換し直す。"""
    folder = Path(__file__).resolve().parent
    files = [*sorted(folder.glob('*.py')), folder / 'requirements.txt']
    return _digest({
        'files': {path.name: sha256(path.read_bytes()) for path in files},
        'python': [platform.python_implementation(), platform.python_version()],
        'packages': [bs4.__version__, soupsieve.__version__, yaml.__version__],
    })


def fingerprint(index, course, page, converter):
    """convert_page の結果を決める、すべての入力のハッシュ"""
    found = references(index, page)
    return _digest({
        'converter': converter,
        'course': [course.course_id, course.title],
        'page': asdict(page),
        'article': index.prepared(page).article_html,
        'links': [[link.kind, link.url] for link in found.links],
        'images': [[image.url, image.file and sha256((index.site / image.file).read_bytes())]
                   for image in found.images],
    })


# ---- 読む ----

def _entry_path(folder, page_id):
    return folder / f'{sha256(page_id.encode("utf-8"))}.json'


def check_cache(folder):
    """このコマンドが作ったフォルダか、空のフォルダだけを使う（保存のときに、ほかのデータを消さないため）。

    識別ファイルがあれば True、まだないか空のフォルダなら False を返す。何も書き込まない。
    """
    if folder.is_symlink():
        raise ScopeError('キャッシュがシンボリックリンク', '--cache')
    if not folder.exists():
        return False
    if not folder.is_dir():
        raise ScopeError('キャッシュがフォルダでない', '--cache')
    paths = list(folder.iterdir())
    for path in paths:
        if path.is_symlink() or not path.is_file() or not (path.name == MARKER or ENTRY_NAME.fullmatch(path.name)):
            raise ScopeError('キャッシュのフォルダに別のものがある', '--cache')
    if not paths:
        return False
    # 名前の形だけでは、ほかの用途の「64桁の16進数.json」と区別できない
    if MARKER not in [path.name for path in paths]:
        raise ScopeError('キャッシュの識別ファイルがない', '--cache')
    if (folder / MARKER).read_bytes() != MARKER_CONTENT:
        raise ScopeError('キャッシュの識別ファイルの中身が違う', '--cache')
    return True


def _load(path, page_id, key):
    """(使える結果か None, 壊れているか)"""
    try:
        entry = json.loads(path.read_bytes())
        result = entry['result']
        if entry['page_id'] != page_id or entry['result_hash'] != _digest(result):
            return None, True
        if entry['fingerprint'] != key:
            return None, False      # 古いだけ
        check_schema(result, RESULT_SCHEMA, page_id)
        numbers = [number for counts in result['counts'].values() for number in counts.values()]
        return (None, True) if any(type(number) is not int for number in numbers) else (result, False)
    except FileNotFoundError:
        return None, False
    except (OSError, ValueError, KeyError, TypeError, RecursionError, ScopeError):
        return None, True


def convert_pages(index, courses, folder=None, reuse=False):
    done = Conversion()
    converter = converter_digest() if folder else None
    for course in courses:
        for page in course.pages:
            page_id, result = page.page_id, None
            if folder:
                done.fingerprints[page_id] = fingerprint(index, course, page, converter)
            if folder and reuse:
                result, broken = _load(_entry_path(folder, page_id), page_id, done.fingerprints[page_id])
                if broken:
                    done.warnings.append(('キャッシュが壊れているので変換し直した', page_id))
            if result:
                done.reused.append(page_id)
                # 折りたたみの中だけの変更は指紋に出ないので、除外した件数は今の HTML から数える
                result['counts']['excluded'] = {**index.prepared(page).excluded, **result['counts']['excluded']}
            done.results[page_id] = result or convert_page(index, course, page)
    return done


# ---- 保存する ----

def _entry(index, page, conversion):
    result = conversion.results[page.page_id]
    current = index.prepared(page).excluded     # 使うときに数え直すので、保存しない
    counts = {'excluded': {rule: n for rule, n in result['counts']['excluded'].items() if rule not in current},
              'notes': result['counts']['notes']}
    result = {**result, 'counts': counts}
    return {'page_id': page.page_id, 'fingerprint': conversion.fingerprints[page.page_id],
            'result_hash': _digest(result), 'result': result}


def save_cache(folder, index, courses, conversion):
    """validate_files を通ったあとに呼ぶ。1件ずつ、書き終えたファイルに置き換える。"""
    if not check_cache(folder):
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / MARKER, 'xb') as file:       # 確かめたあとに、ほかの処理が作っていたら失敗する
            file.write(MARKER_CONTENT)
    work = Path(tempfile.mkdtemp(prefix='.ai-content-', dir=folder.parent))
    try:
        keep = set()
        for page in (page for course in courses for page in course.pages):
            path = _entry_path(folder, page.page_id)
            keep.add(path.name)
            if page.page_id not in conversion.reused:
                entry = json.dumps(_entry(index, page, conversion), ensure_ascii=False, sort_keys=True)
                (work / path.name).write_bytes(entry.encode('utf-8'))
                os.replace(work / path.name, path)
        for path in list(folder.iterdir()):
            if ENTRY_NAME.fullmatch(path.name) and path.name not in keep:
                path.unlink()
    finally:
        shutil.rmtree(work, ignore_errors=True)
