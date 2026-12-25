---
layout: default
title: "Day 7: ソートと Comparator - 解答例"
---
# Day 7: ソートと Comparator - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：並べ替えの動きを追い、方法を選ぶ

### 1-1：2つの列を合わせる動き

| 回 | 比べた2つ（`left`・`right`） | 入れたもの | 入れたあとの `merged` |
|---|---|---|---|
| 1 | 3 と 5 | `left` の 3 | 3 |
| 2 | 8 と 5 | `right` の 5 | 3, 5 |
| 3 | 8 と 8 | `left` の 8 | 3, 5, 8 |
| 4 | 20 と 8 | `right` の 8 | 3, 5, 8, 8 |
| 5 | 20 と 11 | `right` の 11 | 3, 5, 8, 8, 11 |
| 6 | 20 と 30 | `left` の 20 | 3, 5, 8, 8, 11, 20 |
| − | 比べない（`left` がもうない） | `right` の 30 | 3, 5, 8, 8, 11, 20, 30 |

比べた回数：**6回**

**解説**

- 3回目は同じ値なので、`left` の 8 を先に入れます。ここで `right` を先に入れると、安定ソートではなくなります。
- 1回比べるごとに、1件が入ります。最後の1件は比べずに入るので、全部で7件なら、比べるのは多くても6回です。

### 1-2：並んだあとの順番

| | 注文番号の順 | 説明 |
|---|---|---|
| (a) | B002, B005, B001, B004, B003 | 金額の小さい順。同じ 800円の B002・B005 と、同じ 2000円の B001・B004 は、元の順番のまま（安定ソート） |
| (b) | B004, B002, B005, B003, B001 | 会員 ID の小さい順。同じ会員の中は、金額の大きい順 |
| (c) | B003, B001, B005, B004, B002 | 最後の `reversed()` が全部にかかり、会員 ID も金額も大きい順 |

**解説**

- (b) と (c) は、同じ会員の中の順番は同じで、会員の順番だけが逆です。会員が1人だけのデータで試すと、違いが分かりません。

### 1-3：計算量

| | 答え | 理由 |
|---|---|---|
| (d) | O(n log n) | 並べ替えが O(n log n)。最後の1件を取り出すのは O(1) |
| (e) | O(m × n log n) | 会員1人ごとに、写す O(n)、並べ替え O(n log n)、探す O(n)。一番大きい O(n log n) が残り、それを m 回 |
| (f) | O(n) | もう並んでいるので、1件につき1回比べるだけで、ずらさない |

**解説**

- (d) は、`Collections.max(orders, Comparator.comparingInt(OrderEntity::getAmount))` なら O(n) で済み、`orders` の順番も変わりません。
- (e) は、どの会員でも、並べた結果が同じです。並べ替えをループの前に出せば、O(n log n + m × n) になります。さらに、会員 ID をキーにした `HashMap` に、会員ごとの一番大きい注文を入れながら注文を1回だけ見れば、並べ替えもいらず、平均 O(n + m) で済みます。
- (f) が O(n) なのは、並んでいると分かっているからです。どんな順番か分からないデータなら、一番遅い場合の O(n²) で考えます。

### 1-4：方法を選ぶ

| | 答え | 理由 |
|---|---|---|
| (g) | SQL の `ORDER BY` で並べる | データベースの中で並べて20件に絞れば、Java に送られるのは20件で済む。全件を取ってくると、100万件を送って並べて、ほとんどを捨てることになる |
| (h) | Java の `sort` で並べる | 片方は CSV ファイルにあるので、SQL だけでは混ぜて並べられない。800件なら、Java で並べてもすぐ終わる |
| (i) | 並べない | 一番大きい1件だけなら、`Collections.max` で1回見れば O(n)。並べると O(n log n) かかり、元のリストの順番も変わる |

**解説**

- (g) は、`ORDER BY order_date DESC, order_id` のように、最後に重ならない項目を足します。注文日だけだと、同じ日の注文の順番が決まらず、ページの境目で、同じ注文が2回出たり、抜けたりします。

## 演習2：注文を、決まった順に並べる

### 実装する前の問い

1. **`thenComparing` の前に書きます。** `reversed()` は、それより前に書いた決まりを全部逆にするからです。`thenComparing` の後に書くと、注文番号まで大きい順になります。
2. **`NullPointerException` になります。** 比べるために、`null` の `compareTo` を呼んだり、`compareTo` に `null` を渡したりするからです。ただし、注文が1件だけのときは、比べる相手がいないので、例外になりません。

### `OrderSorter.java` の `sortByAmountDesc`

<!-- code-check: solutions/src/main/java/com/example/algo/day7/OrderSorter.java -->
```java
    public List<DeliveryOrder> sortByAmountDesc(List<DeliveryOrder> orders) {
        List<DeliveryOrder> sorted = new ArrayList<>(orders);
        sorted.sort(Comparator.comparingInt(DeliveryOrder::amount).reversed()
                .thenComparing(DeliveryOrder::orderNo));
        return sorted;
    }
```

### `OrderSorter.java` の `sortByShipDate`

<!-- code-check: solutions/src/main/java/com/example/algo/day7/OrderSorter.java -->
```java
    public List<DeliveryOrder> sortByShipDate(List<DeliveryOrder> orders) {
        List<DeliveryOrder> sorted = new ArrayList<>(orders);
        sorted.sort(Comparator.comparing(DeliveryOrder::shipDate, Comparator.nullsLast(Comparator.naturalOrder()))
                .thenComparing(DeliveryOrder::orderNo));
        return sorted;
    }
```

**解説**

- `nullsLast` は、`null` どうしを比べると 0（同じ順位）を返します。そのため、未定どうしは、次の `thenComparing` の注文番号で順番が決まります。
- 渡されたリストを書き換えないのは、先に `new ArrayList<>(orders)` で写しているからです。`orders.sort(…)` と書くと、呼び出した側のリストの順番まで変わります。
- ラムダ式で `if` を重ねて書いても、テストが通れば正解です。ただし、項目が増えると、負と正を取り違えやすくなります。

## 演習3：並べる決まりの、まちがいを直す

### 書き換える前に考えること

1. **B-04、B-01、B-03、B-02** の順です。地域 R1 の2つが先で、その中は損益の大きい順（B-04、B-01）です。次に、地域 R2 の2つが、損益の大きい順（B-03、B-02）に並びます。
2. 期待した順と実際の順は、次のように違います。

| テスト | 期待した順 | 実際の順 | 原因 |
|---|---|---|---|
| `地域が違えば…` | B-04, B-01, B-03, B-02 | B-03, B-02, B-04, B-01 | 地域の中の順は合っているが、地域の順が逆。最後の `.reversed()` が、地域コードにもかかっている |
| `15億円の黒字と…` | B-01, B-02 | B-02, B-01 | 赤字の支店が先になっている。損益の引き算で、桁があふれている |

### ヒントの問い

- **`.reversed()` が逆にするのは、地域コードと損益の、両方です。** `.reversed()` より前に書いた決まりが、全部逆になります。後に書いた支店コードは、小さい順のままです。
- **引き算の結果は、負になります。** 差の 2,500,000,000 は、`int` の上限の約21億を超えるので、桁があふれて -1,794,967,296 になるからです。黒字の支店のほうが小さい、とみなされます。

### `BranchRanking.java` の `REPORT_ORDER`

<!-- code-check: solutions/src/main/java/com/example/algo/day7/BranchRanking.java -->
```java
    private static final Comparator<BranchResult> REPORT_ORDER =
            Comparator.comparing(BranchResult::region)
                    .thenComparing(Comparator.comparingInt(BranchResult::profit).reversed())
                    .thenComparing(BranchResult::branchCode);
```

### 2つのまちがい

- **1つ目：最後に付けた `.reversed()`**。損益だけを大きい順にするつもりが、地域コードまで大きい順になる。損益の `Comparator` だけを逆にして、`thenComparing` に渡す。
- **2つ目：引き算での比較 `a.profit() - b.profit()`**。差が `int` に入りきらないと、正と負が逆になる。`comparingInt`（または `Integer.compare`）で比べる。

### なぜ気づけなかったか

`同じ地域の中は…` のテストは、地域が1つだけなので、地域コードの順が逆でも、結果が変わりません。損益も数百万円なので、差が `int` に収まります。**項目ごとに「違うデータ」を入れること** と、**大きな値・負の値を入れること** の両方が要ります。

**解説**

- `.thenComparing((a, b) -> Integer.compare(b.profit(), a.profit()))` のように、`a` と `b` を入れ替えて大きい順にしても正解です。ただし、入れ替えたことが見落とされやすいので、`reversed()` と書くほうが、読む人に伝わります。
- 1つ目だけを `(a, b) -> b.profit() - a.profit()` と直すと、`15億円の黒字と…` だけが赤のまま残ります。

## 演習4：マージソートを完成させて、時間を測る

### `MergeSorter.java` の `merge`

<!-- code-check: solutions/src/main/java/com/example/algo/day7/MergeSorter.java -->
```java
    List<DeliveryOrder> merge(List<DeliveryOrder> left, List<DeliveryOrder> right, Comparator<DeliveryOrder> comparator) {
        List<DeliveryOrder> merged = new ArrayList<>(left.size() + right.size());
        int i = 0;    // left の、まだ入れていない先頭
        int j = 0;    // right の、まだ入れていない先頭
        while (i < left.size() && j < right.size()) {
            if (comparator.compare(left.get(i), right.get(j)) <= 0) {
                merged.add(left.get(i));     // 同じ順位なら、left が先
                i++;
            } else {
                merged.add(right.get(j));
                j++;
            }
        }
        while (i < left.size()) {            // left が残っていれば、全部入れる
            merged.add(left.get(i));
            i++;
        }
        while (j < right.size()) {           // right が残っていれば、全部入れる
            merged.add(right.get(j));
            j++;
        }
        return merged;
    }
```

**解説**

- `<= 0` を `< 0` にすると、同じ金額のときに `right` が先になり、`merge：同じ金額なら…` と `sort：1万件でも…` が赤になります。金額の順としては正しいので、金額だけを見るテストでは気づけません。
- 最後の2つの `while` は、どちらか片方しか動きません。残りをまとめて `merged.addAll(left.subList(i, left.size()))` と書いても正解です。

### `Exercise4Main.java` の `main` に足すコード

<!-- code-check: solutions/src/main/java/com/example/algo/day7/Exercise4Main.java -->
```java
        // マージソート：速いので、8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("マージソートで n 件を並べる", 8_000, 6, n -> {
            List<DeliveryOrder> orders = orders(n);
            return () -> {
                result = mergeSorter.sort(orders, byAmount);
            };
        });
```

### 実行結果の例

時間はパソコンによって違います。

<!-- code-check: skip 実行結果 -->
```
== 挿入ソートで n 件を並べる ==
n =     1,000   時間 =      0.34 ms   前の件数との比 =
n =     2,000   時間 =      1.48 ms   前の件数との比 = ×4.4
n =     4,000   時間 =      5.58 ms   前の件数との比 = ×3.8
n =     8,000   時間 =     22.77 ms   前の件数との比 = ×4.1
比の中央値 = ×4.1（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== マージソートで n 件を並べる ==
n =     8,000   時間 =      0.76 ms   前の件数との比 =
n =    16,000   時間 =      1.52 ms   前の件数との比 = ×2.0
n =    32,000   時間 =      3.36 ms   前の件数との比 = ×2.2
n =    64,000   時間 =      7.51 ms   前の件数との比 = ×2.2
n =   128,000   時間 =     15.85 ms   前の件数との比 = ×2.1
n =   256,000   時間 =     37.99 ms   前の件数との比 = ×2.4
比の中央値 = ×2.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**

- 予想：挿入ソートは、ばらばらの順なら O(n²) なので、約4倍。マージソートは O(n log n) なので、2倍より少し大きい。
- 実測：比の中央値は、挿入ソートが ×4.1、マージソートが ×2.2。どちらも予想と合っている。
- 考察の例：8,000件のとき、挿入ソートは約23 ms、マージソートは約0.8 ms で、約30倍の差がある。挿入ソートが比べるのは、ばらばらの順なら、平均で n² ÷ 4 = 約1,600万回。マージソートは、多くても n × log₂n = 約10万回で、約150倍違う。マージソートは、分けるたびに新しいリストを作るので、1回あたりの手間は大きい。それでも、回数の差のほうがずっと大きい。

**解説**

- 挿入ソートのまま 256,000件を並べると、8,000件の32倍の件数なので、時間は約1,000倍（32 × 32）、20秒以上かかる見積もりになります。マージソートなら 0.04秒ほどです。
- 時間が短い行は、ばらつきが大きくなります。**倍率だけで計算量を決めず**、コードからの見積もりを確かめるために使います。
- どちらの `sort` も、渡したリストを書き換えないので、`DoublingRunner.run` で何度測っても、同じばらばらの順から始まります。渡したリストそのものを並べ替える `list.sort` を測るなら、2回目からは、もう並んだリストを測ることになります。測るたびに入力を作り直す `runFresh` を使います。
