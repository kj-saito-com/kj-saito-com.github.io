---
layout: default
title: "Day 2: 同じとは何か：== と equals - 解答例"
---
# Day 2: 同じとは何か：== と equals - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：番号で注文を探すメソッドを直す

### 予想と実行結果

1. **「一覧から取り出した番号」では `A002[ペン×1]`、「画面で入力した番号」では `null` が表示されます。** `findById` が、番号を `==` で比べているためです。
2. **別の実体を指しています。** `fromList` は、一覧の注文が持っている番号と同じ実体を指します。`fromScreen` は、`new` で新しく作った実体を指します。中身はどちらも `A002` です。

**書けていればよいこと**：予想は外れていてかまいません。「中身が同じなら `==` で `true` になると思っていた」のように、**`==` が何を比べていると思っていたか** と、図2-1 のどこが違ったかが書けていれば完了です。

### 実装する前の問い

1. **見つかりません。** 今の `OrderId` には `equals` が書かれていない（親クラスもない）ので、`Object` の `equals` が使われます。それは `==` と同じで、同じ実体かどうかを比べます。`equals` という名前のメソッドを呼んでも、中身を比べるとは限りません。
2. **見つかりません。** `record` が用意するのは `equals` の中身です。`==` は、`record` でも矢印の先が同じ実体かを比べます。

つまり、**「中身を比べる `equals` があること」と「それを呼ぶこと」の両方** が必要です。

### `OrderId.java`

<!-- code-check: solutions/src/main/java/com/example/objmem/day2/OrderId.java -->
```java
public record OrderId(String value) {
}
```

### `OrderFinder.java` の `findById`

<!-- code-check: solutions/src/main/java/com/example/objmem/day2/OrderFinder.java -->
```java
    public Order findById(List<Order> orders, OrderId orderId) {
        for (Order order : orders) {
            if (order.getOrderId().equals(orderId)) {
                return order;
            }
        }
        return null;
    }
```

直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
一覧から取り出した番号：A002[ペン×1]
画面で入力した番号：A002[ペン×1]
```

**解説**

- 雛形でも、`一覧から取り出した番号で探すと、見つかる` は最初から緑でした。同じ実体で試しているからです。**同じかどうかを確かめるテストでは、中身が同じ別の実体を使います。**
- テストでは、番号の文字列も `"A00" + number` とつないで作っています。`"A002"` と直接書くと、文字列を `==` で比べるまちがいが見つからないためです。
- `order.getOrderId().value().equals(orderId.value())` と書いても、注文は見つかります。ただし、番号を比べる場所のすべてで `value()` を取り出すことになります。`OrderId` に中身を比べる `equals` があれば、`List.contains` や `HashMap` のキーにも、そのまま使えます。
- `findById` には「どの注文にも番号が付いている」という約束があります。番号がない注文も混ざる一覧なら、`orderId.equals(order.getOrderId())` と、`null` にならないほうの `equals` を呼びます。

## 演習2：同じ注文かどうかを、番号で決める

### 予想と実行結果

1. **「編集のあと」は3件になります。** 明細が違うので、`equals` が `false` になり、「同じ注文はない」と判断されて、最後に足されます。
2. **「新規の注文」は1件になります。** 番号がどちらも `null` で、明細も同じなので、`equals` が `true` になります。2件目を足すときに「同じ注文がある」と判断され、1件目と入れ替わります。

**書けていればよいこと**：予想は外れていてかまいません。`put` の `indexOf` が `Order` の `equals` を使っていることと、その `equals` が番号と明細の両方を比べていたことに触れて、理由が書けていれば完了です。

### 実装する前の問い

1. **同じ注文です。** 明細が違うのは、同じ注文の編集前と編集後だからです。会社で「注文 A002 の件ですが」と話すとき、明細を変えても、別の注文の話にはなりません。
2. **1件になります。** `Objects.equals(null, null)` は `true` なので、番号がない注文は、すべて同じ注文とみなされます。明細が違っていても1件にまとめられるので、直す前よりも、なくなる注文が増えます。

### `Order.java` の `equals` と `hashCode`

<!-- code-check: solutions/src/main/java/com/example/objmem/day2/Order.java -->
```java
    @Override
    public boolean equals(Object o) {
        if (this == o) {
            return true;   // 自分自身とは、番号がなくても同じ
        }
        return o instanceof Order other
                && orderId != null
                && orderId.equals(other.orderId);
    }

    @Override
    public int hashCode() {
        return Objects.hashCode(orderId);   // equals で比べる番号だけから計算する（null なら 0）
    }
```

直したあとで `Exercise2Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
編集の前：2件
編集のあと：2件
[A001[ノート×2], A002[ペン×3]]
新規の注文：2件
```

**解説**

- `this == o` は、**`==` を使うのが正しい場面** です。知りたいのは、同じ実体かどうかだからです。この行がないと、番号がない注文は、自分自身とも「別」と判定されます。すると、一覧に入っている新規の注文を `indexOf` や `remove` で探しても、見つかりません。
- `orderId != null` を確かめてから `orderId.equals(…)` を呼ぶので、`NullPointerException` は起きません。相手の番号だけが `null` のときは、`orderId.equals(null)` が `false` を返します。
- `hashCode` を `orderId.hashCode()` と書くと、番号がない注文を `HashSet` に入れたときなどに `NullPointerException` になります。`Objects.hashCode(orderId)` なら、番号がない注文では `0` を返します。`equals` で別と判定される2つが、同じ `hashCode` になるのは、かまいません。守る必要があるのは、「`equals` で同じなら、`hashCode` も同じ」のほうです。
- `OrderBoard` は、1行も直していません。`indexOf` がどう比べるかは、要素のクラスの `equals` で決まります。

## 演習3：何を比べているかを読む

| | 表示される値 | 理由 |
|---|---|---|
| (a) | `false` | `typed` は、実行中に文字列をつないで作った、新しい実体。`saved` とは中身が同じでも、別の実体 |
| (b) | `true` | `String` の `equals` は、中身を比べる |
| (c) | `true` | コードに直接書いた -128〜127 の数を `Integer` に入れると、同じ値なら同じ実体を使い回すと決まっている |
| (d) | `false` | `new` を2回しているので、実体は2つ。`OrderId` が `record` でもクラスでも、`==` の結果は同じ |
| (e) | `true` | `r = p` は矢印のコピー。`p` と `r` は、同じ実体を指す |
| (f) | `false` | `Long` の `equals` は、相手が `Long` でなければ `false` を返す。`1` は `int` なので、`Integer` に変わってから渡される。中身の数は同じでも、型が違う |

**業務のコードでは使わないほうがよい比べ方**：**(c)** です。`==` は同じ実体かどうかを比べていて、`100` だから、たまたま期待どおりになっています。番号や件数が 128 以上になると、結果がどうなるか決まっていません。`x.equals(y)` と書きます。

**解説**

- (e) も `==` で `true` になっていますが、「同じ実体かどうか」を知りたいのなら、正しい比べ方です。「同じ番号かどうか」を知りたいのなら、`p.equals(r)` と書きます。
- (f) は、ID を `Long` で持つエンティティで起きやすいまちがいです。`memberNo.equals(1L)` と、型をそろえれば `true` になります。コンパイルエラーにならないのは、`equals` が、どんな型でも受け取れる（引数が `Object`）ためです。
