# Day 1 の比較のコード

「[コードの設計とデザインパターン](../../index.md)」の Day 1 で読むコードです。本文のコードは、ここから取り出しています。動かさなくても、Day 1 は受講できます。

| フォルダ | 中身 |
|---|---|
| `1-monthly/` | 最初にあるもの。支払い方法は、月次請求だけ |
| `2-card/` | カード払いを足したもの。`switchform` と `strategy` の2つの形がある |
| `3-prepaid/` | さらに前払いを足したもの。2つの形と、結果を確かめる `Day1Check.java` |

`2-card/` と `3-prepaid/` を見比べると、前払いを足すときに変わったファイルが分かります。

## 動かし方

JDK 21 があれば動きます。この README のあるフォルダで、次を実行します（Windows のコマンドプロンプトでも同じです）。

```
cd 3-prepaid
javac -encoding UTF-8 -d out Day1Check.java
java -cp out Day1Check
```

最後に「すべて OK」と出れば、どちらの形も仕様どおりに動いています。
