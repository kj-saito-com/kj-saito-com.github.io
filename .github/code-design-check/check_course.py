"""コード設計の全回がつながり、配布コードが教材どおり動くことを確認する。"""

import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = set()
        self.ids = set()
        self.details = []
        self.pager = set()   # 前へ・次へ（nav.pager）のリンク
        self.in_pager = False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_pager = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.add(attributes["id"])
        if tag == "nav" and "pager" in (attributes.get("class") or "").split():
            self.in_pager = True
        if tag == "a" and "href" in attributes:
            self.links.add(attributes["href"])
            if self.in_pager:
                self.pager.add(page_path(urlsplit(attributes["href"]).path))
        # サイドバーとページの目次の折りたたみは、レイアウトの部品なので数えない（本文の折りたたみだけを見る）
        if tag == "details" and not {"sidebar-phase", "page-toc"} & set((attributes.get("class") or "").split()):
            self.details.append(attributes)


def page_path(path):
    """サイト内のリンクを、ページのファイル名にそろえる（/code_design/day1 と /code_design/day1.html は同じページ）。"""
    target = path.removeprefix("/code_design/") or "index.html"
    if "." not in target.rsplit("/", 1)[-1]:
        target += ".html"
    return target


def check_pages(site, course):
    lessons = ["day1.html", "day2.html", "old-day2.html", *(f"day{day}.html" for day in range(3, 7)), "final.html"]
    names = ["index.html", *lessons, "setup.html"]
    pages = {name: Page(site / name) for name in names}
    assert not any(site.rglob("*.java")), "配布用のJavaが公開サイトに含まれる"
    links = {name: {page_path(urlsplit(link).path) for link in page.links
                    if urlsplit(link).path.startswith("/code_design/")}
             for name, page in pages.items()}

    for name, page in pages.items():
        if name != "index.html":
            assert name in links["index.html"], name
            assert "/code_design/" in page.links, name
        if name in lessons:
            assert page.details and all("open" not in tag for tag in page.details), name
        for link in page.links:
            url = urlsplit(link)
            if url.path.startswith("/code_design/") and not url.path.startswith("/code_design/assets/"):
                target = page_path(url.path)
                assert target in pages, (name, link)
                if url.fragment:
                    assert unquote(url.fragment) in pages[target].ids, (name, link)
            if url.netloc == "github.com" and "/blob/main/code_design/" in url.path:
                target = url.path.split("/blob/main/code_design/", 1)[1]
                assert (course / target).is_file(), (name, link)
    # 本編は Day 1 → Day 2 とつながり、見直し前の回（旧 Day 2〜最終課題）とはまたがない
    assert "day2.html" in pages["day1.html"].pager, "本編の Day 1 から、Day 2 へ「次へ」でつながっていない"
    assert "day1.html" in pages["day2.html"].pager, "本編の Day 2 から、Day 1 へ「前へ」でつながっていない"
    assert not {"old-day2.html", "day3.html"} & pages["day2.html"].pager, "本編の Day 2 から、見直し前の回へつながっている"
    assert "day2.html" not in pages["old-day2.html"].pager, "旧 Day 2 から、本編の Day 2 へつながっている"
    old = lessons[2:]
    for previous, following in zip(old, old[1:]):
        assert following in pages[previous].pager, previous
        assert previous in pages[following].pager, following
    print("OK: 教材一覧、本編の Day 1・2、旧 Day 2〜6、最終課題、演習の準備、配布リンク、折りたたみ")


EXERCISES = {
    "DepartmentRules": (False, (
        "OK OFFICE OTHER 30000円: 課長",
        "NG LAB OTHER 30000円: 課長",
        "OK LAB OTHER 29999円: 課長",
        "OK LAB PC 30000円: 情報システム部門",
    ), (
        "OK OFFICE OTHER 30000円: 課長",
        "OK LAB OTHER 30000円: 研究責任者",
        "OK LAB OTHER 29999円: 課長",
        "OK LAB PC 30000円: 情報システム部門",
    )),
    "WiringApproval": (
        False, ("OK 管理部門", "NG 研究部門", "NG テストの代役"),
        ("OK 管理部門", "OK 研究部門", "OK テストの代役"),
    ),
    "PurchasingConnection": (True, ("OK 旧API", "NG 新API"), ("OK 旧API", "OK 新API")),
    "RequestStates": (
        False,
        ("NG 差し戻しの後に再提出（RESUBMIT の後）", "OK 承認済みの申請を取消操作", "OK 取消後に再提出"),
        ("OK 差し戻しの後に再提出", "OK 承認済みの申請を取消操作", "OK 取消後に再提出"),
    ),
    "ApprovalNotifications": (
        True, ("NG 購買", "NG 申請者", "NG 追加した記録係"),
        ("OK 購買", "OK 申請者", "OK 追加した記録係"),
    ),
}


def compile_java(destination, sources):
    subprocess.run(
        ["javac", "-encoding", "UTF-8", "-d", str(destination), *map(str, sources)],
        check=True,
    )


def check_exercises(course):
    ports = course / "exercises" / "PurchasePorts.java"
    with tempfile.TemporaryDirectory(prefix="code-design-") as temp:
        root = Path(temp)
        for name, (uses_ports, starter, solution) in EXERCISES.items():
            for folder, expected in (("exercises", starter), ("solutions", solution)):
                out = root / folder / name
                out.mkdir(parents=True)
                inputs = [course / folder / f"{name}.java"]
                if uses_ports:
                    inputs.append(ports)
                compile_java(out, inputs)
                run = subprocess.run(
                    ["java", "-cp", str(out), name],
                    capture_output=True, text=True, encoding="utf-8",
                )
                if folder == "exercises":
                    assert run.returncode == 1 and "java.lang.AssertionError" in run.stderr, run
                else:
                    assert run.returncode == 0 and not run.stderr, run
                assert tuple(run.stdout.splitlines()) == expected, (name, folder, run.stdout)
            print(f"OK: {name} の雛形と完成版")

        examples = root / "examples"
        examples.mkdir()
        compile_java(examples, [ports, course / "examples" / "PatternExamples.java",
                                course / "exercises" / "CancellationCase.java"])
        print("OK: 発展のコードと最終課題の配布例をコンパイル")


if __name__ == "__main__":
    check_pages(Path(sys.argv[1]), Path("code_design"))
    check_exercises(Path("code_design"))
