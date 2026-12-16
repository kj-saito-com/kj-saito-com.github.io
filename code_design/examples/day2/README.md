# Day 2 の比較のコード

「[コードの設計とデザインパターン](../../index.md)」の Day 2 で読むコードです。本文のコードは、ここから取り出しています。動かさなくても、Day 2 は受講できます。

| フォルダ | 中身 |
|---|---|
| `1-web/` | 最初にあるもの。予約の入口は、Web だけ |
| `2-recurring/` | 定期予約を足したもの。`copied`・`factory`・`webcreate` の3つの形がある |
| `3-expiry/` | さらに、仮予約に失効の日時を持たせたもの。3つの形と、結果を確かめる `Day2Check.java` |

| 形 | 予約の組み立てを書く場所 |
|---|---|
| `copied` | Web と定期予約の、それぞれのクラス |
| `factory` | `ReservationFactory` |
| `webcreate` | Web のクラスの、公開したメソッド `buildTentative` |

`2-recurring/` と `3-expiry/` を見比べると、失効の日時を足すときに変わったファイルが分かります。

## 動かし方

JDK 21 があれば動きます。この README のあるフォルダで、次を実行します（Windows のコマンドプロンプトでも同じです）。

```
cd 3-expiry
javac -encoding UTF-8 -d out Day2Check.java
java -cp out Day2Check
```

最後に「すべて OK」と出れば、どの形も仕様どおりに動いています。
