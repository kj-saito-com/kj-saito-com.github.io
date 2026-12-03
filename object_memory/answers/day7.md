---
layout: default
title: "Day 7: いつまで生きるか：オブジェクトの寿命 - 解答例"
---
# Day 7: いつまで生きるか：オブジェクトの寿命 - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 5節「GC ルートからたどれる間は、回収されない」の確認の問い（★）

1. **なります。** 注文 B001 を指していたのは、`print` のローカル変数 `order` だけです。`print` が終わると `order` はなくなるので、GC ルートからの道のりがありません。
2. **`OrderCache` の `Map` から、注文 A001 への矢印** を外します。コードは、`OrderCache` の中で `orders.remove("A001")` を呼ぶ形になります。注文への矢印は、この1本だけです。`INSTANCE` から始めても、`main` の変数 `cache` から始めても、`OrderCache → Map → 注文 A001` を通るので、これで回収の対象になります。`INSTANCE` は `final` なので付け替えられず、付け替えられたとしても、ほかの編集中の注文まで失われます。
3. **なりません。** `history` からの矢印と、`order` からの矢印は外れましたが、`INSTANCE → OrderCache → Map → 注文 C001` の道のりが残っています。3本のうち2本を外しても、1本残っていれば回収されません。

**書けていればよいこと**：「`null` にしたから」「`remove` したから」だけでなく、**GC ルートからの道のりが残っているかどうか** で答えられていれば完了です。

## 演習1：写しを取っておき、閉じたら取り除く

### 予想と実行結果

1. ノートの数量は **5** と表示されます。キャッシュの `Map` に入っているのは、画面と同じ注文を指す矢印だからです。
2. キャッシュは **1件** で、注文 A001 の実体も残っています。`screen = null` で外れるのは、`screen` から編集画面への矢印だけです。

**書けていればよいこと**：予想は外れていてかまいません。「キャッシュには、入れたときの内容が入ると思っていた」「画面を使い終われば、注文も一緒に消えると思っていた」のように、**どの矢印を見落としていたか** が書けていれば完了です。

### 書き換える前の問い

1. **写し** が残ります。道のりは `INSTANCE → OrderCache → Map → 写し` です。画面と注文は回収の対象になりますが、写しは、編集した注文の数だけ（注文番号ごとに1件）増えていきます。一覧画面にも「編集中」と出たままです。
2. **編集の途中の内容が、一覧画面に出ます。** 閉じるまでの間、画面とキャッシュが、同じ注文を指しているからです。

この2つは、別々の問題です。写しにすることと、取り除くことの、両方が必要です。

### `OrderCache.java`

<!-- code-check: solutions/src/main/java/com/example/objmem/day7/OrderCache.java -->
```java
    private final Map<String, OrderSnapshot> orders = new ConcurrentHashMap<>();   // 注文番号 → 注文の写し
```

<!-- code-check: solutions/src/main/java/com/example/objmem/day7/OrderCache.java -->
```java
    /** 編集中の注文の、今の内容を写し取って、取っておく。 */
    public void put(Order order) {
        orders.put(order.getOrderId(), OrderSnapshot.of(order));
    }

    /** 編集を終えた注文を取り除く。 */
    public void remove(String orderId) {
        orders.remove(orderId);
    }

    /** 編集中の注文の内容を、一覧画面に出す形で返す。 */
    public String show(String orderId) {
        OrderSnapshot order = orders.get(orderId);
        return order == null ? "編集中ではありません" : order.toString();
    }
```

### `EditScreen.java` の `close`

<!-- code-check: solutions/src/main/java/com/example/objmem/day7/EditScreen.java -->
```java
    /** 画面を閉じる。閉じたあとの画面は使わない。 */
    public String close() {
        OrderCache.getInstance().remove(order.getOrderId());
        return order.getOrderId() + "の編集を終えました";
    }
```

直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
開いたとき　　　：A001[ノート×2, ペン×1]
数量を変えたあと：A001[ノート×2, ペン×1]
A001の編集を終えました
閉じたあと　　　：キャッシュに0件
```

**解説**

- 写しの代わりに、開いたときに作った文字列（`order.toString()`）を取っておいても、条件を満たします。`String` も不変だからです。あとで明細の件数や数量を使うなら、`OrderSnapshot` のように項目を分けて持つほうが便利です。
- Day 4 のコピーコンストラクタのように、可変の `Order` を明細まで複製して入れても、テストは緑になります。ただし、「キャッシュに入れるものは、不変にする」という条件は満たしません。キャッシュはみんなで使うので、どこかで書き換えられると、全員に見えてしまいます。**みんなで使うものには、不変のもの** を入れます。
- `OrderSnapshot` が不変だといえるのは、フィールドを付け替えられず、明細のリストが変更できず（`List.copyOf`）、リストの中の `Item` も、`String` と `int` だけを持つ `record` だからです。
- `OrderCache` に、全部を取り除く `clear` を書いて `close` で呼ぶと、`1つの画面を閉じても、ほかの編集中の注文は残る` が赤になります。

## 演習2：GC ルートからたどれるかを読む

| | 正解 | GC ルートからの道のりと理由 |
|---|---|---|
| (a) | 回収の対象になる | なし。`order` は、メソッドが終わるとなくなる |
| (b) | 残る | `HISTORY` → リスト → 注文 B001。`order` を `null` にしても、リストからの矢印は残る |
| (c) | 回収の対象になる | なし。`latest` は、C002 に付け替わった。C001 を指しているものは、もうない |
| (d) | 残る | `latest` → 注文 D001。リストからは取り除いたが、`latest` が指している |
| (e) | 回収の対象になる | なし。`popular` → ノートの明細、の矢印はあるが、明細から注文への矢印はない。残るのは明細だけ |

この表は、矢印をたどって決まる正解です。`Exercise2Main` では、ふつう (a)・(c)・(e) が「回収の対象になった」、(b)・(d) が「残っている」と表示されます。(a)・(c)・(e) が「残っている」と表示されても、GC がまだ動いていないだけなので、道のりが「なし」と書けていれば正解です。

**解説**

- (b) と (d) は、`null` を入れたり、リストから取り除いたりしています。それでも残るのは、**別の道のり** があるからです。
- (c) で `latest` に C002 を入れると、C001 への矢印が外れます。C002 のほうは、(d) で `latest` を D001 に付け替えるまで、残っています。
- (e) は、**矢印の向き** が大切です。注文は明細をたどれますが、明細から注文へは戻れません。もし `OrderItem` に「自分が入っている注文」を指すフィールドがあれば、`popular` → 明細 → 注文 とたどれるので、注文も、その中のほかの明細も残ります。
