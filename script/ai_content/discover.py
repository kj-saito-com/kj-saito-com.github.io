"""ビルド後のサイトから、公開する教材とページの一覧を順番どおりに作る。

- discover_public：本番で公開する教材だけを、ページの一覧つきで返す
- check_preview：PR でビルドする全教材の構造を確かめ、件数だけを返す（公開の判定には使わない）

食い違いは推測で補わず、DiscoveryError で止める。メッセージには規則名と対象の ID だけを書く。
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import yaml
from bs4 import BeautifulSoup

SITE_HOST = 'kj-saito-com.github.io'
PRODUCTION_WORKFLOW = '.github/workflows/jekyll-gh-pages.yml'
PREVIEW_WORKFLOW = '.github/workflows/pages-build-check.yml'
BUILD_ACTION = 'actions/jekyll-build-pages'
# トップページと一緒に置いてある、教材ではないアプリ
NON_COURSES = frozenset({'progress'})
# 解答・講師用のページを置くフォルダ。学習用のページとしては登録させない
PRIVATE_FOLDERS = frozenset({'answers', 'teacher'})
METADATA_KEYS = ('label', 'day', 'optional', 'core', 'core_sections', 'uses')


class DiscoveryError(Exception):
    exit_code = 3

    def __init__(self, rule, target):
        super().__init__(f'{rule}：{target}')
        self.rule = rule
        self.target = target


class InputError(DiscoveryError):
    """設定・入力の不備"""
    exit_code = 2


class ScopeError(DiscoveryError):
    """公開範囲・整合性の違反"""


@dataclass(frozen=True)
class Page:
    page_id: str
    url: str        # サイト内のパス（拡張子なし。フォルダの index は末尾が /）
    file: str       # _site からの相対パス
    title: str
    phase_id: str | None
    has_answer: bool
    has_teacher_guide: bool
    metadata: dict


@dataclass(frozen=True)
class Phase:
    phase_id: str
    title: str
    page_ids: tuple


@dataclass(frozen=True)
class Counts:
    course_id: str
    learning: int
    answers: int
    teachers: int


@dataclass(frozen=True)
class Course:
    course_id: str
    title: str
    description: str
    url: str
    pages: tuple
    phases: tuple
    counts: Counts
    private_files: tuple    # 解答・講師用のページ（_site からの相対パス）。本文のリンクを除くために使う
    not_ready: tuple        # ready: false のページの ID。前回の版と比べて、公開停止と削除を区別するために使う


# ---- 入力を読む ----

class _Loader(yaml.SafeLoader):
    """同じキーが2回あるときに、あとの値で上書きせずに止める。"""

    def construct_mapping(self, node, deep=False):
        keys = [k.value for k, _ in node.value if isinstance(k, yaml.ScalarNode)]
        if len(keys) != len(set(keys)):
            raise yaml.constructor.ConstructorError(None, None, 'duplicate key', node.start_mark)
        return super().construct_mapping(node, deep)


def _read(root, relative):
    try:
        path = (root / relative).resolve(strict=True)
        path.relative_to(root.resolve())
        return path.read_text(encoding='utf-8')
    except FileNotFoundError:
        raise InputError('ファイルがない', relative) from None
    except UnicodeDecodeError:
        raise InputError('UTF-8 で読めない', relative) from None
    except ValueError:
        raise ScopeError('範囲外のファイルを指している', relative) from None


def _yaml(root, relative):
    try:
        data = yaml.load(_read(root, relative), Loader=_Loader)
    except yaml.YAMLError:
        raise InputError('YAML を読み取れない', relative) from None
    if not isinstance(data, dict):
        raise InputError('YAML の形が違う', relative)
    return data


def _soup(site, relative):
    return BeautifulSoup(_read(site, relative), 'html.parser')


def _text(data, key, target):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InputError(f'{key} が文字列でない', target)
    return value


def _flag(data, key, default, target):
    value = data.get(key, default)
    if not isinstance(value, bool):
        raise InputError(f'{key} が true / false でない', target)
    return value


def _dicts(data, key, target):
    value = data.get(key)
    if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
        raise InputError(f'{key} が一覧でない', target)
    return value


# ---- ビルドの設定 ----

def _enabled(data, target):
    """if がなければ有効、false と書いてあれば停止。ほかの条件は推測しない。"""
    if 'if' not in data:
        return True
    condition = data['if']
    if condition is False or (isinstance(condition, str)
                              and re.fullmatch(r'(\$\{\{\s*false\s*\}\}|false)', condition.strip())):
        return False
    raise ScopeError('公開条件を判定できない', target)


def read_builds(repo, workflow, check_job=True):
    """教材のフォルダ名 → ビルドが有効か。書いてある順。トップページのビルドは含めない。"""
    jobs = _yaml(repo, workflow).get('jobs')
    if not isinstance(jobs, dict):
        raise InputError('jobs がない', workflow)
    builds, roots = {}, 0
    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            raise InputError('ジョブの形が違う', job_id)
        if 'steps' not in job:
            continue
        steps = [s for s in _dicts(job, 'steps', job_id)
                 if str(s.get('uses', '')).split('@')[0] == BUILD_ACTION]
        if not steps:
            continue
        job_on = _enabled(job, job_id) if check_job else True
        for step in steps:
            options = step.get('with')
            if not isinstance(options, dict):
                raise InputError('ビルドの with がない', job_id)
            source = str(options.get('source', ''))
            destination = str(options.get('destination', ''))
            step_on = _enabled(step, source) and job_on
            if source.rstrip('/') == '.' and destination.rstrip('/') == './_site':
                if not step_on:
                    raise ScopeError('トップページのビルドが停止している', workflow)
                roots += 1
                continue
            match = re.fullmatch(r'\./([A-Za-z0-9][A-Za-z0-9_-]*)/?', source)
            if not match or destination.rstrip('/') != f'./_site/{match[1]}':
                raise ScopeError('ビルドの source と destination が対応しない', source)
            if match[1] in builds:
                raise ScopeError('ビルドが重複している', match[1])
            builds[match[1]] = step_on
    if roots != 1:
        raise ScopeError('トップページのビルドが1つでない', workflow)
    return builds


# ---- リンクとページの対応 ----

def link_path(href, base, target):
    """リンクを、サイト内の正規化したパスにする。ほかのサイトへのリンクは None。"""
    if not isinstance(href, str):
        raise InputError('リンク先がない', target)
    try:
        parts = urlsplit(href.strip())
        host = parts.hostname
        path = unquote(parts.path, errors='strict')
    except ValueError:
        raise InputError('リンクを読み取れない', target) from None
    if parts.scheme not in ('', 'http', 'https') or (parts.netloc and host != SITE_HOST):
        return None
    if not path:
        return '/' if parts.netloc else base
    # 1回戻しても % が残るもの（二重のエンコード）は、範囲の判定をすり抜けるので受け付けない
    if '%' in path or '\\' in path or any(ord(c) < 32 for c in path):
        raise ScopeError('使えない文字がパスにある', target)
    if not path.startswith('/'):
        path = base.rpartition('/')[0] + '/' + path
    result = []
    segments = path[1:].split('/')
    for number, segment in enumerate(segments, 1):
        last = number == len(segments)
        if segment == '..':
            if not result:
                raise ScopeError('範囲外のパス', target)
            result.pop()
        elif segment == '' and not last:
            raise ScopeError('空の区切りがパスにある', target)
        elif segment not in ('', '.'):
            result.append(segment)
    folder = segments[-1] in ('', '.', '..')
    return '/' + '/'.join(result) + ('/' if folder and result else '')


def _html_files(site, course_id):
    """教材の中の HTML（教材からの相対パス）。大文字・小文字は、実際のファイル名のまま。"""
    root = site / course_id
    if root.is_symlink() or not root.is_dir():
        raise InputError('ビルド結果がない', course_id)

    def stop(error):
        raise error

    files = set()
    for folder, folders, names in os.walk(root, onerror=stop):
        here = Path(folder)
        if any((here / name).is_symlink() for name in folders + names):
            raise ScopeError('ビルド結果にシンボリックリンクがある', course_id)
        files.update((here / name).relative_to(root).as_posix()
                     for name in names if name.lower().endswith(('.html', '.htm')))
    return files


class _Resolver:
    """リンクを、教材の中の実在する HTML に対応付ける。"""

    def __init__(self, course_id, files):
        self.course_id = course_id
        self.files = files

    def file(self, path, target):
        """GitHub Pages と同じ規則で探す。まだないページは、できたときの名前を返す。"""
        if path is None or not (path + '/').startswith(f'/{self.course_id}/'):
            raise ScopeError('教材の範囲外へのリンク', target)
        relative = path[len(self.course_id) + 2:]
        if not relative or relative.endswith('/'):
            candidates = [relative + 'index.html']
        elif relative.endswith('.html'):
            candidates = [relative]
        else:
            candidates = [relative + '.html', relative + '/index.html']
        found = [c for c in candidates if c in self.files]
        if len(found) > 1:
            raise ScopeError('URL に対応するページが複数ある', target)
        return (found or candidates)[0]

    def from_config(self, url, target):
        """curriculum.yml の url（baseurl を除いたパス）"""
        if not isinstance(url, str) or not url.startswith('/') or url.startswith('//') or re.search(r'[?#]', url):
            raise InputError('url の書き方が違う', target)
        return self.file(link_path(f'/{self.course_id}{url}', '/', target), target)

    def from_link(self, anchor, target):
        return self.file(link_path(anchor.get('href'), f'/{self.course_id}/', target), target)


def _page_name(file):
    return file[:-len('.html')]


def _page_url(course_id, file):
    name = _page_name(file)
    if name == 'index' or name.endswith('/index'):
        name = name[:-len('index')]
    return quote(f'/{course_id}/{name}')


# ---- 1つの教材 ----

@dataclass
class _Curriculum:
    items: dict         # 学習用のページのファイル → (項目, phase の id または None)
    phases: list        # (id, title, ファイルの一覧)
    page_files: list    # pages に書いたファイル
    excluded: dict      # 除外するファイル → 'answer'・'teacher'・'not_ready'
    links: dict         # サイドバーに出るはずのリンク（class → ファイルの一覧）


def _read_curriculum(data, resolver):
    course_id = resolver.course_id
    result = _Curriculum({}, [], [], {}, {'sidebar-link': [], 'sidebar-answer': [], 'sidebar-teacher': []})

    def register(item, ready, phase_id, listed):
        url = item.get('url')
        target = f'{course_id}{url}' if isinstance(url, str) else course_id
        file = resolver.from_config(url, target)
        _text(item, 'title', target)
        related = [(kind, resolver.from_config(item[kind], target)) for kind in ('answer', 'teacher') if kind in item]
        for kind, private in related if ready else [('not_ready', f) for f in [file, *(f for _, f in related)]]:
            if private in result.excluded:
                raise ScopeError('除外するページが重複している', target)
            if ready and private not in resolver.files:
                raise ScopeError('ページがない', f'{course_id}/{_page_name(private)}')
            result.excluded[private] = kind
        if not ready:
            return
        if file in listed:
            raise ScopeError('目次でページが重複している', target)
        listed.append(file)
        # phases と pages の両方にあるページは、phases の項目を使う
        result.items.setdefault(file, (item, phase_id))
        if phase_id is not None:
            result.links['sidebar-link'].append(file)
            for kind, private in related:
                result.links[f'sidebar-{kind}'].append(private)

    seen_ids, in_phases = set(), []
    for phase in _dicts(data, 'phases', course_id):
        phase_id = _text(phase, 'id', course_id)
        title = _text(phase, 'title', phase_id)
        if phase_id in seen_ids:
            raise ScopeError('phase の id が重複している', f'{course_id}/{phase_id}')
        seen_ids.add(phase_id)
        optional = _flag(phase, 'optional', False, phase_id)
        phase_ready = _flag(phase, 'ready', True, phase_id)
        start = len(in_phases)
        for item in _dicts(phase, 'items', phase_id):
            item_ready = _flag(item, 'ready', True, phase_id)
            if optional:
                item = {'optional': True, **item}
            register(item, phase_ready and item_ready, phase_id, in_phases)
        if in_phases[start:]:
            result.phases.append((phase_id, title, in_phases[start:]))
    if 'pages' in data:
        for item in _dicts(data, 'pages', course_id):
            register(item, _flag(item, 'ready', True, course_id), None, result.page_files)

    both = sorted(set(result.items) & set(result.excluded))
    if both:
        raise ScopeError('除外するページが学習用にも登録されている', f'{course_id}/{_page_name(both[0])}')
    return result


def _check_sidebar(top, curriculum, resolver):
    """TOP のサイドバーが、curriculum.yml と同じページを同じ順に指しているか。

    本文の一覧（phase-cards）も同じ class を使うので、nav.sidebar の中だけを見る。
    """
    for name, expected in curriculum.links.items():
        target = f'{resolver.course_id} {name}'
        actual = [resolver.from_link(a, target) for a in top.select(f'nav.sidebar a.{name}')]
        if [f for f in actual if curriculum.excluded.get(f) != 'not_ready'] != expected:
            raise ScopeError('サイドバーと curriculum.yml が一致しない', target)


def _ordered_files(top, curriculum, resolver):
    """TOP、sidebar-top、phases、pages、ヘッダーの順。2回目からの出現と、除外するページは加えない。"""
    course_id = resolver.course_id
    titles = {'index.html': None}

    def add(file, title=None):
        if file not in curriculum.excluded:
            titles[file] = titles.get(file) or title

    sidebar = [(resolver.from_link(a, f'{course_id} sidebar-top'), a)
               for a in top.select('nav.sidebar a.sidebar-top')]
    if len({file for file, _ in sidebar}) != len(sidebar):
        raise ScopeError('サイドバーでページが重複している', course_id)
    for file, anchor in sidebar:
        add(file, anchor.get_text(' ', strip=True))
    for _, _, files in curriculum.phases:
        for file in files:
            add(file)
    for file in curriculum.page_files:
        add(file)
    for anchor in top.select('nav.header-nav a'):
        target = f'{course_id} header-nav'
        if link_path(anchor.get('href'), f'/{course_id}/', target) is not None:
            add(resolver.from_link(anchor, target), anchor.get_text(' ', strip=True))
    return titles


def _check_pages(site, learning, curriculum, resolver):
    course_id = resolver.course_id
    if 'index.html' in curriculum.excluded:
        raise ScopeError('教材の TOP が除外されている', course_id)
    for file in learning:
        page_id = f'{course_id}/{_page_name(file)}'
        if file not in resolver.files:
            raise ScopeError('ページがない', page_id)
        if PRIVATE_FOLDERS & {part.lower() for part in file.split('/')[:-1]}:
            raise ScopeError('解答・講師用のページが学習用に登録されている', page_id)
        if len(_soup(site, f'{course_id}/{file}').select('article#article')) != 1:
            raise ScopeError('本文（article#article）が1つでない', page_id)
    if len({file.casefold() for file in learning}) != len(learning):
        raise ScopeError('大文字・小文字だけが違うページがある', course_id)
    unknown = sorted(resolver.files - set(learning) - set(curriculum.excluded))
    if unknown:
        raise ScopeError('目次にないページがある', f'{course_id}/{unknown[0]}')


def _inspect(repo, site, course_id):
    config_file = f'{course_id}/_config.yml'
    config = _yaml(repo, config_file)
    title = _text(config, 'title', config_file)
    description = _text(config, 'description', config_file)
    if config.get('baseurl') != f'/{course_id}':
        raise ScopeError('baseurl が教材のフォルダ名と一致しない', config_file)

    resolver = _Resolver(course_id, _html_files(site, course_id))
    curriculum = _read_curriculum(_yaml(repo, f'{course_id}/_data/curriculum.yml'), resolver)
    top = _soup(site, f'{course_id}/index.html')
    _check_sidebar(top, curriculum, resolver)
    learning = _ordered_files(top, curriculum, resolver)
    _check_pages(site, learning, curriculum, resolver)

    pages = []
    for file, link_title in learning.items():
        item, phase_id = curriculum.items.get(file, ({}, None))
        pages.append(Page(
            page_id=f'{course_id}/{_page_name(file)}',
            url=_page_url(course_id, file),
            file=f'{course_id}/{file}',
            title=item.get('title') or link_title or title,
            phase_id=phase_id,
            has_answer='answer' in item,
            has_teacher_guide='teacher' in item,
            metadata={key: item[key] for key in METADATA_KEYS if key in item},
        ))
    phases = tuple(Phase(phase_id, phase_title, tuple(f'{course_id}/{_page_name(f)}' for f in files))
                   for phase_id, phase_title, files in curriculum.phases)
    kinds = list(curriculum.excluded.values())
    counts = Counts(course_id, len(pages), kinds.count('answer'), kinds.count('teacher'))
    private = tuple(f'{course_id}/{file}' for file, kind in curriculum.excluded.items() if kind != 'not_ready')
    not_ready = tuple(f'{course_id}/{_page_name(file)}' for file, kind in curriculum.excluded.items()
                      if kind == 'not_ready')
    return Course(course_id, title, description, f'/{course_id}/', tuple(pages), phases, counts, private, not_ready)


# ---- 公開とプレビュー ----

def _linked_courses(site, stopped):
    """トップページからリンクしている教材を、出てくる順に返す。"""
    linked = []
    for anchor in _soup(site, 'index.html').select('a[href]'):
        path = link_path(anchor['href'], '/', 'トップページ')
        segments = (path or '/').strip('/').split('/')
        name = segments[0]
        if name in stopped:
            raise ScopeError('公開停止中の教材へのリンクがトップページにある', name)
        is_course_top = segments[1:] in ([], ['index.html']) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', name)
        if is_course_top and name not in NON_COURSES and name not in linked:
            linked.append(name)
    return linked


def stopped_courses(repo):
    """本番のビルドに書いてあるが、公開を止めている教材"""
    repo = Path(repo)
    return frozenset(name for name, enabled in read_builds(repo, PRODUCTION_WORKFLOW).items() if not (
        enabled and _flag(_yaml(repo, f'{name}/_data/curriculum.yml'), 'ready', True, name)))


def discover_public(repo, site):
    """本番で公開する教材を、トップページの順に返す。"""
    repo, site = Path(repo), Path(site)
    stopped = stopped_courses(repo)
    public = set(read_builds(repo, PRODUCTION_WORKFLOW)) - stopped
    linked = _linked_courses(site, stopped)
    different = sorted(public ^ set(linked))
    if different:
        raise ScopeError('本番のビルドとトップページのリンクが一致しない', '、'.join(different))
    return tuple(_inspect(repo, site, name) for name in linked)


def check_preview(repo, site):
    """PR でビルドする全教材を確かめる。公開データに使えないように、件数だけを返す。"""
    repo, site = Path(repo), Path(site)
    # ジョブの if は draft の判定なので、教材の対象には関係しない
    builds = read_builds(repo, PREVIEW_WORKFLOW, check_job=False)
    built = {name for name, enabled in builds.items() if enabled}
    courses = {path.parent.parent.name for path in repo.glob('*/_data/curriculum.yml')}
    different = sorted(built ^ courses)
    if different:
        raise ScopeError('PR のビルドと教材のフォルダが一致しない', '、'.join(different))
    return tuple(_inspect(repo, site, name).counts for name in builds if name in built)


def main(argv=None):
    parser = argparse.ArgumentParser(description='公開する教材とページを検出し、件数を表示する')
    parser.add_argument('--repo', default='.', help='リポジトリのフォルダ')
    parser.add_argument('--site', default='_site', help='Jekyll でビルドした結果のフォルダ')
    parser.add_argument('--scope', choices=('publish', 'preview-check'), default='publish')
    args = parser.parse_args(argv)
    try:
        if args.scope == 'publish':
            results = [course.counts for course in discover_public(args.repo, args.site)]
        else:
            results = check_preview(args.repo, args.site)
    except DiscoveryError as error:
        print(f'NG: {error}', file=sys.stderr)
        return error.exit_code
    except OSError as error:
        # 手元の絶対パスを出さないように、種類だけを表示する
        print(f'NG: 入出力に失敗した：{type(error).__name__}', file=sys.stderr)
        return 4
    for c in results:
        print(f'{c.course_id}: 学習用 {c.learning}・解答 {c.answers}・講師用 {c.teachers}')
    print(f'合計 {len(results)} 教材: 学習用 {sum(c.learning for c in results)}'
          f'・解答 {sum(c.answers for c in results)}・講師用 {sum(c.teachers for c in results)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
