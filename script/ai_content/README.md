# 教材と公開対象の検出

Jekyll でビルドしたあとの `_site` と、公開用ワークフロー・トップページ・教材の設定を照らし合わせ、公開する教材とページの一覧を順番どおりに作ります。ファイルは書き出しません。

リポジトリ直下で実行します（Python 3.9 以上）。

```
python3 -m pip install -r script/ai_content/requirements.txt

# テスト（ビルドした _site は要らない）
python3 -m unittest script.ai_content.tests.test_discover

# ビルドした _site でも、教材ごとの件数を確かめる
AI_CONTENT_SITE=_site python3 -m unittest script.ai_content.tests.test_discover

# 公開する教材だけを確かめる
python3 -m script.ai_content.discover --site _site --scope publish

# 公開停止中の教材も含めて、PR のビルドの構造を確かめる（件数だけを返す）
python3 -m script.ai_content.discover --site _site --scope preview-check
```

終了コードは、0 が成功、2 が設定・入力の不備、3 が公開範囲・整合性の違反、4 が入出力の失敗です。

教材を足したり減らしたりして件数が変わったら、理由を確かめてから、テストの `BASELINE` を直します。
