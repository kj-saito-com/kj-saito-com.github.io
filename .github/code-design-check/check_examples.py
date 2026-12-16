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

Day 4
1. 4つの段階（メールだけ・清掃と受付スタッフを追加・共有カレンダーを追加・暗証番号を追加）が、それぞれコンパイルできる。
   Day 1 と同じ型（お客さん・支払い方法・予約・予約の状態・支払いの処理の呼び方）は、Day 1 のコードと同じ
2. 順に呼ぶ形と知らせる形が、仕様から決めた期待値どおりに動き、起きたことの順番も一致する（Day4Check・Day4CodeCheck）
3. 共有カレンダーを足すときに変わるファイルが、本文の説明のとおり。順に呼ぶ形の ReservationService に足すのは5か所で、
   知らせる形の ReservationService は変わらない。保存のあとの処理を呼ぶ afterwards は、2つの形で同じ
4. 取消の処理を忘れると、順に呼ぶ形は実行まで通り、予定がカレンダーに残る。知らせる形は、コンパイルエラーになる。
   知らせる形で登録の1行を忘れると、実行まで通り、カレンダーに何も載らない
5. 暗証番号を足すときに変わるファイルが、本文の説明のとおり。直すところの数は、2つの形で同じ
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
DAY4 = EXAMPLES / 'day4'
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
# Day 4 の 2-cleaning から 3-calendar で、変わるファイルと増えるファイル
CALENDAR_CHANGES = {
    'Day4Check.java': '増えた',
    'rental/SharedCalendar.java': '増えた',
    'rental/sequential/ReservationService.java': '変わった',
    'rental/sequential/AppSetup.java': '変わった',
    'rental/listener/CalendarUpdater.java': '増えた',
    'rental/listener/AppSetup.java': '変わった',
}
# Day 4 の 3-calendar から 4-entry-code で、変わるファイルと増えるファイル（確認用の Day4*.java は除く）
ENTRY_CODE_CHANGES = {
    'rental/KeyService.java': '増えた',
    'rental/Mailer.java': '変わった',
    'rental/sequential/ReservationService.java': '変わった',
    'rental/sequential/AppSetup.java': '変わった',
    'rental/listener/MailSender.java': '変わった',
    'rental/listener/AppSetup.java': '変わった',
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


def remove_once(path, text):
    """コードから text を1か所だけ取り除く（足し忘れたコードを作る）"""
    source = path.read_text(encoding='utf-8')
    need(source.count(text) == 1, f'{path.name} に、取り除くコードが1か所ある', text)
    path.write_text(source.replace(text, ''), encoding='utf-8')


def check_day4(tmp):
    stages = ('1-mail', '2-cleaning', '3-calendar', '4-entry-code')
    cleaning, calendar, entry_code = (DAY4 / stage for stage in stages[1:])
    compile_stages(DAY4, stages, tmp)
    for stage in stages:
        for name in ('Customer', 'PaymentMethod', 'Reservation', 'ReservationStatus'):
            same = (DAY4 / stage / f'rental/{name}.java').read_bytes() == (DAY1 / f'3-prepaid/rental/{name}.java').read_bytes()
            need(same, f'{stage} の {name} が、Day 1 と同じ')
        same = code_lines(DAY4 / stage / 'rental/Payment.java') == code_lines(DAY1 / '3-prepaid/rental/strategy/Payment.java')
        need(same, f'{stage} の Payment が、Day 1 と同じ')
    run_check(tmp / calendar.name, 'Day4Check', '両方の形が、期待値どおりに動き、結果も一致する')
    run_check(tmp / entry_code.name, 'Day4CodeCheck', '両方の形で、暗証番号を発行してから、確定のメールを送る')

    # 共有カレンダーを足すときに、開く場所
    changes = changed_files(cleaning, calendar)
    need(changes == CALENDAR_CHANGES, '共有カレンダーを足すときに変わるファイルが、本文の説明のとおり', str(changes))
    added = added_lines(cleaning / 'rental/sequential/ReservationService.java', calendar / 'rental/sequential/ReservationService.java')
    need(added == ['private final SharedCalendar calendar;', 'SharedCalendar calendar,', 'this.calendar = calendar;',
                   'afterwards("カレンダーに載せる", r, () -> calendar.add(r));',
                   'afterwards("カレンダーから消す", r, () -> calendar.remove(r));'],
         '順に呼ぶ形：ReservationService に足すのは、5か所', str(added))
    for stage in (cleaning, calendar, entry_code):
        sources = [(stage / f'rental/{form}/ReservationService.java').read_text(encoding='utf-8') for form in ('sequential', 'listener')]
        bodies = [source[source.index('    // 保存のあとの処理を動かす'):] for source in sources]
        need(bodies[0] == bodies[1], f'{stage.name}：afterwards と requireStatus は、2つの形で同じ')

    # 足し忘れたとき
    def forgotten(name, path, text):
        work = tmp / name
        shutil.copytree(calendar, work, ignore=shutil.ignore_patterns('out'))
        remove_once(work / path, text)
        return javac(work, tmp / f'{name}-out', java_files(work).values())

    result = forgotten('no-cancel-line', 'rental/sequential/ReservationService.java',
                       '        afterwards("カレンダーから消す", r, () -> calendar.remove(r));\n')
    need(result.returncode == 0, '順に呼ぶ形：取消の1行を忘れても、コンパイルは通る', result.stdout)
    run_check(tmp / 'no-cancel-line-out', 'Day4Check', '順に呼ぶ形：取消の1行を忘れると、取り消した予約がカレンダーに残る', 'forgotten-cancel')

    result = forgotten('no-cancelled-method', 'rental/listener/CalendarUpdater.java',
                       '    @Override\n    public void cancelled(Reservation r) {\n        calendar.remove(r);\n    }\n')
    broken = set(re.findall(r'(\w+)\.java:\d+: ', result.stdout))
    need(result.returncode != 0 and broken == {'CalendarUpdater'}, '知らせる形：取消の処理を書かないと、コンパイルエラーになる', result.stdout)

    source = 'rental/listener/AppSetup.java'
    work = tmp / 'no-registration'
    shutil.copytree(calendar, work, ignore=shutil.ignore_patterns('out'))
    text = (work / source).read_text(encoding='utf-8')
    before = '                        new FrontDeskNotifier(frontDesk),\n                        // 足す（登録の1行）\n' \
             '                        new CalendarUpdater(calendar)),\n'
    need(text.count(before) == 1, '知らせる形：登録は1行')
    (work / source).write_text(text.replace(before, '                        new FrontDeskNotifier(frontDesk)),\n'), encoding='utf-8')
    result = javac(work, tmp / 'no-registration-out', java_files(work).values())
    need(result.returncode == 0, '知らせる形：登録の1行を忘れても、コンパイルは通る', result.stdout)
    run_check(tmp / 'no-registration-out', 'Day4Check', '知らせる形：登録の1行を忘れると、カレンダーに何も載らない', 'forgotten-registration')

    # 暗証番号を足すときに、開く場所
    changes = {name: kind for name, kind in changed_files(calendar, entry_code).items() if not name.startswith('Day4')}
    need(changes == ENTRY_CODE_CHANGES, '暗証番号を足すときに変わるファイルが、本文の説明のとおり', str(changes))
    for path in ('sequential/ReservationService', 'listener/MailSender'):
        text = (entry_code / f'rental/{path}.java').read_text(encoding='utf-8')
        marks = len(re.findall(r'^ *// (?:足す|直す)', text, re.M))
        need(marks == 4, f'{path}：直すところは、4か所', str(marks))


def main():
    for check in (check_day1, check_day2, check_day3, check_day4):
        with tempfile.TemporaryDirectory() as tmp:
            check(Path(tmp))


if __name__ == '__main__':
    main()
