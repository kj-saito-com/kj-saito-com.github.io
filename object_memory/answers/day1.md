---
layout: default
title: "Day 1: 変数は何を持っているか：値と参照 - 解答例"
---
# Day 1: 変数は何を持っているか：値と参照 - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：割引対象を抜き出すメソッドを直す

### 予想と実行結果

1. **注文一覧は2件になります。** `selectTargets` の中の `removeIf` が、`main` の注文一覧からも取り除いてしまうためです。
2. **同じリストを指しています。** メソッドを呼び出すと、`main` の `orders` が持っている参照（矢印）が、`selectTargets` の `orders` にコピーされます。リストは複製されません。

**書けていればよいこと**：予想は外れていてかまいません。「リストが渡されるとき、複製されると思っていた」「メソッドの中の変数は別の変数だから、影響しないと思っていた」のように、**自分が描いていた図と、実際の図のどこが違ったか** が書けていれば完了です。「別の変数だから」という考えは、変数については正しく、矢印の先のリストが同じであることを見落としています。

### 実装する前の問い

1. **`targets = orders` は、矢印をコピーするだけだからです。** リストは1つのままで、`targets` と `orders` は同じリストを指します。`targets.removeIf(…)` は、その1つのリストから取り除くので、`orders` から見ても減っています。変数を増やしても、実体は増えません。
2. **`orders` からたどった金額も、変わります。** 矢印は、次のとおりです（Day 1 の図1-5）。
   - `orders → 元のリスト → 注文 A001・A002・A003・A004`
   - `targets → 新しいリスト → 注文 A002・A003`

   リストは別々ですが、新しいリストに入れたのは、注文を指す矢印です。注文は複製していないので、A002 と A003 には、`orders` からも `targets` からもたどり着きます。`setAmount` はその注文を変えるので、どちらからたどっても、変わった金額が見えます。

**書けていればよいこと**：2つ目は、「リストは別、注文は同じ」であることが矢印に表れていて、それを理由に説明できていれば完了です。リストの呼び名は自由です。`targets` の矢印を、A002 と A003 のうち、金額を変える1件だけで書いてもかまいません。

### `DiscountSelector.java` の `selectTargets`

<!-- code-check: solutions/src/main/java/com/example/objmem/day1/DiscountSelector.java -->
```java
    public List<Order> selectTargets(List<Order> orders) {
        // 新しいリストを作り、割引対象だけを入れる。orders には足し引きしない
        List<Order> targets = new ArrayList<>();
        for (Order order : orders) {
            if (order.getAmount() >= DISCOUNT_MIN_AMOUNT) {
                targets.add(order);
            }
        }
        return targets;
    }
```

`ArrayList` を使うので、ファイルの先頭に `import java.util.ArrayList;` を足します。

直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
受け付けた注文：4件
割引対象：2件
注文一覧：4件
注文一覧の合計：24500円
```

**解説**

- `removeIf` は「取り除くもの」の条件、直したコードの `if` は「残すもの」の条件です。`<` が `>=` に変わります。`>` と書くと、ちょうど 5,000円の注文が抜けてしまいます（テストの `割引対象（5,000円以上）の注文だけを、元の順番で返す` で確かめています）。
- 雛形でも、このテストは最初から緑でした。**戻り値だけを確かめるテストでは、渡したものを書き換えてしまう問題は見つかりません。** 受け取ったものを変えないはずのメソッドでは、「呼び出したあとも、元が変わっていないこと」もテストします。
- `全部が割引対象でも、元の注文一覧とは別のリストを返す` は、「取り除くものがなければ、`orders` をそのまま返す」という書き方を防ぐテストです。そのまま返すと、呼び出した側が戻り値に注文を足したときに、元の注文一覧にも増えてしまいます。しかも、全部が割引対象のときだけ起きるので、気づきにくい問題になります。このテストでは、元の注文一覧を空にしても戻り値が変わらないことも確かめています。「0件なら `orders` をそのまま返す」という書き方にも同じ問題があるので、`割引対象がなければ空のリストを返し、元の注文一覧は変わらない` で確かめています。

### 発展：別の書き方

リストを複製してから、複製したほうで `removeIf` します。`new ArrayList<>(orders)` は、`orders` と同じ注文を指す、新しいリストを作ります。

<!-- code-check: skip 別の書き方の例 -->
```java
public List<Order> selectTargets(List<Order> orders) {
    List<Order> targets = new ArrayList<>(orders);
    targets.removeIf(order -> order.getAmount() < DISCOUNT_MIN_AMOUNT);
    return targets;
}
```

`stream` を使うと、「残すものの条件」だけを書けば済みます。`filter` は元のリストを変えません。

<!-- code-check: skip 別の書き方の例 -->
```java
public List<Order> selectTargets(List<Order> orders) {
    return orders.stream()
            .filter(order -> order.getAmount() >= DISCOUNT_MIN_AMOUNT)
            .toList();
}
```

どちらの書き方でも、テストはすべて緑になります。

`toList()` が返すのは **変更できないリスト** です。呼び出した側が戻り値に `add` や `sort` をすると、例外（`UnsupportedOperationException`）になります。呼び出した側で足し引きするなら、`ArrayList` に入れて返す書き方を選びます。変更できないリストについては、Day 3 で扱います。

## 演習2：コードを読んで、矢印を追う

| | 表示される値 | 理由 |
|---|---|---|
| (a) | `3000` | `int` は値がコピーされる。メソッドの中の `amount` を変えても、呼び出し元の `amount` は変わらない |
| (b) | `3500` | 矢印がコピーされ、2つの `order` は同じ注文を指す。`setAmount` は矢印の先の注文を変えるので、呼び出し元からも見える |
| (c) | `A001` | `order = new Order(…)` は、メソッドの中の `order` の矢印を付け替えるだけ。呼び出し元の `order` は、A001 を指したまま |
| (d) | `x は 2件、y は 0件` | `y = x` で同じリストを指すので、`y.add(…)` は `x` からも見える。そのあとの `y = new ArrayList<>()` は、`y` の矢印を新しい空のリストに付け替えるだけで、`x` が指すリストは変わらない |
| (e-1) | `3000` | `first = null` は、`first` の矢印をなくすだけ。注文は残っていて、`second` が指している |
| (e-2) | `NullPointerException` | `first` はどこも指していないので、金額を聞く相手がいない |

(d) の最後の行まで実行したときの図は、次のとおりです。

<!-- code-check: skip 図を文字で書いたもの -->
```
x → リスト1（2件） → 注文 A001、注文 A002
y → リスト2（空）
```

**解説**

- (b) と (c) は、どちらも「メソッドの中で `order` に何かをする」コードですが、結果が違います。(b) は `order.` で始まる **矢印の先への操作**、(c) は `order =` で始まる **矢印の付け替え** です（Day 1 の4節「仕組み：変数は何を持っているか」）。
- (a) と (c) は、同じ理由で呼び出し元に届きません。引数は呼び出し元の変数のコピーなので、引数そのものに代入しても、呼び出し元の変数は変わりません。
- (e) の `first = null` は、注文を消す命令ではありません。注文を指す矢印が1本減るだけです。すべての矢印がなくなった実体がどうなるかは、Day 8 で扱います。
- (e-2) の例外のメッセージは、たとえば次のようになります。`because "first" is null` の部分で、どの変数が `null` だったかが分かります。コンパイルの設定によっては `first` が `<local0>` のような表示になりますが、`NullPointerException` が起きていれば正しい結果です。

<!-- code-check: skip 実行結果 -->
```
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "com.example.objmem.day1.Order.getAmount()" because "first" is null
```
