#!/usr/bin/env python3
"""演習の雛形（exercises）のテスト結果が、想定どおりであることを確かめる。

使い方: python3 check_exercise_results.py <surefire-reports ディレクトリ> <想定する失敗の一覧ファイル>

Surefire の結果（TEST-*.xml）を読み、次のすべてを満たせば成功:
- 失敗（failure）したテストが、一覧ファイルに書いたテストとちょうど同じ（多くても少なくてもだめ）
- エラー（error）とスキップ（skipped）が0件
- 一覧ファイルに書いたテストが、すべて実行されている
"""
import glob
import os
import sys
import xml.etree.ElementTree as ET


def main(report_dir, expected_file):
    expected = {l.strip() for l in open(expected_file, encoding='utf-8')
                if l.strip() and not l.lstrip().startswith('#')}
    reports = sorted(glob.glob(os.path.join(report_dir, 'TEST-*.xml')))
    if not reports:
        print(f'NG: テスト結果がない: {report_dir}')
        return 1

    ran, failed, errored, skipped = set(), set(), set(), set()
    for path in reports:
        for case in ET.parse(path).getroot().iter('testcase'):
            name = f"{case.get('classname')}.{case.get('name')}"
            ran.add(name)
            if case.find('failure') is not None:
                failed.add(name)
            if case.find('error') is not None:
                errored.add(name)
            if case.find('skipped') is not None:
                skipped.add(name)

    print(f'実行したテスト: {len(ran)} 件 / 失敗: {len(failed)} 件 / エラー: {len(errored)} 件 / スキップ: {len(skipped)} 件')
    problems = []
    for n in sorted(expected - ran):
        problems.append(f'想定していたテストが実行されていない: {n}')
    for n in sorted(expected - failed - (expected - ran)):
        problems.append(f'失敗するはずのテストが成功した（雛形が完成している？）: {n}')
    for n in sorted(failed - expected):
        problems.append(f'失敗してはいけないテストが失敗した（雛形が壊れている？）: {n}')
    for n in sorted(errored):
        problems.append(f'エラーになったテスト: {n}')
    for n in sorted(skipped):
        problems.append(f'スキップされたテスト: {n}')
    if problems:
        print('NG:')
        for p in problems:
            print('  ' + p)
        return 1
    print('OK  失敗したのは、一覧ファイルで想定したテストだけ:')
    for n in sorted(failed):
        print('  ' + n)
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
