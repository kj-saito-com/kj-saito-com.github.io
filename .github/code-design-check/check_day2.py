"""Day 2（Factory ― 送料の部品を、設定を使って組み立てる）のコードを確かめる。

- 本文の ```java のうち、直前に <!-- code-check: ファイル名 --> を付けたものが、
  code_design/examples/day2/ のそのファイルの一部と同じであること
- 今のコード（BeforeVersion）のお急ぎ便の計算が、Day 1 の改定後の行（check_day1.py の REVISIONS）と同じこと
- 案A（forMethod に送料無料ラインの値を渡す：CallerVersion）と案B（forMethod に設定をまるごと渡す：FactoryVersion）が、
  同じ設定・同じ注文で同じ送料になり、カートの送料と確定の送料がそろうこと。送料無料ラインが5,000円のときは、今のコードとも同じこと
- 4節の答え（お急ぎ便の重さの境目も設定する：CallerExpressVersion・FactoryExpressVersion）も同じく一致し、
  境目を3,000gにすると、2,500gのお急ぎ便が900円になること。送料無料ラインと境目の両方を変えたときも、両方が効くこと

使い方（リポジトリ直下で）：python3 .github/code-design-check/check_day2.py
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_day1 import CHECKED, REVISIONS, flatten, read, run  # noqa: E402

PAGE = Path("code_design/day2.md")
FOLDER = Path("code_design/examples/day2")
VERSIONS = ["BeforeVersion", "CallerVersion", "FactoryVersion", "CallerExpressVersion", "FactoryExpressVersion"]

ORDERS = (  # (配送方法, 商品の合計, 重さ)
    ("STANDARD", 3800, 1200),
    ("STANDARD", 4000, 1200),
    ("STANDARD", 5000, 1200),
    ("EXPRESS", 3000, 2000),
    ("EXPRESS", 3000, 2500),
    ("STORE_PICKUP", 2000, 800),
)


def fee(method, subtotal, weight, threshold, weight_limit):
    if method == "STANDARD":
        return 0 if subtotal >= threshold else 600
    if method == "EXPRESS":
        return 900 if weight <= weight_limit else 1400
    return 0


def expected(label, threshold, weight_limit):
    return tuple(
        f"{label} {method} {subtotal}円 {weight}g: カートの送料 {f}円 / 確定の送料 {f}円"
        for method, subtotal, weight in ORDERS
        for f in [fee(method, subtotal, weight, threshold, weight_limit)]
    )


EXPECTED = {
    "BeforeVersion": expected("固定 5000円", 5000, 2000),
    "CallerVersion": expected("設定 5000円", 5000, 2000) + expected("設定 4000円", 4000, 2000),
    "FactoryVersion": expected("設定 5000円", 5000, 2000) + expected("設定 4000円", 4000, 2000),
    "CallerExpressVersion": expected("設定 5000円・2000g", 5000, 2000) + expected("設定 5000円・3000g", 5000, 3000)
    + expected("設定 4000円・3000g", 4000, 3000),
    "FactoryExpressVersion": expected("設定 5000円・2000g", 5000, 2000) + expected("設定 5000円・3000g", 5000, 3000)
    + expected("設定 4000円・3000g", 4000, 3000),
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    page = read(PAGE)
    blocks = CHECKED.findall(page)
    assert {name for name, _ in blocks} == {f"{v}.java" for v in VERSIONS}, blocks
    for name, block in blocks:
        assert flatten(block) in flatten(read(FOLDER / name)), (name, "本文のコードが examples/day2 のファイルと違う", block)
    print(f"OK: 本文のコード {len(blocks)} 個が examples/day2 のファイルと同じ")

    # 本文の表に書いた例（4,000円ちょうどは、ラインが4,000円なら無料、5,000円なら600円。境目3,000gなら2,500gは900円）
    assert "設定 4000円 STANDARD 4000円 1200g: カートの送料 0円 / 確定の送料 0円" in EXPECTED["FactoryVersion"]
    assert "設定 5000円 STANDARD 4000円 1200g: カートの送料 600円 / 確定の送料 600円" in EXPECTED["FactoryVersion"]
    assert "設定 5000円・3000g EXPRESS 3000円 2500g: カートの送料 900円 / 確定の送料 900円" in EXPECTED["FactoryExpressVersion"]

    # 今のコードは、Day 1 の改定後（部品に任せる形）から始まる。お急ぎ便の計算が Day 1 の改定の行と同じこと
    assert REVISIONS["StrategyVersion"][1] in read(FOLDER / "BeforeVersion.java"), "お急ぎ便の計算が Day 1 の改定後と違う"

    with tempfile.TemporaryDirectory(prefix="code-design-day2-") as temp:
        root = Path(temp)
        for name in VERSIONS:
            assert run(name, read(FOLDER / f"{name}.java"), root / name) == EXPECTED[name], name
    print("OK: 今のコードと、案A・案Bが、例の設定と注文で同じ送料（カートと確定もそろう）")
    print("OK: お急ぎ便の重さの境目も設定する答えの2案が、同じ送料（境目3,000gなら2,500gは900円）")


if __name__ == "__main__":
    main()
