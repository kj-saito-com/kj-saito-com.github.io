"""Day 1（Strategy ― 送料の計算方法を差し替える）のコードを確かめる。

- 本文の ```java のうち、直前に <!-- code-check: ファイル名 --> を付けたものが、
  code_design/examples/day1/ のそのファイルの一部と同じであること
- switch の形（SwitchVersion）、Strategy の形（StrategyVersion）、選ぶ処理を enum に持たせる形（EnumVersion）、
  選ぶ処理を Map で書いた形（MapVersion）が、
  同じ注文の例で同じ送料・合計になること
- 本文の解説に書いた「お急ぎ便の改定」の1行を、それぞれの形に当てても、改定後の送料で一致すること
- 発展「期間限定の送料無料を足すなら」の4つの形（Campaign*）が、同じ日付・同じ注文で同じ送料になり、
  期間（12月1日〜7日）の中だけ、お急ぎ便が無料になること

使い方（リポジトリ直下で）：python3 .github/code-design-check/check_day1.py
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

PAGE = Path("code_design/day1.md")
FOLDER = Path("code_design/examples/day1")
VERSIONS = ["SwitchVersion", "StrategyVersion", "EnumVersion", "MapVersion"]
CAMPAIGNS = ["CampaignSwitch", "CampaignStrategy", "CampaignEnumField", "CampaignEnumMethod"]
CHECKED = re.compile(r"<!-- code-check: (\w+\.java) -->\n```java\n(.*?)```", re.S)

EXPECTED = (
    "STANDARD 4800円 1200g: 送料 600円 / 合計 5400円",
    "STANDARD 5000円 1200g: 送料 0円 / 合計 5000円",
    "EXPRESS 3000円 2000g: 送料 1000円 / 合計 4000円",
    "EXPRESS 3000円 2500g: 送料 1000円 / 合計 4000円",
    "STORE_PICKUP 2000円 800g: 送料 0円 / 合計 2000円",
)
REVISED = (
    "STANDARD 4800円 1200g: 送料 600円 / 合計 5400円",
    "STANDARD 5000円 1200g: 送料 0円 / 合計 5000円",
    "EXPRESS 3000円 2000g: 送料 900円 / 合計 3900円",
    "EXPRESS 3000円 2500g: 送料 1400円 / 合計 4400円",
    "STORE_PICKUP 2000円 800g: 送料 0円 / 合計 2000円",
)
# 改定の1行（本文の解説に、右側の行がそのまま書いてあること）
REVISIONS = {
    "SwitchVersion": ("case EXPRESS -> 1_000;",
                      "case EXPRESS -> order.weightGrams() <= 2_000 ? 900 : 1_400;"),
    "StrategyVersion": ("return 1_000;",
                        "return order.weightGrams() <= 2_000 ? 900 : 1_400;"),
    "EnumVersion": ("return 1_000;",
                    "return order.weightGrams() <= 2_000 ? 900 : 1_400;"),
    "MapVersion": ("return 1_000;",
                   "return order.weightGrams() <= 2_000 ? 900 : 1_400;"),
}


def campaign_expected():
    lines = []
    for day, free in (("2026-11-30", False), ("2026-12-01", True), ("2026-12-07", True), ("2026-12-08", False)):
        express = 0 if free else 1000
        lines += [
            f"{day} STANDARD 4800円: 送料 600円 / 合計 5400円",
            f"{day} EXPRESS 3000円: 送料 {express}円 / 合計 {3000 + express}円",
            f"{day} STORE_PICKUP 2000円: 送料 0円 / 合計 2000円",
        ]
    return tuple(lines)


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def flatten(text):
    # 前後に改行を付け、行の途中から一致したものを同じとみなさない
    return "\n" + "\n".join(line.strip() for line in text.splitlines()) + "\n"


def run(name, source, folder):
    folder.mkdir()
    (folder / f"{name}.java").write_text(source, encoding="utf-8")
    subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(folder), str(folder / f"{name}.java")], check=True)
    result = subprocess.run(["java", "-Dstdout.encoding=UTF-8", "-cp", str(folder), name],
                            capture_output=True, check=True)
    return tuple(result.stdout.decode("utf-8").splitlines())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    page = read(PAGE)
    blocks = CHECKED.findall(page)
    assert {name for name, _ in blocks} == {f"{v}.java" for v in VERSIONS + CAMPAIGNS}, blocks
    for name, block in blocks:
        # 本文では、メソッドの一部だけを載せるときに字下げを外しているので、行ごとの前後の空白は比べない
        assert flatten(block) in flatten(read(FOLDER / name)), (name, "本文のコードが examples/day1 のファイルと違う", block)
    print(f"OK: 本文のコード {len(blocks)} 個が examples/day1 のファイルと同じ")

    with tempfile.TemporaryDirectory(prefix="code-design-day1-") as temp:
        root = Path(temp)
        for name in VERSIONS:
            source = read(FOLDER / f"{name}.java")
            assert run(name, source, root / name) == EXPECTED, name
            old, new = REVISIONS[name]
            assert source.count(old) == 1, (name, old)
            assert new in page, (name, "改定の行が本文にない", new)
            assert run(name, source.replace(old, new), root / f"{name}-revised") == REVISED, name
        for name in CAMPAIGNS:
            assert run(name, read(FOLDER / f"{name}.java"), root / name) == campaign_expected(), name
    print("OK: switch・Strategy・enum に持たせる形・Map で選ぶ形が、例の注文で同じ送料（改定の前も後も）")
    print("OK: 期間限定の送料無料の4つの形が、同じ日付・同じ注文で同じ送料（期間の中だけお急ぎ便が無料）")


if __name__ == "__main__":
    main()
