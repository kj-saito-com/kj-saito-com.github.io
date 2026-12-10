"""教材のページに書いた手順のとおりに、配布ファイルをコンパイルして実行できることを確かめる。

ページ（day1.md〜day6.md・final.md）の ```console のコマンドを、そのまま順に実行する。
取得の方法は二つ確かめる。

- 個別に保存：その回のページがリンクする `code_design/exercises/` のファイルだけを、空のフォルダに置く
- リポジトリを取得：`code_design/exercises` を丸ごと写したフォルダで、全回を続けて実行する

雛形は意図した確認だけが NG で失敗し、完成版（solutions のファイルで置き換えたもの）は全部 OK になることも確かめる。
ソースの読み違いに気づけるように、JVM の既定の文字コードを MS932（日本語の Windows の既定）にした実行もする。

使い方（リポジトリ直下で）：python3 .github/code-design-check/check_steps.py
"""

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_course import EXERCISES  # noqa: E402

COURSE = Path("code_design")
PAGES = [*(f"day{day}.md" for day in range(1, 7)), "final.md"]
LINK = re.compile(
    r"https://github\.com/kj-saito-com/kj-saito-com\.github\.io/blob/main/code_design/exercises/(\w+\.java)"
)
CONSOLE = re.compile(r"```console\n(.*?)```", re.S)
POWERSHELL = re.compile(r"```powershell\n(.*?)```", re.S)

# Day 1「準備」の、日本語が ? になるときの手順。code-design-check.yml の Windows PowerShell の確認で、同じ2行を打つ
FALLBACK = [
    "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8",
    'java "-Dstdout.encoding=UTF-8" PublishedVersion',
]

# 実行するクラスごとの (雛形の終了コード, 雛形の出力, 完成版の出力)。
# 完成版のファイルがないもの（Day 1 の前半と最終課題）は、雛形と同じ結果になる
EXPECTED = {
    "BeforeExtraction": (0, ("確認OK: 3万円は課長、10万円は部長。申請を2件保存",), None),
    "PublishedVersion": (0, ("プレビュー: 課長", "保存された申請: 情報システム部門"), None),
    "ShareApprovalRule": (1, (
        "NG PC 30000円: 表示=課長 / 保存=情報システム部門",
        "OK OTHER 49999円: 表示=課長 / 保存=課長",
        "OK OTHER 50000円: 表示=部長 / 保存=部長",
    ), (
        "OK PC 30000円: 表示=情報システム部門 / 保存=情報システム部門",
        "OK OTHER 49999円: 表示=課長 / 保存=課長",
        "OK OTHER 50000円: 表示=部長 / 保存=部長",
    )),
    "CancellationCase": (0, (
        "表示時: Request[id=42, status=APPROVED, ordered=false]",
        "発注後: Request[id=42, status=APPROVED, ordered=true]",
    ), None),
    **{name: (1, starter, solution) for name, (_, starter, solution) in EXERCISES.items()},
}

# 出力はいつも UTF-8 で受け取る（ランナーの端末の設定によらず、文字を比べられるように）。
# MS932 の実行では、既定の文字コードを、JDK 17 以前の日本語の Windows と同じにする
# （手順を `java ファイル名.java` に戻したり、`-encoding UTF-8` を外したりすると、ここで文字化けに気づける）
OUTPUT = "-Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8"
MODES = {
    "既定の文字コード": OUTPUT,
    "既定の文字コードを MS932": f"-Dfile.encoding=MS932 {OUTPUT}",
}


def read_page(page):
    # Windows で取得すると、改行が CRLF になることがある
    return (COURSE / page).read_text(encoding="utf-8").replace("\r\n", "\n")


def read_steps(page):
    """ページのコマンドを、(javac の引数, 実行するクラス) の組で返す。"""
    steps = []
    for block in CONSOLE.findall(read_page(page)):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        assert len(lines) % 2 == 0, (page, "javac と java の2行ずつにする", lines)
        for compile_line, run_line in zip(lines[::2], lines[1::2]):
            compile_args = shlex.split(compile_line)
            run_args = shlex.split(run_line)
            assert compile_args[:3] == ["javac", "-encoding", "UTF-8"], (page, compile_line)
            assert len(run_args) == 2 and run_args[0] == "java", (page, run_line)
            name = run_args[1]
            assert not name.endswith(".java"), (page, "ソースを直接動かさない", run_line)
            assert f"{name}.java" in compile_args, (page, "実行するクラスをコンパイルしていない", lines)
            steps.append((compile_args, name))
    assert steps, (page, "コマンドがない")
    return steps


def downloads(page):
    files = set(LINK.findall(read_page(page)))
    for name in files:
        assert (COURSE / "exercises" / name).is_file(), (page, name)
    return files


def run_step(folder, compile_args, name, options, solution):
    env = {**os.environ, "JAVA_TOOL_OPTIONS": options}
    compiled = subprocess.run(compile_args, cwd=folder, env=env, capture_output=True)
    assert compiled.returncode == 0, (name, compiled.stderr.decode("utf-8", "replace"))
    run = subprocess.run(["java", name], cwd=folder, env=env, capture_output=True)
    stdout = run.stdout.decode("utf-8")
    stderr = run.stderr.decode("utf-8")
    code, starter, finished = EXPECTED[name]
    if solution and finished is not None:
        code, expected = 0, finished
    else:
        expected = starter
    assert tuple(stdout.splitlines()) == expected, (name, folder, stdout)
    assert run.returncode == code, (name, run.returncode, stderr)
    if code:
        assert "java.lang.AssertionError" in stderr, (name, stderr)
    else:
        assert "Exception" not in stderr, (name, stderr)


def use_solutions(folder):
    for source in (COURSE / "solutions").glob("*.java"):
        shutil.copy(source, folder / source.name)


def check_fallback():
    blocks = [
        [line.strip() for line in block.splitlines() if line.strip()]
        for page in PAGES for block in POWERSHELL.findall(read_page(page))
    ]
    assert blocks == [FALLBACK], ("日本語が ? になるときの手順が、ワークフローで打つものと違う", blocks)
    print("OK: 日本語が ? になるときの手順（Day 1）が、Windows PowerShell で確かめるものと同じ")


def check(root, options):
    steps = {page: read_steps(page) for page in PAGES}
    used = {name for page_steps in steps.values() for _, name in page_steps}
    assert used == set(EXPECTED), ("ページで実行するクラスと、期待する結果の一覧が違う", used ^ set(EXPECTED))

    for page in PAGES:
        for solution in (False, True):
            folder = root / f"download-{page}-{solution}"
            folder.mkdir()
            for name in downloads(page):
                shutil.copy(COURSE / "exercises" / name, folder / name)
            if solution:
                use_solutions(folder)
            for compile_args, name in steps[page]:
                run_step(folder, compile_args, name, options, solution)
    print("  OK: 個別に保存（その回のページのリンク先だけ）")

    for solution in (False, True):
        folder = root / f"repository-{solution}"
        shutil.copytree(COURSE / "exercises", folder)
        if solution:
            use_solutions(folder)
        for page in PAGES:
            for compile_args, name in steps[page]:
                run_step(folder, compile_args, name, options, solution)
    print("  OK: リポジトリを取得（code_design/exercises で全回を続けて実行）")


def main():
    # Windows のランナーでは、このスクリプトの表示も既定では日本語を書けない文字コードになる
    sys.stdout.reconfigure(encoding="utf-8")
    check_fallback()
    for label, options in MODES.items():
        print(f"{label}：")
        with tempfile.TemporaryDirectory(prefix="code-design-steps-") as temp:
            check(Path(temp), options)
    print("OK: ページの手順で、雛形は意図した確認だけが NG、完成版は全部 OK")


if __name__ == "__main__":
    main()
