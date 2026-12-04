"""改修案：申請の件数を数える部品（レビューの対象）"""
from status import LABELS


class RequestCounter:
    """アプリの起動時に1つだけ作り、どのリクエストの処理からも使う。"""

    def __init__(self, request_list):
        self.request_list = request_list
        self.status = ""   # 数える条件

    def set_status(self, status):
        self.status = status

    def count(self):
        return len(self.request_list.search(LABELS[self.status]))
