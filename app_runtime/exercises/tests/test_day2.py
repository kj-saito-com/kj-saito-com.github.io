"""Day 2 の観察用プログラムのテスト：何度動かしても、同じ順・同じ結果になり、ページに載せた記録と同じになる。"""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))

from pagelog import blocks, normalize  # noqa: E402


def run(mode):
    return subprocess.run([sys.executable, "day2/run.py", mode], cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8", timeout=60, check=True).stdout


class Day2Test(unittest.TestCase):
    def test_same_record_every_time(self):
        pages = dict(blocks("day2.md"))
        self.assertEqual(set(pages), {"day2 field", "day2 argument"})
        for mode, numbers in (("field", (2, 2)), ("argument", (5, 2))):
            for _ in range(5):
                output = normalize(run(mode))
                self.assertEqual(output, pages[f"day2 {mode}"])
            for user, number in zip(("佐藤さん", "鈴木さん"), numbers):
                self.assertRegex(output, rf"{user}.*→ {number}件")
            # 2人の処理は別のスレッドで進み、同じ1つの部品を使う
            self.assertIn("thread=2", output)
            self.assertNotIn("thread=3", output)
            self.assertNotIn("counter=2", output)


if __name__ == "__main__":
    unittest.main()
