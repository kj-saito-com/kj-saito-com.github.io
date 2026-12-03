---
layout: default
title: "Day 3: 変わるのか：可変と不変 - 解答例"
---
# Day 3: 変わるのか：可変と不変 - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：注文の明細を、外から変えられないようにする

### 予想と実行結果

1. **4件になります。** 確認画面を1回表示するたびに、注文の明細に「送料」の行が1つ増えます。
2. **増えることがあります。** `private` は `items` という名前を外から使えなくし、`final` は `items` の矢印の付け替えを止めます。どちらも、矢印の先のリストに足し引きすることは止めません。`getItems` が矢印を返しているので、外からも同じリストに足せます。

**書けていればよいこと**：予想は外れていてかまいません。「`private` だから外からは変えられないと思っていた」「`final` なら中身も変わらないと思っていた」のように、**何が守ってくれると思っていたか** と、図3-1 のどこが違ったかが書けていれば完了です。

### 実装する前の問い

1. **注文の明細は増えなくなります。** 返すのは別のリストなので、受け取った側が足しても、注文のリストは変わりません。**ただし、まちがいには気づけません。** `add` は成功するので、明細を足したつもりの人は、足されていないことを知らないまま進みます。`List.copyOf` なら、`add` したその場で例外になります。
2. **受け取っていたリストも、増えて見えます。** `Collections.unmodifiableList(items)` は、注文が持っているリストをのぞく窓口です（Day 3 の図3-2）。`addItem` で元のリストが増えれば、窓口から見えるものも増えます。

### `Order.java` のコンストラクタと `getItems`

<!-- code-check: solutions/src/main/java/com/example/objmem/day3/Order.java -->
```java
    public Order(String orderId, List<OrderItem> items) {
        this.orderId = orderId;
        this.items = new ArrayList<>(items);   // 自分専用のリストに入れ直す。addItem で足せるように ArrayList にする
    }
```

<!-- code-check: solutions/src/main/java/com/example/objmem/day3/Order.java -->
```java
    public List<OrderItem> getItems() {
        return List.copyOf(items);   // 変更できない、別のリストを返す
    }
```

`ArrayList` を使うので、ファイルの先頭に `import java.util.ArrayList;` を足します。

### 例外が起きた場所

`Order` だけを直して `Exercise1Main` を実行すると、次のような例外が出ます（行番号は、書き方によって変わります）。

<!-- code-check: skip 実行結果 -->
```
注文の明細：2件
Exception in thread "main" java.lang.UnsupportedOperationException
	at java.base/java.util.ImmutableCollections.uoe(ImmutableCollections.java:142)
	at java.base/java.util.ImmutableCollections$AbstractImmutableCollection.add(ImmutableCollections.java:147)
	at com.example.objmem.day3.ConfirmView.rows(ConfirmView.java:16)
	at com.example.objmem.day3.Exercise1Main.main(Exercise1Main.java:21)
```

自分たちのクラスで一番上にあるのは、`ConfirmView.rows` です。**注文の明細を書き換えようとした場所** を、例外が教えてくれます。直す前は、送料が増えたことに気づいてから、どこで足したのかを探す必要がありました。

### `ConfirmView.java` の `rows`

<!-- code-check: solutions/src/main/java/com/example/objmem/day3/ConfirmView.java -->
```java
    public List<OrderItem> rows(Order order) {
        List<OrderItem> rows = new ArrayList<>(order.getItems());   // 画面用のリストを作り、そこに足す
        rows.add(new OrderItem("送料", 1));
        return rows;
    }
```

ここでも、ファイルの先頭に `import java.util.ArrayList;` を足します。直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
注文の明細：2件
確認画面（1回目）：[ノート×2, ペン×1, 送料×1]
確認画面（2回目）：[ノート×2, ペン×1, 送料×1]
注文の明細：2件
```

**解説**

- コンストラクタで `this.items = List.copyOf(items);` とすると、渡した側とは切り離せますが、`addItem` が例外になります。**途中で変えるものは `ArrayList` で持ち、変えないものは `List.copyOf` で持つ**、と使い分けます。
- 雛形でも、`明細の最後に、送料の行を足して返す` は最初から緑でした。1回だけ呼んで戻り値を見るテストでは、この問題は見つかりません。「2回呼んでも同じ結果になること」と「呼んだあとも、元の注文が変わっていないこと」を確かめます。
- `ConfirmView` だけを直しても、今回の表示は正しくなります。それでも `Order` を直すのは、`getItems` を使う場所が、ほかにも増えるからです。使う側の全員が気をつけるよりも、`Order` が守るほうが確実です。

## 演習2：入れ物と中身を区別する

### 予想と実行結果

**どちらも `5` になります。** `copied` と `original` は別のリストですが、欄から出る矢印は、同じ明細を指しています（Day 3 の図3-3）。`copied.get(0)` で取り出したのは、その明細の矢印です。`setQuantity(5)` は、1つしかないノートの明細を変えます。

**書けていればよいこと**：予想は外れていてかまいません。「変更できないリストだから、数量も変えられないと思っていた」「`copyOf` なので、明細も複製されると思っていた」のように、**何が変わらない、または複製されると思っていたか** が書けていれば完了です。

### 確認の問い

1. **注文が持っている明細の数量も、`5` になります。** `getItems()` が返すのは、注文のリストとは別のリストです。しかし、中の矢印は、注文が持っている明細と同じ実体を指しています。守られているのは、明細を足したり取り除いたりすること（入れ物）だけです。
2. **変えられないもの**：`memberId` と `items` の矢印（付け替えられない）、`items` のリスト（足し引きできない）、`memberId` の文字列（`String` は不変）。**変えられるもの**：リストの中の、各 `OrderItem` の数量。カートを作るときに渡した側が、同じ明細を指しているので、渡した側からも変えられます。

**書けていればよいこと**：1 は、「リストは別だが、明細は同じ実体」という理由が書けていれば完了です。2 は、「リストには足せないが、明細の数量は変えられる」ことが書けていれば完了です。

数量まで変わらないようにするには、明細も複製するか、明細を不変（`record` など）にします。どちらを選ぶかは、Day 4 で扱います。

## 演習3：変わるかどうかを読む

| | 表示される値 | 理由 |
|---|---|---|
| (a) | `2件` | `final` が止めるのは、`names` の矢印の付け替えだけ。矢印の先のリストには足せる |
| (b) | `view は 0件、copy は 3件` | `view` は `base` をのぞく窓口なので、`base` を空にすると、空に見える。`copy` は、`List.copyOf` を呼んだときの要素を入れた、別のリスト |
| (c) | `2件` | この `record` のコンストラクタは、受け取った矢印をそのまま持つ。`products` と `cart` は、同じリストを指している |
| (d) | `2026-04-01` | `LocalDate` は不変。`plusDays(1)` は新しい日付を返すが、戻り値を受け取っていない |
| (e) | `{A001=[ノート, 定規]}` | `found` は、`new ArrayList<>(…)` で作った別のリストなので、ペンは `Map` に入らない。`get("A001")` は、`Map` の中のリストの矢印を返すので、定規は `Map` から見ても増える。`A002` はキーがないので、その場で作った新しいリストに足しただけで、`Map` には入らない |

**解説**

- (c) を防ぐには、5節「直す：外から変えられないようにする」の `Meeting` のように、`record` のコンストラクタで `List.copyOf` に入れます。
- (e) の `A002` にも足したいときは、`productsByOrder.computeIfAbsent("A002", key -> new ArrayList<>()).add("消しゴム");` と書きます。`computeIfAbsent` は、キーがなければ、作ったリストを `Map` に入れてから返します。
