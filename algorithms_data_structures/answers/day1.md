---
layout: default
title: "Day 1: 計算量：件数が増えると何倍遅くなるか - 解答例"
---
# Day 1: 計算量：件数が増えると何倍遅くなるか - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：計算量を見積もる

| | 答え | 理由 |
|---|---|---|
| (a) | O(n) | 1重ループで、中の処理（`Math.max`）は O(1) |
| (b) | O(n²) | 入れ子のループ。内側は n−1 回、n−2 回、… と減るが、合計は n(n−1)/2 回。定数倍（1/2）は書かないので O(n²) |
| (c) | O(n) | 入れ子だが、内側はいつも3回。合計 3n 回 |
| (d) | O(log n) | `size` が毎回半分になるので、1になるまでの回数は log₂ n 回 |
| (e) | O(m × n) | ループは m 回だが、中の `ArrayList.contains` が O(n)。隠れたループ |
| (f) | O(n²) | `remove(0)` のたびに、残りの要素が全部1つずつ前にずれる。(n−1) + (n−2) + … + 1 回ずれるので O(n²) |

**解説**

- (b) は「内側のループが外側より短いから O(n) くらいでは」と思いがちです。回数を足すと n(n−1)/2 になり、件数が2倍になると約4倍になります。組み合わせを全部見る処理は O(n²) です。
- (e) は Day 1 で一番大切な問題です。ループが1重に見えても、中で呼んでいるメソッドの計算量を掛け算します。`list` を `HashSet` にすれば O(m + n) になります（演習2と同じ直し方）。
- (f) を速くするには、先頭から消さずに拡張 for 文で全部表示してから `list.clear()` します。先頭から取り出したいなら `ArrayDeque` を使います（Day 3）。

## 演習2：退会した会員の注文を速く探す

### `OrderMatcher.java` の `find` メソッド

<!-- code-check: solutions/src/main/java/com/example/algo/day1/OrderMatcher.java -->
```java
    public List<Order> find(List<Order> orders, List<String> activeMemberIds) {
        // 会員IDを先に HashSet に入れておく（n 回）。HashSet の contains は平均1回で終わる
        Set<String> active = new HashSet<>(activeMemberIds);
        List<Order> result = new ArrayList<>();
        // 注文は元の順番のまま1回だけ見る（m 回）。全体で m + n 回
        for (Order order : orders) {
            if (!active.contains(order.memberId())) {
                result.add(order);
            }
        }
        return result;
    }
```

ファイルの先頭に、`import java.util.HashSet;` と `import java.util.Set;` を足します。

**解説**

- 遅い原因は、ループの中の `List.contains`（O(n)）でした。会員IDを先に `HashSet` に入れておくと、`contains` が平均 O(1) になります。
- `HashSet` を作るのに n 回、注文を見るのに m 回かかるので、全体は **O(m + n)** です。O(m × n) と比べると、10万件どうしで「100億回」が「20万回」になります。
- 注文のほうはリストのまま、元の順番で1回ずつ見ています。結果の順番が `findSlow` と同じになります。
- `new HashSet<>(activeMemberIds)` は、引数のリストをコピーして新しい集合を作ります。引数のリストは変更しません。

Stream で書いても、計算量は同じです。

<!-- code-check: skip 別の書き方の例 -->
```java
Set<String> active = new HashSet<>(activeMemberIds);
return orders.stream()
        .filter(order -> !active.contains(order.memberId()))
        .toList();
```

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`HashSet` をループの中で作る**：`for` の中で `new HashSet<>(activeMemberIds)` を書くと、注文1件ごとに n 回のコピーが起き、O(m × n) のままです。集合は、ループの前に1回だけ作ります
- **`activeMemberIds.stream().anyMatch(…)` に書き換える**：書き方が変わっただけで、中で先頭から比べているので O(n) のままです
</div>

## 演習3：時間を測って計算量を確かめる

### `Exercise3Main.java`

<!-- code-check: solutions/src/main/java/com/example/algo/day1/Exercise3Main.java -->
```java
        // 速い版（find）：8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("find", 8_000, 6, n -> {
            List<Order> orders = SampleData.orders(n);
            List<String> active = SampleData.activeMemberIds(n);
            return () -> matcher.find(orders, active);
        });
```

### 実行結果の例

時間はパソコンによって違います。比の傾向を見てください。

<!-- code-check: skip 実行結果 -->
```
== findSlow ==
n =     1,000   時間 =      1.42 ms   前の件数との比 =
n =     2,000   時間 =      5.40 ms   前の件数との比 = ×3.8
n =     4,000   時間 =     21.90 ms   前の件数との比 = ×4.1
n =     8,000   時間 =     84.25 ms   前の件数との比 = ×3.8
比の中央値 = ×3.8（×2 に近ければ O(n)、×4 に近ければ O(n²)）

== find ==
n =     8,000   時間 =      0.59 ms   前の件数との比 =
n =    16,000   時間 =      0.98 ms   前の件数との比 = ×1.7
n =    32,000   時間 =      2.57 ms   前の件数との比 = ×2.6
n =    64,000   時間 =      4.68 ms   前の件数との比 = ×1.8
n =   128,000   時間 =     10.65 ms   前の件数との比 = ×2.3
n =   256,000   時間 =     28.04 ms   前の件数との比 = ×2.6
比の中央値 = ×2.3（×2 に近ければ O(n)、×4 に近ければ O(n²)）
```

**答え**

- `find` の比の中央値は、およそ ×2 です。件数が2倍になると時間も2倍なので、`find` は **O(n)** です（注文と会員が同じ n 件なので、O(m + n) = O(2n) = O(n)）。
- 8,000件のとき、`findSlow` は約 84 ms、`find` は約 0.6 ms で、100倍以上の差があります。件数が増えるほど差は広がります。`findSlow` で 256,000件を処理すると、8,000件の 32² = 1,024 倍、約 86 秒かかる計算です。

**解説**

- 1段ごとの比は、×1.7 や ×2.6 のようにばらつきます。ほかのソフトの動きやメモリの片付けの影響です。1つの値で判断せず、中央値や全体の傾向で判断します。
- 件数が大きくなると、比が予想より大きくなることがあります。データが CPU のキャッシュ（よく使うデータを置いておく、速くて小さいメモリ）に入りきらなくなり、メモリから読む時間が増えるためです。計算量は「回数」の目安で、実際の時間にはこうした影響も加わります。

## 演習4：文字列をつなぐ処理を速くする

### `CsvJoiner.java` の `join` メソッド

<!-- code-check: solutions/src/main/java/com/example/algo/day1/CsvJoiner.java -->
```java
    public String join(List<String> values) {
        // StringBuilder は中の配列に書き足していくので、毎回全体をコピーしない
        StringBuilder line = new StringBuilder();
        for (int i = 0; i < values.size(); i++) {
            if (i > 0) {
                line.append(',');
            }
            line.append(values.get(i));
        }
        return line.toString();
    }
```

**解説**

- Java の `String` は、作ったあとで中身を変えられません。`line += x` は「`line` と `x` をつないだ **新しい文字列** を作る」処理で、そのたびに `line` の中身を全部コピーします。
- k 個目をつなぐときには、それまでにつないだ約 12 × k 文字（1個11文字＋カンマ）をコピーします。合計は 12 × (1 + 2 + … + n) に比例するので **O(n²)** です。n = 10万なら、数百億文字のコピーになります。
- `StringBuilder` は、中に余裕のある配列を持っていて、そこに書き足していきます。配列がいっぱいになったときだけ、大きな配列に作り直します。ならすと1文字あたり O(1) なので、全体は O(n) です。この「余裕を持たせて、たまに作り直す」仕組みは、Day 2 で `ArrayList` を作るときにも出てきます。
