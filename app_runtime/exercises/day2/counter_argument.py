"""直した案：数える条件を、部品に覚えさせず、数えるたびに渡す"""
from status import LABELS


class RequestCounter:
    """アプリの起動時に1つだけ作り、どのリクエストの処理からも使う。"""

    def __init__(self, request_list):
        self.request_list = request_list

    def count(self, status):
        return len(self.request_list.search(LABELS[status]))
