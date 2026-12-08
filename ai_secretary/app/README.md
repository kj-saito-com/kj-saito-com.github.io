# 秘書アプリ（ローカル版）

教材「[AI秘書を動かして、仕組みを調べる](https://kj-saito-com.github.io/ai_secretary/)」の演習で使う、秘書アプリのローカル版です。Python・FastAPI で動き、標準では Ollama のモデル（`qwen3.5:4b`）につなぎます。資料は教材の架空の連絡だけで、公開版のページと同じファイル（`../_data/documents.json`・`prompt.json`）を読みます。

準備と起動のしかたは、教材の「[ローカル版の準備](https://kj-saito-com.github.io/ai_secretary/setup)」を見てください。

```
python -m venv .venv
.venv\Scripts\activate            # Mac は source .venv/bin/activate
pip install -r requirements.txt
python start.py                   # http://127.0.0.1:8000/
```

| ファイル | 中身 |
|---|---|
| `start.py` | 起動。`--provider`（ollama / openai。OpenAI API はこの引数で選んだときだけ）、`--model`、`--base-url`、`--port` |
| `secretary/rag.py` | 検索（2文字の並びの重なり）、モデルに送る文章、引用元の取り出し |
| `secretary/llm.py` | Ollama と OpenAI API への接続。つながらなくても、もう一方へ切り替えない。API キーは環境変数 `OPENAI_API_KEY` から読み、画面に返さない |
| `secretary/data.py` | 資料と、索引の時点（水曜 21:00・金曜 20:50） |
| `secretary/app.py` | 画面と API（`/api/ask`・`/api/records`・`/api/config`） |
| `static/` | 画面（HTML・CSS・JavaScript） |
| `tests/` | テスト。モデルの応答は固定（`FixedClient`）で、実際のモデルは使わない |

テスト：`python -m unittest discover tests`
