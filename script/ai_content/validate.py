"""出力の検証。ファイルの過不足・データの型・ID の参照・リンク・ハッシュ・除外した文の漏れを確かめる。

保存しておいた変換結果を使い回したときも、書き出す前に必ず通す。
エラーには規則名と、ファイル・項目・ページの ID だけを出し、本文は出さない。
"""
from __future__ import annotations

import json
import re
from pathlib import PurePosixPath
from urllib.parse import quote, unquote

from .discover import ScopeError, _soup
from .export import (CATALOG, ITEM_LISTS, MANIFEST, PAGE_KINDS, ROOT_LLMS, SITE_URL, chunks_file, course_file,
                     file_records, file_url, llms_file, markdown_file, page_hash, sha256)
from .extract import DYNAMIC_CHOICE_TEXT, EXCLUDE_RULES, HIDDEN_STYLE, SIM_TEXT, _escape

# ---- データの型 ----
# 辞書＝必須の項目（ほかの項目があってもよい）、[型]＝一覧、集合＝決まった値、正規表現＝全体が一致する文字列、
# 型の組＝どれか

VERSION = re.compile(r'1\.\d+')
TEXT = re.compile(r'[\s\S]*\S[\s\S]*')
URL_PATH = re.compile(r'/(?!/)\S*')
HASH = re.compile(r'[0-9a-f]{64}')
COMMIT = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')


def _item_schema(kind):
    return {f'{kind}_id': TEXT, 'section_id': TEXT, 'source_kind': {'heading', 'choice', 'markup'}, 'chunk_ids': [TEXT]}


CATALOG_SCHEMA = {
    'schema_version': VERSION,
    'courses': [{'id': TEXT, 'title': TEXT, 'url': URL_PATH, 'course_url': URL_PATH, 'chunks_url': URL_PATH,
                 'llms_url': URL_PATH}],
}
COURSE_SCHEMA = {
    'schema_version': VERSION, 'course_id': TEXT, 'title': TEXT,
    'phases': [{'id': TEXT, 'title': TEXT, 'page_ids': [TEXT]}],
    'pages': [{
        'page_id': TEXT, 'title': TEXT, 'kind': PAGE_KINDS, 'source_url': URL_PATH, 'markdown_url': URL_PATH,
        'has_answer': bool, 'has_teacher_guide': bool, 'metadata': {},
        'sections': [{'section_id': TEXT, 'anchor': (str, type(None)), 'heading_path': [str], 'chunk_ids': [TEXT]}],
        **{name: [_item_schema(kind)] for kind, name in ITEM_LISTS.items()},
    }],
}
CHUNK_SCHEMA = {
    'schema_version': VERSION, 'course_id': TEXT, 'page_id': TEXT, 'section_id': TEXT, 'chunk_id': TEXT,
    'heading_path': [str], 'kind': {'text', 'mixed', *ITEM_LISTS}, 'source_url': URL_PATH, 'content': TEXT,
    'content_hash': HASH,
}
MANIFEST_SCHEMA = {
    'schema_version': VERSION, 'source_commit': COMMIT, 'generator_version': TEXT,
    'files': [{'path': TEXT, 'sha256': HASH, 'bytes': int}],
    'pages': [{'page_id': TEXT, 'content_hash': HASH,
               'sections': [{'section_id': TEXT, 'content_hash': HASH, 'order': int}]}],
}


def check_schema(value, schema, target):
    if isinstance(schema, dict):
        valid = isinstance(value, dict)
        for key, child in schema.items() if valid else ():
            if key not in value:
                raise ScopeError('必須の項目がない', f'{target}.{key}')
            check_schema(value[key], child, f'{target}.{key}')
    elif isinstance(schema, list):
        valid = isinstance(value, list)
        for number, child in enumerate(value if valid else ()):
            check_schema(child, schema[0], f'{target}[{number}]')
    elif isinstance(schema, (set, frozenset)):
        valid = isinstance(value, str) and value in schema
    elif isinstance(schema, re.Pattern):
        valid = isinstance(value, str) and schema.fullmatch(value) is not None
    else:
        valid = type(value) in (schema if isinstance(schema, tuple) else (schema,))
    if not valid:
        raise ScopeError('値の型が違う', target)


def _load(text, schema, target):
    try:
        data = json.loads(text)
    except ValueError:
        raise ScopeError('JSON を読み取れない', target) from None
    check_schema(data, schema, target)
    return data


# ---- 共通の確認 ----

def _require(condition, rule, target):
    if not condition:
        raise ScopeError(rule, target)


def _unique(ids, target):
    seen = set()
    for name in ids:
        _require(name not in seen, 'ID が重複している', name if isinstance(name, str) else target)
        seen.add(name)


def _decode(path, content):
    try:
        text = content.decode('utf-8')
    except UnicodeDecodeError:
        raise ScopeError('UTF-8 で読めない', path) from None
    _require('\r' not in text and text.endswith('\n'), '改行が LF でないか、末尾に改行がない', path)
    return text


# ---- Markdown のリンクと、除外した文 ----

# 文の中の \` を先に読み飛ばす。コードは、同じ数のバッククォートで閉じる（コードブロックも同じ）
CODE = re.compile(r'\\`|(`+)(?!`).*?(?<!`)\1(?!`)', re.S)
LINK = re.compile(r'(?<!\\)\]\(((?:/|https?:)[^()\s]*)\)')
IMAGE_SUFFIXES = {'.svg', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.avif'}
EXCLUDED = ', '.join([*EXCLUDE_RULES.values(), '[data-sim]'])
LEAK_LENGTH = 15        # これより短い文は、ふつうの言葉と区別できない


def _check_links(index, page, text):
    for url in LINK.findall(CODE.sub('', text)):
        if url.startswith(f'{SITE_URL}/'):
            url = url[len(SITE_URL):]
        link = index.link(url, page)
        if link.url == url:
            continue
        is_image = link.kind == 'text' and PurePosixPath(unquote(url)).suffix.lower() in IMAGE_SUFFIXES
        image = index.image(url, page) if is_image else None
        _require(image and image.url == url, 'リンク先が公開範囲にない', page.page_id)


def _squeeze(text):
    return ''.join(text.split())


def _check_leaks(index, course, page, text):
    """元の HTML で除外する要素の中にだけある文が、Markdown に出ていないか。"""
    body = _soup(index.site, page.file).select_one('article#article')
    elements = [*body.select(EXCLUDED), *body.find_all(style=HIDDEN_STYLE)]
    hidden = {str(string) for element in elements for string in element.find_all(string=True)}
    for element in elements:
        element.extract()
    shown = _squeeze(' '.join([body.get_text(), page.title, course.title, SIM_TEXT, DYNAMIC_CHOICE_TEXT,
                               *(img.get('alt') or '' for img in body.select('img'))]))
    output = _squeeze(text)
    for string in hidden:
        plain = _squeeze(string)
        if len(plain) >= LEAK_LENGTH and plain not in shown:
            _require(plain not in output and _squeeze(_escape(string)) not in output,
                     '除外した文が出力にある', page.page_id)


# ---- 教材ごとの確認 ----

def _check_page(index, course, page, entry, chunks, text):
    """chunks は、このページのチャンク。text は Markdown"""
    target = page.page_id
    expected = {'title': page.title, 'source_url': page.url, 'markdown_url': file_url(markdown_file(page)),
                'has_answer': page.has_answer, 'has_teacher_guide': page.has_teacher_guide}
    _require(all(entry[key] == value for key, value in expected.items()), 'ページの情報が目次と一致しない', target)

    sections = {section['section_id']: section for section in entry['sections']}
    anchors = index.prepared(page).anchors
    for name, section in sections.items():
        _require(name.startswith(f'{target}#'), '節の ID がページと一致しない', name)
        _require(section['anchor'] is None or section['anchor'] in anchors, '見出しの ID が元のページにない', name)
    _require([chunk['chunk_id'] for chunk in chunks]
             == [name for section in entry['sections'] for name in section['chunk_ids']],
             'チャンクの参照が一致しない', target)

    position = 0
    for chunk in chunks:
        name = chunk['chunk_id']
        section = sections.get(chunk['section_id'])
        _require(section and name in section['chunk_ids'], 'チャンクの節が違う', name)
        fragment = f'#{quote(section["anchor"])}' if section['anchor'] else ''
        _require(chunk['course_id'] == course.course_id and chunk['heading_path'] == section['heading_path']
                 and chunk['source_url'] == page.url + fragment, 'チャンクの出典が違う', name)
        _require(chunk['content_hash'] == sha256(chunk['content'].encode('utf-8')), 'ハッシュが一致しない', name)
        position = text.find(chunk['content'], position)
        _require(position >= 0, 'チャンクの本文が Markdown にない', name)
        position += len(chunk['content'])

    for kind, list_name in ITEM_LISTS.items():
        for item in entry[list_name]:
            name = item[f'{kind}_id']
            section = sections.get(item['section_id'])
            _require(section and name.startswith(f'{item["section_id"]}/{kind}/'), '出典の節がない', name)
            _require(item['chunk_ids'] and set(item['chunk_ids']) <= set(section['chunk_ids']),
                     '出典のチャンクがない', name)
    _check_links(index, page, text)
    _check_leaks(index, course, page, text)


def _check_course(index, course, texts):
    """検証した pages（course.json の項目）を返す。"""
    path = course_file(course)
    data = _load(texts[path], COURSE_SCHEMA, path)
    _require((data['course_id'], data['title']) == (course.course_id, course.title), '教材の情報が一致しない', path)
    _require([entry['page_id'] for entry in data['pages']] == [page.page_id for page in course.pages],
             'ページの一覧が一致しない', path)
    _require([(phase['id'], phase['title'], phase['page_ids']) for phase in data['phases']]
             == [(phase.phase_id, phase.title, list(phase.page_ids)) for phase in course.phases],
             'phase の一覧が一致しない', path)
    _unique((section['section_id'] for entry in data['pages'] for section in entry['sections']), path)
    for kind, name in ITEM_LISTS.items():
        _unique((item[f'{kind}_id'] for entry in data['pages'] for item in entry[name]), path)

    path = chunks_file(course)
    chunks = [_load(line, CHUNK_SCHEMA, f'{path}:{number}')
              for number, line in enumerate(texts[path].split('\n')[:-1], 1)]
    _unique((chunk['chunk_id'] for chunk in chunks), path)
    # ページごとにまとめて並んでいて、一覧にないページのチャンクがないこと
    grouped = {page.page_id: [chunk for chunk in chunks if chunk['page_id'] == page.page_id] for page in course.pages}
    _require([chunk for members in grouped.values() for chunk in members] == chunks, 'チャンクの順番が違う', path)
    for page, entry in zip(course.pages, data['pages']):
        _check_page(index, course, page, entry, grouped[page.page_id], texts[markdown_file(page)])

    links = LINK.findall(texts[llms_file(course)])
    _require(sorted(links) == sorted(SITE_URL + entry['markdown_url'] for entry in data['pages']),
             '目次のリンクが一致しない', llms_file(course))
    return data['pages']


# ---- 全体 ----

def _check_manifest(files, text, entries):
    manifest = _load(text, MANIFEST_SCHEMA, MANIFEST)
    _require([page['page_id'] for page in manifest['pages']] == [entry['page_id'] for entry in entries],
             'ページの一覧が一致しない', MANIFEST)
    for page, entry in zip(manifest['pages'], entries):
        _require([(section['section_id'], section['order']) for section in page['sections']]
                 == [(section['section_id'], order) for order, section in enumerate(entry['sections'], 1)],
                 '節の一覧が一致しない', page['page_id'])
        hashes = [(section['section_id'], section['content_hash']) for section in page['sections']]
        _require(page['content_hash'] == page_hash(entry, hashes), 'ハッシュが一致しない', page['page_id'])
    _require(manifest['files'] == file_records(files), 'ファイルのハッシュが一致しない', MANIFEST)


def validate_files(index, courses, files):
    """files は、パス → バイト列。図の中身のハッシュは、もう一度変換して比べるとき（verify）に確かめる。"""
    expected = {ROOT_LLMS, CATALOG, MANIFEST}
    for course in courses:
        expected |= {llms_file(course), course_file(course), chunks_file(course), *map(markdown_file, course.pages)}
    for rule, different in (('ファイルが足りない', expected - set(files)), ('余分なファイルがある', set(files) - expected)):
        _require(not different, rule, min(different, default=''))
    texts = {path: _decode(path, files[path]) for path in sorted(files)}

    catalog = _load(texts[CATALOG], CATALOG_SCHEMA, CATALOG)
    keys = ('id', 'title', 'url', 'course_url', 'chunks_url', 'llms_url')
    _require([tuple(entry[key] for key in keys) for entry in catalog['courses']]
             == [(course.course_id, course.title, course.url,
                  *(file_url(file(course)) for file in (course_file, chunks_file, llms_file))) for course in courses],
             '教材の一覧が一致しない', CATALOG)
    _require(LINK.findall(texts[ROOT_LLMS]) == [SITE_URL + file_url(llms_file(course)) for course in courses],
             '目次のリンクが一致しない', ROOT_LLMS)
    entries = [entry for course in courses for entry in _check_course(index, course, texts)]
    _check_manifest(files, texts[MANIFEST], entries)
