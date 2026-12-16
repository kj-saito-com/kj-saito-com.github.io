# Day 4 の比較のコード

「[コードの設計とデザインパターン](../../index.md)」の Day 4 で読むコードです。本文のコードは、ここから取り出しています。動かさなくても、Day 4 は受講できます。

| フォルダ | 中身 |
|---|---|
| `1-mail/` | 最初にあるもの。確定・取消のあとにするのは、メールだけ |
| `2-cleaning/` | 清掃の手配と、受付スタッフへの通知を足したもの |
| `3-calendar/` | 共有カレンダーを足したもの。結果を確かめる `Day4Check.java` もある |
| `4-entry-code/` | 確定のメールに、入室用の暗証番号を載せたもの。結果を確かめる `Day4CodeCheck.java` もある |

`2-cleaning/` からあとのフォルダには、2つの形があります。

| 形 | 保存のあとの処理を書く場所 |
|---|---|
| `sequential` | `ReservationService` の確定・取消のメソッドから、順に呼ぶ |
| `listener` | 受け手のクラス。`ReservationService` は、確定・取消を受け手に知らせる |

`2-cleaning/` と `3-calendar/` を見比べると、共有カレンダーを足すときに変わったファイルが分かります。

## 動かし方

JDK 21 があれば動きます。この README のあるフォルダで、次を実行します（Windows のコマンドプロンプトでも同じです）。

```
cd 3-calendar
javac -encoding UTF-8 -d out Day4Check.java
java -cp out Day4Check
```

最後に「すべて OK」と出れば、どちらの形も仕様どおりに動いています。`4-entry-code/` は、`Day4Check` を `Day4CodeCheck` に読み替えてください。
