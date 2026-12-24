"""抽出した本文から、AI 向けの目次・Markdown・検索データを作る。ファイルには書き出さない。

- convert_page(index, course, page)：1ページ分の結果。JSON にできる値だけなので、ページ単位で保存して使い回せる
- build_files(courses, results, source_commit)：全ページの結果から、全ファイル（パス → バイト列）を組み立てる

同じ入力からは、いつも同じバイト列を作る。生成日時や手元のパスは入れない。
"""
from __future__ import annotations

import hashlib
import json
from urllib.parse import quote

from .discover import SITE_HOST, ScopeError
from .extract import _alt, _escape, extract_page

SCHEMA_VERSION = '1.0'
GENERATOR_VERSION = '1.0.0'     # 変換の決まりを変えたら上げる
CHUNK_SIZE = 1200               # チャンクの文字数の目安
SITE_URL = f'https://{SITE_HOST}'
SITE_TITLE = '社内エンジニア教育の教材'
SITE_SUMMARY = ('新人〜若手のエンジニア向けの教材です。教材ごとの目次から、各ページの Markdown を開けます。'
                '折りたたみの中の解答と、講師用の資料は含みません。')

ROOT_LLMS = 'llms.txt'
CATALOG = 'ai/catalog.json'
MANIFEST = 'ai/manifest.json'

# 候補の種類 → course.json の項目名
ITEM_LISTS = {'objective': 'objectives', 'exercise': 'exercises', 'check': 'checks'}
KIND_OF_NAME = {'index': 'overview', 'guide': 'guide', 'setup': 'setup', 'spec': 'specification'}
PAGE_KINDS = frozenset({*KIND_OF_NAME.values(), 'reference', 'lesson'})


# ---- 出力先 ----

def llms_file(course):
    return f'{course.course_id}/llms.txt'


def course_file(course):
    return f'{course.course_id}/ai/course.json'


def chunks_file(course):
    return f'{course.course_id}/ai/chunks.jsonl'


def markdown_file(page):
    course_id, _, name = page.page_id.partition('/')
    return f'{course_id}/ai/{name}.md'


def file_url(file):
    return quote(f'/{file}')


# ---- ハッシュ ----

def sha256(content):
    return hashlib.sha256(content).hexdigest()


def _digest(data):
    """キーの昇順・余分な空白なしの JSON のハッシュ"""
    return sha256(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))


def page_hash(entry, section_hashes):
    """entry は course.json の pages の1件、section_hashes は本文順の (節の ID, 節のハッシュ)"""
    keys = ('page_id', 'title', 'kind', 'source_url', 'has_answer', 'has_teacher_guide')
    return _digest({**{key: entry[key] for key in keys},
                    'sections': [{'section_id': name, 'section_hash': value} for name, value in section_hashes]})


# ---- 1ページの変換 ----

def _page_kind(page):
    name = page.page_id.partition('/')[2]
    if name.endswith('/index'):
        name = name[:-len('/index')]
    return KIND_OF_NAME.get(name.rpartition('/')[2]) or ('lesson' if page.phase_id else 'reference')


def _split(blocks):
    """目安の文字数に収まる間は同じチャンクに詰める。1つの単位は、目安を超えても分けない。"""
    groups, size = [], 0
    for number, block in enumerate(blocks):
        if groups and size + 2 + len(block) <= CHUNK_SIZE:
            groups[-1].append(number)
            size += 2 + len(block)
        else:
            groups.append([number])
            size = len(block)
    return groups


def _image_record(index, image):
    content = None if image.file is None else sha256((index.site / image.file).read_bytes())
    return {'url': image.url, 'sha256': content}


def _markdown(course, page, sections):
    parts = [f'> 教材：{_escape(course.title)}  \n> 元ページ：[{_alt(page.title)}]({SITE_URL}{page.url})']
    if not any(section.level == 1 for section in sections):
        parts.append(f'# {_escape(page.title)}')
    for section in sections:
        if section.level:
            parts.append(f'{"#" * section.level} {_escape(section.heading_path[-1])}'.rstrip())
        parts += section.blocks
    return '\n\n'.join(parts) + '\n'


def convert_page(index, course, page):
    """結果は、本文・画像・リンク先の公開判定のほかに、course の ID と題名、page の全項目で決まる。"""
    extracted = extract_page(index, page)
    items = {kind: getattr(extracted, name) for kind, name in ITEM_LISTS.items()}
    kinds_of = {}       # (節の ID, ブロックの番号) → 候補の種類
    for kind, found in items.items():
        for item in found:
            for number in item.block_indexes:
                kinds_of.setdefault((item.section_id, number), set()).add(kind)

    sections, chunks, hashes, chunk_of = [], [], [], {}
    for section in extracted.sections:
        records = []
        for order, numbers in enumerate(_split(section.blocks), 1):
            chunk_id = f'{section.section_id}~{order}'
            kinds = set()
            for number in numbers:
                chunk_of[section.section_id, number] = chunk_id
                kinds |= kinds_of.get((section.section_id, number), {'text'})
            content = '\n\n'.join(section.blocks[number] for number in numbers)
            records.append({
                'schema_version': SCHEMA_VERSION,
                'course_id': course.course_id,
                'page_id': page.page_id,
                'section_id': section.section_id,
                'chunk_id': chunk_id,
                'heading_path': list(section.heading_path),
                'kind': kinds.pop() if len(kinds) == 1 else 'mixed',
                'source_url': section.source_url,
                'content': content,
                'content_hash': sha256(content.encode('utf-8')),
            })
        chunks += records
        outline = {'section_id': section.section_id, 'anchor': section.anchor,
                   'heading_path': list(section.heading_path)}
        sections.append({**outline, 'chunk_ids': [record['chunk_id'] for record in records]})
        hashes.append((section.section_id, _digest({
            **outline,
            'chunks': [{key: record[key] for key in ('chunk_id', 'kind', 'content_hash')} for record in records],
            'images': [_image_record(index, image) for image in section.images],
        })))

    entry = {
        'page_id': page.page_id,
        'title': page.title,
        'kind': _page_kind(page),
        'source_url': page.url,
        'markdown_url': file_url(markdown_file(page)),
        'has_answer': page.has_answer,
        'has_teacher_guide': page.has_teacher_guide,
        'metadata': page.metadata,
        'sections': sections,
    }
    for kind, found in items.items():
        entry[ITEM_LISTS[kind]] = [{
            f'{kind}_id': item.item_id,
            'section_id': item.section_id,
            'source_kind': item.source_kind,
            'chunk_ids': list(dict.fromkeys(chunk_of[item.section_id, number] for number in item.block_indexes)),
        } for item in found]
    return {
        'page': entry,
        'chunks': chunks,
        'markdown': _markdown(course, page, extracted.sections),
        'manifest': {
            'page_id': page.page_id,
            'content_hash': page_hash(entry, hashes),
            'sections': [{'section_id': name, 'content_hash': value, 'order': order}
                         for order, (name, value) in enumerate(hashes, 1)],
        },
        # 公開物には入れない。件数の報告に使う
        'counts': {'excluded': extracted.excluded, 'notes': extracted.notes},
    }


# ---- 全体の組み立て ----

def _json(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n'


def _json_line(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False) + '\n'


def _one_line(text):
    return _escape(' '.join(text.split()))


def _link(title, file):
    return f'- [{_alt(title)}]({SITE_URL}{file_url(file)})'


def _root_llms(courses):
    links = [f'{_link(course.title, llms_file(course))}: {_one_line(course.description)}' for course in courses]
    return '\n'.join([f'# {SITE_TITLE}', '', f'> {SITE_SUMMARY}', '', '## 教材', '', *links]) + '\n'


def _course_llms(course):
    def link(page):
        day = page.metadata.get('day')
        label = page.metadata.get('label') or (f'Day {day}' if day is not None else '')
        return _link(f'{label} {page.title}'.strip(), markdown_file(page))

    pages = {page.page_id: page for page in course.pages}
    groups = [('補助資料', [page for page in course.pages if page.phase_id is None])]
    groups += [(phase.title, [pages[page_id] for page_id in phase.page_ids]) for phase in course.phases]
    lines = [f'# {_escape(course.title)}', '', f'> {_one_line(course.description)}']
    for title, members in groups:
        lines += ['', f'## {_escape(title)}', '', *map(link, members)]
    return '\n'.join(lines) + '\n'


def _course_json(course, results):
    return _json({
        'schema_version': SCHEMA_VERSION,
        'course_id': course.course_id,
        'title': course.title,
        'pages': [results[page.page_id]['page'] for page in course.pages],
        'phases': [{'id': phase.phase_id, 'title': phase.title, 'page_ids': list(phase.page_ids)}
                   for phase in course.phases],
    })


def _catalog(courses):
    return _json({'schema_version': SCHEMA_VERSION, 'courses': [{
        'id': course.course_id,
        'title': course.title,
        'url': course.url,
        'course_url': file_url(course_file(course)),
        'chunks_url': file_url(chunks_file(course)),
        'llms_url': file_url(llms_file(course)),
    } for course in courses]})


def file_records(files):
    """manifest.json の files。自分自身のハッシュは書けないので、manifest.json は除く。"""
    return [{'path': path, 'sha256': sha256(files[path]), 'bytes': len(files[path])}
            for path in sorted(files) if path != MANIFEST]


def build_files(courses, results, source_commit):
    """results は、ページの ID → convert_page の結果。並びは courses に従うので、変換した順は影響しない。"""
    files, names = {}, set()

    def add(path, text):
        if path.casefold() in names:
            raise ScopeError('出力するファイルの名前が衝突している', path)
        names.add(path.casefold())
        files[path] = text.encode('utf-8')

    add(ROOT_LLMS, _root_llms(courses))
    add(CATALOG, _catalog(courses))
    for course in courses:
        add(llms_file(course), _course_llms(course))
        add(course_file(course), _course_json(course, results))
        add(chunks_file(course), ''.join(_json_line(chunk) for page in course.pages
                                         for chunk in results[page.page_id]['chunks']))
        for page in course.pages:
            add(markdown_file(page), results[page.page_id]['markdown'])
    add(MANIFEST, _json({
        'schema_version': SCHEMA_VERSION,
        'source_commit': source_commit,
        'generator_version': GENERATOR_VERSION,
        'files': file_records(files),
        'pages': [results[page.page_id]['manifest'] for course in courses for page in course.pages],
    }))
    return files
