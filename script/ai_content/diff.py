"""前回公開した manifest.json と今回の manifest.json を、節とページの単位で比べる。

- read_previous(path, initial)：比較元を読む。通信はしない。使えないときは、理由をつけて「比較不能」にする
- build_report(previous, manifest, courses, stopped)：CI 用のレポート。ID・分類・件数だけで、本文は入れない

キャッシュとは関係なく、公開した内容どうしだけを比べる。結果は公開物に入れない。
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass

from .discover import InputError, ScopeError
from .validate import MANIFEST_SCHEMA, _load, _require, _unique

REPORT_VERSION = '1.0'
STATUSES = {'added': '追加', 'changed': '変更', 'reordered': '順序変更', 'removed': '削除',
            'withdrawn': '公開停止', 'unchanged': '変更なし'}


@dataclass(frozen=True)
class Previous:
    baseline: str               # compared（比べた）・initial（初回）・unavailable（比較不能）
    reason: str | None = None   # 比較不能の理由：not_given・missing・unreadable・invalid
    manifest: dict | None = None


# ---- 比較元 ----

def _parse(content):
    manifest = _load(content, MANIFEST_SCHEMA, '--baseline')
    json.dumps(manifest, ensure_ascii=False).encode('utf-8')    # レポートに書けない文字があれば ValueError
    _unique((page['page_id'] for page in manifest['pages']), '--baseline')
    for page in manifest['pages']:
        sections = page['sections']
        _unique((section['section_id'] for section in sections), '--baseline')
        _require(all(section['section_id'].startswith(f'{page["page_id"]}#') for section in sections)
                 and [section['order'] for section in sections] == list(range(1, len(sections) + 1)),
                 '節の一覧が正しくない', '--baseline')
    return manifest


def read_previous(path, initial=False):
    if path is not None and path.is_symlink():
        raise ScopeError('比較元がシンボリックリンク', '--baseline')
    if initial:
        if path is not None and os.path.lexists(path):
            raise InputError('初回の指定なのに比較元がある', '--initial')
        return Previous('initial')
    if path is None:
        return Previous('unavailable', 'not_given')
    try:
        return Previous('compared', manifest=_parse(path.read_bytes()))
    except FileNotFoundError:
        return Previous('unavailable', 'missing')
    except OSError:
        return Previous('unavailable', 'unreadable')
    except (ScopeError, ValueError, RecursionError):
        return Previous('unavailable', 'invalid')


# ---- 比べる ----

def _classify(old, new, is_withdrawn):
    """old・new は、並び順どおりの ID → ハッシュ。順番は、両方にある ID の間の並びだけで比べる。"""
    before, after = [name for name in old if name in new], [name for name in new if name in old]
    moved = {name for name, other in zip(after, before) if name != other}
    found = {status: [] for status in STATUSES}
    for name, value in new.items():
        if name not in old:
            status = 'added'
        elif old[name] != value:
            status = 'changed'
        else:
            status = 'reordered' if name in moved else 'unchanged'
        found[status].append(name)
    for name in old:
        if name not in new:
            found['withdrawn' if is_withdrawn(name) else 'removed'].append(name)
    return found


def _listing(found):
    """変更のないものは、件数だけにする。"""
    return {'counts': {status: len(names) for status, names in found.items()},
            **{status: names for status, names in found.items() if status != 'unchanged'}}


def compare(old, new, is_withdrawn):
    """old・new は manifest.json の pages。is_withdrawn は、ページの ID → 公開停止か（False なら削除）"""
    pages = _classify(*({page['page_id']: page['content_hash'] for page in side} for side in (old, new)), is_withdrawn)
    old_sections, new_sections = (
        {page['page_id']: {section['section_id']: section['content_hash'] for section in page['sections']}
         for page in side} for side in (old, new))
    sections = {status: [] for status in STATUSES}
    # 節の順番はページの中だけで比べる（ページの並べ替えを、節の並べ替えと数えない）
    for page_id in dict.fromkeys([*new_sections, *old_sections]):
        found = _classify(old_sections.get(page_id, {}), new_sections.get(page_id, {}),
                          lambda _, page_id=page_id: is_withdrawn(page_id))
        for status, names in found.items():
            sections[status] += names
    return {'pages': _listing(pages), 'sections': _listing(sections)}


def _without_index(page_id):
    """準備中のページは HTML がないことがあり、`setup` と `setup/index` を区別できないので、そろえて比べる。"""
    return page_id[:-len('/index')] if page_id.endswith('/index') else page_id


def withdrawal(courses, stopped):
    """stopped は、本番で公開を止めている教材"""
    not_ready = {_without_index(page_id) for course in courses for page_id in course.not_ready}
    return lambda page_id: page_id.partition('/')[0] in stopped or _without_index(page_id) in not_ready


def build_report(previous, manifest, courses, stopped):
    def version(data):
        return data and {key: data[key] for key in ('source_commit', 'generator_version')}

    old, changes = previous.manifest, {'pages': None, 'sections': None}
    if previous.baseline != 'unavailable':
        changes = compare(old['pages'] if old else [], manifest['pages'], withdrawal(courses, stopped))
    return {
        'report_version': REPORT_VERSION,
        'baseline': previous.baseline,
        'baseline_reason': previous.reason,
        'previous': version(old),
        'current': version(manifest),
        # true なら、教材を直していなくても、変換の決まりの変更で差が出ていることがある
        'generator_changed': old and old['generator_version'] != manifest['generator_version'],
        **changes,
    }
