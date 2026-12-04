"""ページに載せた「ネットワーク」の表が、同じページに載せたログと合っているかを確かめる。

記録だけで進む受講者が、表のリクエスト ID でログの行を探せるように、ID・メソッド・パス・応答コードをそろえる。
"""
import re
import unittest

from pagelog import SITE

# 表の書き方：| requests | GET | 302 | /login | b23132b7 | のように、最後の列がリクエスト ID
ROW = re.compile(r"^\|(.+)\| ([0-9a-f]{8}) \|$", re.M)


class NetworkTableTest(unittest.TestCase):
    def test_tables_match_the_logs(self):
        for day, count in (("day1", 3), ("day3", 4), ("day4", 6), ("day5", 8)):
            page = (SITE / f"{day}.md").read_text(encoding="utf-8")
            # 条件ごとに別の折りたたみなので、折りたたみの中の表は、同じ折りたたみの中のログだけと比べる
            parts = re.split(r"(?=<details)|(?<=</details>)", page)
            self.assertEqual(sum(self.check(day, part) for part in parts), count, day)

    def check(self, day, part):
        logs = {m[1]: (m[2], m[3], m[4], m[5]) for m in re.finditer(
            r"\[access\] .*request_id=(\S+) (\S+) (\S+) (\d+)(?: location=(\S+))?$", part, re.M)}
        rows = ROW.findall(part)
        for cells, request_id in rows:
            with self.subTest(page=day, request_id=request_id):
                method, path, status, location = logs[request_id]
                cells = [cell.strip() for cell in cells.split("|")]
                self.assertIn(status, cells)
                if f"`{method} {path}`" not in cells:          # メソッドとパスを1つの列に書く表もある
                    self.assertIn(path.rsplit("/", 1)[-1], cells)
                    self.assertTrue(method in cells or day == "day3", cells)   # Day 3 の表は GET だけなので、列がない
                if location:
                    self.assertIn(location, cells)
        # Day 5 の条件2・3は、表ではなく文で書いている
        for login, page_id in re.findall(r"ログインの `X-Request-ID` は (\w{8})、一覧は (\w{8})", part):
            with self.subTest(page=day, request_id=page_id):
                self.assertEqual(logs[login], ("POST", "/login", "200", None))
                self.assertEqual(logs[page_id], ("GET", "/requests", "200", None))
        return len(rows)


if __name__ == "__main__":
    unittest.main()
