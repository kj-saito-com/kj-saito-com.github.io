---
layout: default
title: "Day 8: 二分探索木・ヒープ・B-tree - 解答例"
---
# Day 8: 二分探索木・ヒープ・B-tree - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：木とヒープの動きを追い、選び方を考える

### 1-1：二分探索木

木は次の形になります（`L` は左の子、`R` は右の子）。

<!-- code-check: skip 木の形 -->
```
45
├ L 20
│   ├ L 10
│   └ R 35
│       └ L 30
└ R 60
    ├ L 50
    └ R 75
```

- (a) **45 → 20 → 35 → 30**。4回比べて見つかる
- (b) **45 → 60 → 50**。55 は 50 より大きいので右へ進むが、50 の右に子がない。そこで、ないと分かる
- (c) 上の木では **3回**（45 → 60 → 75）、小さい順に入れた木では **8回**。比べる回数は、探すキーまでの段の数で決まる。小さい順に入れると、新しいキーがいつも一番大きいので、右にだけ伸びた8段の木になり、75 は一番下にある
- `printInOrder` で 45 より先に表示されるのは、**10 → 20 → 30 → 35**。45 は最初に呼び出されるが、自分を表示する前に、左から下の全部（20 から下）をたどり終えるのを待つ。20 から下でも同じで、左の 10、自分の 20、右の 35 から下の順になり、35 の前には、その左の 30 が来る

**解説**

- 入っているキーは同じでも、入れる順番で木の形が変わり、探す回数も変わります。業務のデータは、番号や日付の順に届くことが多いので、かたよりやすくなります。
- `TreeMap` は、入れるたびに釣り合いを保つので、小さい順に入れても、段の数は O(log n) のままです。自分で釣り合いを気にしなくて済むのが、`TreeMap` を使う理由の1つです。

### 1-2：ヒープの配列

| 操作 | 配列の中身 | 説明 |
|---|---|---|
| `offer(7)` | 7 | |
| `offer(4)` | 4, 7 | 4 を後ろに置き、親の 7 と入れ替える |
| `offer(9)` | 4, 7, 9 | 親の 4 より大きいので、そのまま |
| `offer(2)` | 2, 4, 9, 7 | 後ろ（添字3）に置き、親の 7、その親の 4 と入れ替える |
| `offer(5)` | 2, 4, 9, 7, 5 | 親（添字1）の 4 より大きいので、そのまま |
| `poll()` → 2 | 4, 5, 9, 7 | 一番後ろの 5 を根に移し、小さいほうの子の 4 と入れ替える。次の子の 7 より小さいので止まる |
| `poll()` → 4 | 5, 7, 9 | 一番後ろの 7 を根に移し、小さいほうの子の 5 と入れ替える |

**解説**

- `offer(5)` のあとの配列は、2 の次が 4、その次が 9 で、小さい順ではありません。それでも、`poll` すると 2、4 と、小さい順に出てきます。

### 1-3：計算量

| | 答え | 理由 |
|---|---|---|
| (d) | O(log n) | `TreeMap` は釣り合いを保つので、段の数は O(log n)。1段につき1回比べて、片方だけに進む |
| (e) | O(n log n) | `offer` は、ならして1回 O(log n)（配列が大きくなる回だけは、写すので O(n)）。`poll` は1回 O(log n)。それぞれ n 回 |
| (f) | O(n log k) | キューの中は、多くても k + 1 件。`offer` はならして1回 O(log k)、`poll` は1回 O(log k) で、それを多くても n 回ずつ |
| (g) | O(m × n) | `contains` は、ヒープの決まりを使わずに、配列を順に見るので O(n)。それを m 回 |
| (h) | O(n²) | 小さい順なので、右にだけ伸びる。i 件目を入れるのに、先に入れた i − 1 件を全部通る |

**解説**

- (e) は、全部を入れてから取り出すだけなら、`ArrayList` に入れて1回 `sort` するのと同じ O(n log n) です。途中で足すことがないなら、`sort` のほうが簡単です。
- (g) は、`HashSet` に入れ直せば、平均 O(n + m) です。「あるか」を調べるのは、`PriorityQueue` の得意なことではありません。
- (h) を `java.util.TreeMap` に変えれば、O(n log n) になります。

### 1-4：入れ物を選ぶ

| | 答え | 理由 |
|---|---|---|
| (i) | `HashMap` | キーで引くだけなので、平均 O(1)。順番が要らないなら、`TreeMap` の O(log n) を払う理由がない |
| (j) | `TreeMap` | 日付の順に並んでいて、`subMap(4月1日, 5月1日)` で範囲を取り出せる。足し込むのも1回 O(log n) |
| (k) | `PriorityQueue` | 要るのは、今ある中で期限が一番近い1件だけ。届くたびに入れるのも（ならして）、取り出すのも O(log n) |
| (l) | `ArrayList` に入れて1回 `sort` | 全部そろっていて、足すことも、途中で取り出すこともない。1回並べれば終わる |

**解説**

- (k) で `TreeSet` を使うこともできますが、期限が同じ問い合わせが消えないように、受付番号まで比べる必要があります（Day 7）。`PriorityQueue` は、比べた結果が 0 でも消えません。
- (l) を `TreeMap<Integer, OrderEntity>`（金額 → 注文）にすると、同じ金額の注文が上書きされて消えます。

### 1-5：複合インデックス

| | 絞れるか | 理由 |
|---|---|---|
| (m) | 絞れる | 左の列 `member_id` の順に並んでいるので、`M-00042` は続いて並んでいる |
| (n) | 絞れる（両方の列で） | `M-00042` の中は `order_date` の順なので、4月1日の場所から読めばよい。`WHERE` に書く順番は関係ない |
| (o) | ふつうは絞れない | 左の列の条件がない。4月1日以降の注文は、会員ごとに散らばっている |
| (p) | ふつうは絞れない | 先頭の文字が決まっていないので、どこにあるか、並び順からは分からない |
| (q) 発展 | 絞れる。並べ替えも省ける | `M-00042` の中は、もう `order_date` の順に並んでいるので、読んだ順に返せばよい |

**解説**

- 「ふつうは」と書いたのは、データベースによっては、左の列の値の種類が少ないときに、飛び飛びに読む工夫などがあるためです。本当に使われるかは、`EXPLAIN` で確かめます。
- (m) も、当てはまる行が全体のほとんどを占めるなら、データベースが全件を読むほうを選ぶことがあります。
- (o) の検索をよく使うなら、`order_date` から始まるインデックスを別に作ることを考えます。ただし、追加や更新は、その分遅くなります。

## 演習2：キーの順に並ぶ Map を作る

### 実装する前の問い

1. **進まなかった側には、探すキーがないと分かっているからです。** 探すキーが今のノードより小さいなら、右から下には今のノードより大きいキーしかないので、そこにはありません。大きいときも同じです。
2. **50, 30, 20, 40, 70, 60, 80 の順になります。** どのノードでも、自分が、左から下のものより先に出るからです。小さい順にするには、自分より小さいものを全部足し終わってから、自分を足します。

### `MyTreeMap.java` の `get`

<!-- code-check: solutions/src/main/java/com/example/algo/day8/MyTreeMap.java -->
```java
    public V get(K key) {
        Objects.requireNonNull(key, "キーに null は使えません");
        Node<K, V> node = root;
        while (node != null) {
            int result = key.compareTo(node.key);
            if (result == 0) {
                return node.value;
            }
            node = result < 0 ? node.left : node.right;
        }
        return null;    // 進んだ先にノードがない。key はない
    }
```

### `MyTreeMap.java` の `put`

<!-- code-check: solutions/src/main/java/com/example/algo/day8/MyTreeMap.java -->
```java
    public V put(K key, V value) {
        Objects.requireNonNull(key, "キーに null は使えません");
        if (root == null) {
            root = new Node<>(key, value);
            size++;
            return null;
        }
        Node<K, V> node = root;
        while (true) {
            int result = key.compareTo(node.key);
            if (result == 0) {
                V old = node.value;
                node.value = value;
                return old;
            }
            Node<K, V> next = result < 0 ? node.left : node.right;
            if (next == null) {
                break;    // node の子に、空いている場所が見つかった
            }
            node = next;
        }
        if (key.compareTo(node.key) < 0) {
            node.left = new Node<>(key, value);
        } else {
            node.right = new Node<>(key, value);
        }
        size++;
        return null;
    }
```

### `MyTreeMap.java` の `addKeys`

<!-- code-check: solutions/src/main/java/com/example/algo/day8/MyTreeMap.java -->
```java
    private void addKeys(Node<K, V> node, List<K> keys) {
        if (node == null) {
            return;                   // ノードがなければ戻る（終了条件）
        }
        addKeys(node.left, keys);     // 自分より小さいキーを、先に全部足す
        keys.add(node.key);           // 自分
        addKeys(node.right, keys);    // 自分より大きいキーを、あとから全部足す
    }
```

**解説**

- `put` は、左に進む場合と右に進む場合を、`if` で分けて書いても正解です。大切なのは、`null` に進んでしまう前に、親の `left` か `right` に新しいノードを入れることです。
- `compareTo` が返すのは、正・負・0 のどれかというだけで、1 や -1 とはかぎりません。`== 1` ではなく `> 0` で調べます（Day 6）。
- `get` と `put` をループで書いたのは、道が1本だからです。再帰で書くと、小さい順に何万件も入れたとき、段の数だけ呼び出しが積まれて、`StackOverflowError` になることがあります。同じ理由で、`keys()` も、とても深い木では `StackOverflowError` になります。`TreeMap` は釣り合いを保つので、100万件でも、深くて40段ほどです。

## 演習3：TreeMap と PriorityQueue を業務で使う

### 実装する前の問い

1. **`HashMap` は、キーと同じ値しか引けないからです。** 表にあるキーは 0・3000・5000 だけなので、`get(4200)` は `null` です。`TreeMap` はキーの順に並んでいるので、比べながら木をたどって、「4200 以下で一番大きいキー」の 3000 を見つけられます。
2. **売上 100 の商品です。** `BEST_FIRST` のキューでは、売上の大きいものが根に来ます。1件を超えるたびに、根にある **一番よいもの** を取り出して捨てるので、最後に、一番悪いものが残ります。

### `ShippingFeeTable.java`

<!-- code-check: solutions/src/main/java/com/example/algo/day8/ShippingFeeTable.java -->
```java
    private final TreeMap<Integer, Integer> feeByMinAmount;
```

<!-- code-check: solutions/src/main/java/com/example/algo/day8/ShippingFeeTable.java -->
```java
    public ShippingFeeTable(Map<Integer, Integer> feeByMinAmount) {
        this.feeByMinAmount = new TreeMap<>(feeByMinAmount);
    }
```

<!-- code-check: solutions/src/main/java/com/example/algo/day8/ShippingFeeTable.java -->
```java
    public int feeFor(int amount) {
        Map.Entry<Integer, Integer> entry = feeByMinAmount.floorEntry(amount);    // amount 以下で、一番大きい下限
        if (entry == null) {
            throw new IllegalArgumentException("送料が決まっていない金額です：" + amount);
        }
        return entry.getValue();
    }
```

**解説**

- `floorEntry` は「以下」なので、下限とちょうど同じ金額も、その段階に入ります。`lowerEntry`（より小さい）を使うと、ちょうど 3,000円のときに、前の段階の800円になってしまいます。
- フィールドの型を `Map` のままにすると、`floorEntry` を呼べません。

### `TopProducts.java` の `top`

<!-- code-check: solutions/src/main/java/com/example/algo/day8/TopProducts.java -->
```java
    public List<ProductSales> top(List<ProductSales> sales, int k) {
        // 先頭に来るのは、残した中で一番下の順位のもの。k 件を超えたら、それを取り出して捨てる
        PriorityQueue<ProductSales> queue = newQueue(BEST_FIRST.reversed());
        for (ProductSales item : sales) {
            queue.offer(item);
            if (queue.size() > k) {
                queue.poll();
            }
        }
        List<ProductSales> result = new ArrayList<>(queue);    // この時点では、並んでいない
        result.sort(BEST_FIRST);
        return result;
    }
```

### 2つのまちがい

- **1つ目：キューの順番が逆**。`BEST_FIRST` では、上位のものから捨ててしまう。捨てたいのは一番下の順位のものなので、`BEST_FIRST.reversed()` で、それが根に来るようにする。
- **2つ目：`new ArrayList<>(queue)` をそのまま返している**。`PriorityQueue` の中は並んでいないので、報告書の順番にならない。`BEST_FIRST` で並べ直す。

### キューに入っている最大の件数

**n が k より大きければ k + 1 件、k 以下なら n 件です。** k 件を超えたら、すぐに1件捨てるので、商品が何件あっても、k + 1 件より多くはなりません。n 件を全部並べる方法では、n 件の写しを持つことになり、計算量も O(n log n) です。k が n よりずっと小さいとき、持っておく件数も、比べる回数も少なくなります。

**解説**

- 1つ目だけを直すと、`中身：` の2件は緑になり、`順番：` の4件が赤のまま残ります。k が1のときは、並べ直さなくても正しいので、上位1件だけのテストでは、2つ目に気づけません。
- 並べ直す代わりに、`poll()` で1件ずつ取り出してリストに入れ、最後に `Collections.reverse` で逆にしても正解です。下の順位から出てくるので、逆にする必要があります。
- 計算量は、k が2以上 n 以下なら、キューに入れる部分が O(n log k)、最後に並べる部分が O(k log k) で、合わせて O(n log k) です。k が0か1のときは、キューの中がいつも2件以下なので、1件の手間は一定で、全体は O(n) です（log 1 = 0 なので、O(n log k) の式には当てはめられません）。

## 演習4：入れる順番で、速さがどう変わるかを測る

### `Exercise4Main.java` の `main` に足すコード

<!-- code-check: solutions/src/main/java/com/example/algo/day8/Exercise4Main.java -->
```java
        // 小さい順に MyTreeMap へ入れる：遅いので、1,000件から 8,000件まで、4段階で測る
        DoublingRunner.run("MyTreeMap に、小さい順で n 件入れる", 1_000, 4, n -> {
            List<Integer> keys = sortedKeys(n);
            return () -> {
                MyTreeMap<Integer, Integer> map = new MyTreeMap<>();
                for (Integer key : keys) {
                    map.put(key, key);
                }
                result = map.size();
            };
        });

        // 小さい順に TreeMap へ入れる：8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("TreeMap に、小さい順で n 件入れる", 8_000, 6, n -> {
            List<Integer> keys = sortedKeys(n);
            return () -> {
                TreeMap<Integer, Integer> map = new TreeMap<>();
                for (Integer key : keys) {
                    map.put(key, key);
                }
                result = map.size();
            };
        });
```

### 実行結果の例

時間はパソコンによって違います。

<!-- code-check: skip 実行結果 -->
```
== MyTreeMap に、ばらばらの順で n 件入れる ==
n =     8,000   時間 =      0.48 ms   前の件数との比 =
n =    16,000   時間 =      1.41 ms   前の件数との比 = ×3.0
n =    32,000   時間 =      3.24 ms   前の件数との比 = ×2.3
n =    64,000   時間 =      8.44 ms   前の件数との比 = ×2.6
n =   128,000   時間 =     21.12 ms   前の件数との比 = ×2.5
n =   256,000   時間 =     57.84 ms   前の件数との比 = ×2.7
比の中央値 = ×2.6（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== MyTreeMap に、小さい順で n 件入れる ==
n =     1,000   時間 =      0.61 ms   前の件数との比 =
n =     2,000   時間 =      2.42 ms   前の件数との比 = ×4.0
n =     4,000   時間 =     10.18 ms   前の件数との比 = ×4.2
n =     8,000   時間 =     38.29 ms   前の件数との比 = ×3.8
比の中央値 = ×4.0（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== TreeMap に、小さい順で n 件入れる ==
n =     8,000   時間 =      0.24 ms   前の件数との比 =
n =    16,000   時間 =      0.51 ms   前の件数との比 = ×2.1
n =    32,000   時間 =      1.11 ms   前の件数との比 = ×2.2
n =    64,000   時間 =      2.60 ms   前の件数との比 = ×2.3
n =   128,000   時間 =      5.07 ms   前の件数との比 = ×1.9
n =   256,000   時間 =     10.87 ms   前の件数との比 = ×2.1
比の中央値 = ×2.1（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**

- 予想：ばらばらの順の `MyTreeMap` は平均 O(n log n) で、2倍より少し大きい。小さい順の `MyTreeMap` は O(n²) で、約4倍。小さい順の `TreeMap` は O(n log n) で、2倍より少し大きい。
- 実測：比の中央値は、順に ×2.6、×4.0、×2.1。小さい順の `MyTreeMap` だけが、約4倍で増えている。
- 考察の例：同じ 8,000件を小さい順に入れても、`MyTreeMap` は約38 ms、`TreeMap` は約0.24 ms で、約160倍の差がある。`MyTreeMap` は右にだけ伸びるので、通るノードの合計は 8,000 × 7,999 ÷ 2 = 約3,200万回になる。`TreeMap` は釣り合いを保つので、1件につき十数回で済み、合計は10万回ほどになる。

**解説**

- 同じ `MyTreeMap` でも、8,000件なら、ばらばらの順は約0.5 ms、小さい順は約38 ms です。コードは同じでも、**データの順番** で計算量が変わります。
- ばらばらの順の比が ×2.6 と少し大きいのは、5節のとおり、件数が増えると、散らばったノードを読む手間も増えるためです。小さい順の `TreeMap` では、続けて作ったノードがメモリの近くに並びやすいので、この影響が小さくなったと考えられます。
- `TreeMap` も、入れるたびにつなぎ替えの手間がかかります。それでも、かたよった木をたどり続けるより、ずっと小さい手間です。
