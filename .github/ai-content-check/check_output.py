"""AI 向けの学習データを、全件と差分で作った結果の件数を確かめて、Actions の summary に出す。

使い方（リポジトリ直下で。作り方は pages-build-check.yml）：
    python3 .github/ai-content-check/check_output.py 作業フォルダ

作業フォルダの full.json・incremental.json（レポート）と、incremental/（出力）・cache/ を読む。

- 入力が同じなので、差分では全ページを使い回し、全件の結果からの変更が0件であること
- 公開停止中の教材の ID と URL が、出力とキャッシュにないこと

ファイルの中身が全件と同じことは、このあとの diff と verify で確かめる。
表示するのは、数値と、このファイルに書いた固定の名前だけ。
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from script.ai_content.diff import STATUSES  # noqa: E402
from script.ai_content.discover import stopped_courses  # noqa: E402

EXCLUDED = {'details': '折りたたみ', 'conditional': '条件つきの表示', 'hidden': '非表示', 'css_hidden': 'CSS で非表示',
            'not_text': '本文でない要素', 'sim': '操作画面', 'private_link': '解答・講師用へのリンク'}


def check_reports(full, incremental):
    """合わなかった規則の一覧"""
    pages = full['conversion']['converted']
    unchanged = incremental['baseline'] == 'compared' and all(
        number == 0 for key in ('pages', 'sections')
        for status, number in incremental[key]['counts'].items() if status != 'unchanged')
    rules = {
        '全件で、全ページを変換していない': full['conversion'] == {'mode': 'full', 'converted': pages, 'reused': 0} and pages > 0,
        '差分で、全ページを使い回していない':
            incremental['conversion'] == {'mode': 'incremental', 'converted': 0, 'reused': pages},
        '全件の結果から変更がある': unchanged,
        '除外・未検出の件数が、全件と差分で違う':
            all(full[key] == incremental[key] for key in ('excluded', 'notes')),
        '警告がある': not full['warnings'] and not incremental['warnings'],
    }
    return [rule for rule, passed in rules.items() if not passed]


def has_stopped_course(work, stopped):
    """公開停止中の教材の ID（name/…）か URL（/name）が、出力とキャッシュにあるか"""
    if not stopped:
        return False
    names = '|'.join(map(re.escape, sorted(stopped)))
    pattern = re.compile(rf'(?<![\w-])(?:{names})/|/(?:{names})(?![\w-])'.encode())
    for folder in (work / 'incremental', work / 'cache'):
        for path in folder.rglob('*'):
            if path.is_file() and (pattern.search(f'/{path.relative_to(folder).as_posix()}'.encode())
                                   or pattern.search(path.read_bytes())):
                return True
    return False


def summary(full, incremental, files):
    rows = [('出力ファイル', files)]
    for label, report in (('全件', full), ('差分', incremental)):
        rows += [(f'{label}：変換したページ', report['conversion']['converted']),
                 (f'{label}：使い回したページ', report['conversion']['reused']),
                 (f'{label}：警告', len(report['warnings']))]
    for label, key in (('ページ', 'pages'), ('節', 'sections')):
        if incremental[key]:
            rows += [(f'全件の結果と比べた{label}：{text}', incremental[key]['counts'][status])
                     for status, text in STATUSES.items()]
    excluded = incremental['excluded']
    rows.append(('除外：合計', sum(excluded.values())))
    rows += [(f'除外：{label}', excluded.get(rule, 0)) for rule, label in EXCLUDED.items()]
    rows.append(('除外：その他', sum(number for rule, number in excluded.items() if rule not in EXCLUDED)))
    rows.append(('未検出など：合計', sum(incremental['notes'].values())))
    return '\n'.join(['### AI 向けの学習データ', '', '| 項目 | 件数 |', '|---|---:|',
                      *(f'| {label} | {number:d} |' for label, number in rows), ''])


def main(argv=None):
    parser = argparse.ArgumentParser(description='全件と差分の件数を確かめて、summary に出す')
    parser.add_argument('work', type=Path, help='生成に使った作業フォルダ')
    parser.add_argument('--repo', type=Path, default=REPO, help='リポジトリのフォルダ')
    args = parser.parse_args(argv)

    full, incremental = (json.loads((args.work / f'{name}.json').read_text(encoding='utf-8'))
                         for name in ('full', 'incremental'))
    files = sum(path.is_file() for path in (args.work / 'incremental').rglob('*'))
    text = summary(full, incremental, files)
    print(text)
    # 件数が合わないときも、原因を調べられるように、判定の前に書く
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as file:
            file.write(text + '\n')

    problems = check_reports(full, incremental)
    if has_stopped_course(args.work, stopped_courses(args.repo)):
        problems.append('公開停止中の教材が、出力かキャッシュにある')
    for rule in problems:
        print(f'NG: {rule}', file=sys.stderr)
    if problems:
        return 3
    print('OK: 差分は全ページを使い回し、公開停止中の教材は入っていない')
    return 0


if __name__ == '__main__':
    sys.exit(main())
