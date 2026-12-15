#!/usr/bin/env python3
"""「コードの設計とデザインパターン」の比較のコード（code_design/examples）を確かめる。JDK 21 が要る。

使い方: python3 .github/code-design-check/check_examples.py

Day 1
1. 3つの段階（月次請求だけ・カードを追加・前払いを追加）が、それぞれコンパイルできる
2. 前払いを足した段階で、switch の形と Strategy の形が、仕様から決めた期待値どおりに動き、結果も一致する（Day1Check）
3. 前払いを足すときに変わるファイルが、本文の説明のとおり（MonthlyBilling・CardPayment・ReservationService は変わらない）
4. 列挙値だけを足して処理を書き忘れると、switch 文の形はコンパイルが通り、forMethod の switch 式はエラーになる
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DAY1 = Path(__file__).resolve().parents[2] / 'code_design' / 'examples' / 'day1'
# 2-card から 3-prepaid で、変わるファイルと増えるファイル
EXPECTED_CHANGES = {
    'Day1Check.java': '増えた',
    'rental/PrepaidLedger.java': '増えた',
    'rental/PaymentMethod.java': '変わった',
    'rental/switchform/PaymentService.java': '変わった',
    'rental/switchform/AppSetup.java': '変わった',
    'rental/strategy/PrepaidPayment.java': '増えた',
    'rental/strategy/Payments.java': '変わった',
    'rental/strategy/AppSetup.java': '変わった',
}


def run(*command):
    return subprocess.run(command, text=True, encoding='utf-8', stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def javac(source_root, out, files):
    # エラーの文を確かめるので、英語にそろえる
    return run('javac', '-J-Duser.language=en', '-J-Dstderr.encoding=UTF-8', '-encoding', 'UTF-8', '--release', '21',
               '-sourcepath', str(source_root), '-d', str(out), *map(str, files))


def java_files(root):
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob('*.java')) if 'out' not in p.parts}


def need(ok, message, detail=''):
    if not ok:
        print(f'NG  {message}\n{detail}')
        sys.exit(1)
    print(f'OK  {message}')


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for stage in ('1-monthly', '2-card', '3-prepaid'):
            result = javac(DAY1 / stage, tmp / stage, java_files(DAY1 / stage).values())
            need(result.returncode == 0, f'{stage} がコンパイルできる', result.stdout)

        result = run('java', '-Dstdout.encoding=UTF-8', '-cp', str(tmp / '3-prepaid'), 'Day1Check')
        print(result.stdout)
        need(result.returncode == 0 and result.stdout.rstrip().endswith('すべて OK'), '両方の形が、期待値どおりに動き、結果も一致する')

        before, after = java_files(DAY1 / '2-card'), java_files(DAY1 / '3-prepaid')
        changes = {name: '消えた' for name in before.keys() - after.keys()}
        changes |= {name: '増えた' for name in after.keys() - before.keys()}
        changes |= {name: '変わった' for name in before.keys() & after.keys()
                    if before[name].read_bytes() != after[name].read_bytes()}
        need(changes == EXPECTED_CHANGES, '前払いを足すときに変わるファイルが、本文の説明のとおり', str(changes))

        forgot = tmp / 'forgot'
        shutil.copytree(DAY1 / '2-card', forgot, ignore=shutil.ignore_patterns('out'))
        shutil.copy(DAY1 / '3-prepaid/rental/PaymentMethod.java', forgot / 'rental/PaymentMethod.java')
        result = javac(forgot, tmp / 'forgot-switch', [forgot / 'rental/switchform/PaymentService.java'])
        need(result.returncode == 0, '列挙値だけを足しても、PaymentService の switch 文はコンパイルが通る', result.stdout)
        result = javac(forgot, tmp / 'forgot-strategy', [forgot / 'rental/strategy/Payments.java'])
        need(result.returncode != 0 and 'does not cover all possible input values' in result.stdout,
             '列挙値だけを足すと、forMethod の switch 式はコンパイルエラーになる', result.stdout)


if __name__ == '__main__':
    main()
