"""契約先の備品カタログ（教材用の架空のサービス）。本物のサービスの代わりに、ここで答えを返す。"""
import os

# カタログが返す情報。契約単価は、社外にも、申請する人にも見せない約束になっている
_ITEMS = [
    {"name": "モニター（24インチ）", "contract_price": 21800},
    {"name": "モニター（27インチ）", "contract_price": 32400},
    {"name": "モニターアーム", "contract_price": 9800},
    {"name": "外付けキーボード", "contract_price": 4200},
]


def find_items(keyword):
    api_key = os.environ["CATALOG_API_KEY"]
    return _request_catalog(keyword, api_key)


def _request_catalog(keyword, api_key):
    if api_key != "demo-catalog-key":
        raise PermissionError("カタログの API キーが違います")
    return [item for item in _ITEMS if keyword in item["name"]]
