#!/usr/bin/env python3
"""「コードの設計とデザインパターン」の比較のコード（code_design/examples）を確かめる。JDK 21 が要る。

使い方: python3 .github/code-design-check/check_examples.py

Day 1
1. 3つの段階（月次請求だけ・カードを追加・前払いを追加）が、それぞれコンパイルできる
2. 前払いを足した段階で、switch の形と Strategy の形が、仕様から決めた期待値どおりに動き、結果も一致する。
   前払いの登録だけを忘れると、確定で例外になり、予約も残高も変わらない（Day1Check）
3. 前払いを足すときに変わるファイルが、本文の説明のとおり（MonthlyBilling・CardPayment・ReservationService は変わらない）

Day 2
1. 3つの段階（Web だけ・定期予約を追加・失効の日時を追加）が、それぞれコンパイルできる
2. 写す形・組み立てを出す形・公開する形が、仕様から決めた期待値どおりに動き、結果も一致する。
   料金表の時間単価だけを変えると、料金が変わる（Day2Check）
3. 定期予約を足すとき、写す形は Web のクラスを変えない。ほかの2つの形は、Web のクラスから組み立てを移す
4. 失効の日時を足すときに変わるファイルが、本文の説明のとおりで、組み立てに足すのは、ファイルごとに1行
5. 写す形で片方を直し忘れると、コンパイルエラーになる。「3日」を「5日」に片方だけ変えても、コンパイルは通る
6. Day 1 と同じ型（お客さん・支払い方法・予約の状態）は、Day 1 のコードと同じ

Day 3
1. 2つの段階（4つの状態・保留を追加）が、それぞれコンパイルできる。お客さんの型は、Day 1 のコードと同じ
2. 保留を足した段階で、switch の形と、状態ごとにクラスにまとめる形が、仕様から決めた期待値どおりに動き、結果も一致する。
   保留の登録だけを忘れると、保留中の最初の入力で例外になる（Day3Check）
3. 保留を足すときに変わるファイルが、本文の説明のとおり（ほかの状態のクラスと、switch の形の AppSetup は変わらない）。
   足すだけで、今ある行は変えない。保留にする・解く操作は、2つの形で同じ
4. switch の形の customerMail に case を足し忘れても、コンパイルは通り、保留中のメールが追記されない
"""
import difflib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[2] / 'code_design' / 'examples'
DAY1 = EXAMPLES / 'day1'
DAY2 = EXAMPLES / 'day2'
DAY3 = EXAMPLES / 'day3'
# 2-card から 3-prepaid で、変わるファイルと増えるファイル
EXPECTED_CHANGES = {
    'Day1Check.java': '増えた',
    'rental/PrepaidLedger.java': '増えた',
    'rental/InsufficientBalanceException.java': '増えた',
    'rental/PaymentMethod.java': '変わった',
    'rental/switchform/PaymentService.java': '変わった',
    'rental/switchform/AppSetup.java': '変わった',
    'rental/strategy/PrepaidPayment.java': '増えた',
    'rental/strategy/AppSetup.java': '変わった',
}
# Day 2 の 2-recurring から 3-expiry で、予約を組み立てるファイルのうち変わるもの（形ごと）
EXPIRY_FILES = {
    'copied': ['WebReservationService', 'RecurringReservationService'],
    'factory': ['ReservationFactory'],
    'webcreate': ['WebReservationService'],
}
EXPIRY_LINE = 'LocalDateTime.now().plusDays(3),'
# Day 3 の 1-four-states から 2-on-hold で、変わるファイルと増えるファイル
HOLD_CHANGES = {
    'Day3Check.java': '増えた',
    'rental/RecordingNotifier.java': '増えた',
    'rental/RecordingOutbox.java': '増えた',
    'rental/InquiryStatus.java': '変わった',
    'rental/switchform/InquiryService.java': '変わった',
    'rental/state/OnHold.java': '増えた',
    'rental/state/AppSetup.java': '変わった',
    'rental/state/InquiryService.java': '変わった',
}


def run(*command):
    return subprocess.run(command, text=True, encoding='utf-8', stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def javac(source_root, out, files):
    return run('javac', '-J-Dstderr.encoding=UTF-8', '-encoding', 'UTF-8', '--release', '21',
               '-sourcepath', str(source_root), '-d', str(out), *map(str, files))


def java_files(root):
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob('*.java')) if 'out' not in p.parts}


def need(ok, message, detail=''):
    if not ok:
        print(f'NG  {message}\n{detail}')
        sys.exit(1)
    print(f'OK  {message}')


def compile_stages(day, stages, tmp):
    for stage in stages:
        result = javac(day / stage, tmp / stage, java_files(day / stage).values())
        need(result.returncode == 0, f'{day.name}/{stage} がコンパイルできる', result.stdout)


def run_check(classes, name, message, *args):
    result = run('java', '-Dstdout.encoding=UTF-8', '-cp', str(classes), name, *args)
    print(result.stdout)
    need(result.returncode == 0 and result.stdout.rstrip().endswith('すべて OK'), message)


def changed_files(before_root, after_root):
    before, after = java_files(before_root), java_files(after_root)
    changes = {name: '消えた' for name in before.keys() - after.keys()}
    changes |= {name: '増えた' for name in after.keys() - before.keys()}
    changes |= {name: '変わった' for name in before.keys() & after.keys()
                if before[name].read_bytes() != after[name].read_bytes()}
    return changes


def code_lines(path):
    """package・import・コメント・空行を除いた行"""
    lines = [line.strip() for line in path.read_text(encoding='utf-8').split('\n')]
    return [line for line in lines if line and not re.match(r'package |import |//|/\*|\*', line)]


def check_day1(tmp):
    compile_stages(DAY1, ('1-monthly', '2-card', '3-prepaid'), tmp)
    run_check(tmp / '3-prepaid', 'Day1Check', '両方の形が、期待値どおりに動き、結果も一致する')
    changes = changed_files(DAY1 / '2-card', DAY1 / '3-prepaid')
    need(changes == EXPECTED_CHANGES, '前払いを足すときに変わるファイルが、本文の説明のとおり', str(changes))


def check_day2(tmp):
    stages = ('1-web', '2-recurring', '3-expiry')
    compile_stages(DAY2, stages, tmp)
    run_check(tmp / '3-expiry', 'Day2Check', '3つの形が、期待値どおりに動き、結果も一致する')

    for stage in stages:
        for name in ('Customer', 'PaymentMethod', 'ReservationStatus'):
            same = (DAY2 / stage / f'rental/{name}.java').read_bytes() == (DAY1 / f'3-prepaid/rental/{name}.java').read_bytes()
            need(same, f'{stage} の {name} が、Day 1 と同じ')

    # 定期予約を足すときの、Web のクラス
    web = code_lines(DAY2 / '1-web/rental/WebReservationService.java')
    for form in EXPIRY_FILES:
        same = web == code_lines(DAY2 / f'2-recurring/rental/{form}/WebReservationService.java')
        need(same == (form == 'copied'), f'{form}：定期予約を足すとき、Web のクラスは{"変わらない" if form == "copied" else "変わる"}')

    # 失効の日時を足すときに、開く場所
    before, after = DAY2 / '2-recurring', DAY2 / '3-expiry'
    expected = {'Day2Check.java': '増えた', 'rental/RecordingMailer.java': '増えた', 'rental/Reservation.java': '変わった'}
    expected |= {f'rental/{form}/{name}.java': '変わった' for form, names in EXPIRY_FILES.items() for name in names}
    changes = changed_files(before, after)
    need(changes == expected, '失効の日時を足すときに変わるファイルが、本文の説明のとおり', str(changes))
    for form, names in EXPIRY_FILES.items():
        for name in names:
            path = f'rental/{form}/{name}.java'
            diff = [line for line in difflib.ndiff(code_lines(before / path), code_lines(after / path)) if line[0] in '+-']
            need(diff == [f'+ {EXPIRY_LINE}'], f'{form}：{name} に足すのは1行（import とコメントは除く）', str(diff))

    # 写す形で、片方だけを直したとき
    for name in EXPIRY_FILES['copied']:
        path = f'rental/copied/{name}.java'
        work = tmp / f'forgot-{name}'
        shutil.copytree(after, work, ignore=shutil.ignore_patterns('out'))
        shutil.copy(before / path, work / path)
        result = javac(work, tmp / f'forgot-{name}-out', java_files(work).values())
        broken = set(re.findall(r'(\w+)\.java:\d+: ', result.stdout))
        need(result.returncode != 0 and broken == {name}, f'写す形：{name} を直し忘れると、そこでコンパイルエラーになる', result.stdout)

        source = (after / path).read_text(encoding='utf-8')
        need(source.count('plusDays(3)') == 1, f'写す形：{name} に、3日のルールが1か所ある')
        (work / path).write_text(source.replace('plusDays(3)', 'plusDays(5)'), encoding='utf-8')
        result = javac(work, tmp / f'five-{name}-out', java_files(work).values())
        need(result.returncode == 0, f'写す形：{name} だけを5日に変えても、コンパイルは通る', result.stdout)


def added_lines(before, after):
    """足した行（コメントは除く）。今ある行を変えたり消したりしていたら None"""
    diff = [line for line in difflib.ndiff(code_lines(before), code_lines(after)) if line[0] in '+-']
    return None if any(line[0] == '-' for line in diff) else [line[2:] for line in diff]


def check_day3(tmp):
    before, after = DAY3 / '1-four-states', DAY3 / '2-on-hold'
    compile_stages(DAY3, (before.name, after.name), tmp)
    for stage in (before, after):
        same = (stage / 'rental/Customer.java').read_bytes() == (DAY1 / '3-prepaid/rental/Customer.java').read_bytes()
        need(same, f'{stage.name} の Customer が、Day 1 と同じ')
    run_check(tmp / after.name, 'Day3Check', '両方の形が、期待値どおりに動き、結果も一致する')

    # 保留を足すときに、開く場所
    changes = changed_files(before, after)
    need(changes == HOLD_CHANGES, '保留を足すときに変わるファイルが、本文の説明のとおり', str(changes))
    added = {name: added_lines(before / f'rental/{name}.java', after / f'rental/{name}.java')
             for name in ('InquiryStatus', 'switchform/InquiryService', 'state/InquiryService', 'state/AppSetup')}
    need(None not in added.values(), '保留を足すときに、今ある行は変えない', str(added))
    need(added['InquiryStatus'] == ['ON_HOLD,'], '状態の列挙値に足すのは、保留の1つ', str(added))
    need(added['state/AppSetup'] == ['InquiryStatus.ON_HOLD, new OnHold(notifier, outbox),'], 'クラスにまとめる形：登録は1行', str(added))
    need(not any('case ' in line for line in added['state/InquiryService']), 'クラスにまとめる形：InquiryService に足すのは、保留にする・解く操作だけ')

    sources = {form: (after / f'rental/{form}/InquiryService.java').read_text(encoding='utf-8') for form in ('switchform', 'state')}
    operations = {form: source[source.index('    // 対応中の問い合わせを、保留にする'):] for form, source in sources.items()}
    need(operations['switchform'] == operations['state'], '保留にする・解く操作は、2つの形で同じ')
    case = re.compile(r' {12}// 足す\n {12}// .*\n {12}case ON_HOLD -> \{\n(?: {16}.*\n)+ {12}\}\n')
    methods = re.split(r'(?=    public void )', sources['switchform'])
    with_case = [re.match(r'    public void (\w+)', m)[1] for m in methods if len(case.findall(m)) == 1]
    need(with_case == ['customerMail', 'staffReply', 'timePassed'] and len(case.findall(sources['switchform'])) == 3,
         'switch の形：3つのメソッドに、case を1つずつ足す', str(with_case))

    # switch の形で、customerMail の case だけを足し忘れたとき（最初の case が customerMail のもの）
    work = tmp / 'forgotten'
    shutil.copytree(after, work, ignore=shutil.ignore_patterns('out'))
    (work / 'rental/switchform/InquiryService.java').write_text(case.sub('', sources['switchform'], count=1), encoding='utf-8')
    result = javac(work, tmp / 'forgotten-out', java_files(work).values())
    need(result.returncode == 0, 'switch の形：customerMail の case を足し忘れても、コンパイルは通る', result.stdout)
    run_check(tmp / 'forgotten-out', 'Day3Check', 'switch の形：case を足し忘れると、保留中のメールが追記されない', 'forgotten-case')


def main():
    for check in (check_day1, check_day2, check_day3):
        with tempfile.TemporaryDirectory() as tmp:
            check(Path(tmp))


if __name__ == '__main__':
    main()
