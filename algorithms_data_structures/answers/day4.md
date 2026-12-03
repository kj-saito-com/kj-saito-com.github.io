---
layout: default
title: "Day 4: ハッシュ：HashMap を自分で作る - 解答例"
---
# Day 4: ハッシュ：HashMap を自分で作る - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：計算量を見積もる

| | 答え | 理由 |
|---|---|---|
| (a) | O(1) | `HashMap` の `get` は、キーから場所を計算して1か所だけを見る（平均） |
| (b) | O(n) | ループは n 回。中の `computeIfAbsent` は平均 O(1)、`ArrayList` の末尾への `add` はならして O(1) |
| (c) | O(m + n) | 会員を入れるループが n 回、注文のループが m 回。`put` も `get` も平均 O(1)。ループは並んでいるだけなので足し算 |
| (d) | O(m × n) | `containsValue` は値から探すので、場所を計算できない。会員名が見つからないので、毎回最後まで全部を見る。容量は件数に合わせて増えているので、空の場所も含めて O(n)。それを m 回 |
| (e) | O(n²) | 全部が同じ場所に集まるので、`put` のたびに、それまでに入れたキーと比べる（O(n)）。それを n 回 |
| (f) | O(c) | `HashMap` を順に見るときは、空の場所も含めて配列を全部見る。件数は10件のままでも、容量 c に比例する |

**解説**

- (b) は、業務でよく書く「会員ごとに注文をまとめる」処理です。会員ごとに注文の一覧を先頭から探し直すと O(会員の数 × 注文の数) になりますが、`Map` にまとめれば、注文を1回見るだけで済みます。
- (c) は、Day 1 の演習2と同じ形です。片方を引けるようにしておくと、掛け算が足し算になります。
- (d) の `map` は「会員 ID → 会員名」なので、会員名から引くことはできません。会員名で何度も調べるなら、会員名の `HashSet` を、ループの前に1回だけ作ります（O(m + n)）。
- (e) は、`java.util.HashMap` でも O(n²) です。1つの場所に集まりすぎると連結リストを木に変えますが、`BadKey` では1回 O(n) のままです。ハッシュ値が全部同じで、キーどうしの大小も比べられないので、木の中を全部探すことになるからです（Day 4 の6節「もう少し詳しく」）。

## 演習2：HashMap を自分で作る

### 実装する前の問い

1. **いけません。場所が同じでも、キーが同じとは限らないからです。** たとえば長さ 8 の配列では、`M-00001` と `M-00009` はどちらも場所 1 になります。`M-00001` だけが入っているときに `M-00009` を引くと、場所 1 には `Node` が1つありますが、それは `M-00001` の値です。`equals` で比べなければ、別の会員の値を返してしまいます。
2. **1つの場所に、平均で 200,000 ÷ 16 ＝ 12,500件がつながるからです。** ハッシュ値がばらけていても、場所が16か所しかなければ、1か所あたりの件数は、全体の件数に比例して増えます。引くたびに数千件と比べることになり、`get`・`put` は O(n) になります。容量も件数に合わせて増やすことで、1か所あたりの件数を一定に保てます。

### `MyHashMap.java` の `get`

<!-- code-check: solutions/src/main/java/com/example/algo/day4/MyHashMap.java -->
```java
    public V get(K key) {
        int index = indexFor(key, table.length);
        for (Node<K, V> node = table[index]; node != null; node = node.next) {
            if (node.key.equals(key)) {
                return node.value;
            }
        }
        return null;
    }
```

### `MyHashMap.java` の `put`

<!-- code-check: solutions/src/main/java/com/example/algo/day4/MyHashMap.java -->
```java
    public V put(K key, V value) {
        int index = indexFor(key, table.length);
        for (Node<K, V> node = table[index]; node != null; node = node.next) {
            if (node.key.equals(key)) {
                V old = node.value;
                node.value = value;
                return old;
            }
        }
        // 新しい Node の next を今までの先頭にして、先頭を新しい Node に変える
        table[index] = new Node<>(key, value, table[index]);
        size++;
        if (size > table.length * LOAD_FACTOR) {
            resize();
        }
        return null;
    }
```

### `MyHashMap.java` の `resize`

<!-- code-check: solutions/src/main/java/com/example/algo/day4/MyHashMap.java -->
```java
    private void resize() {
        Node<K, V>[] bigger = newTable(table.length * 2);
        for (Node<K, V> first : table) {
            Node<K, V> node = first;
            while (node != null) {
                // next を書き換える前に、元の並びの続きを取っておく
                Node<K, V> next = node.next;
                int index = indexFor(node.key, bigger.length);
                node.next = bigger[index];
                bigger[index] = node;
                node = next;
            }
        }
        table = bigger;
    }
```

**解説**

- `put` で先頭につなぐのは、末尾までたどり直さずに済むからです。同じキーがないかを調べるために一度たどっているので、末尾につないでも計算量は同じです（`java.util.HashMap` は末尾につなぎます）。
- `resize` で `next` を先に取っておかないと、`node.next` を書き換えた時点で、元の並びの続きをたどれなくなります。残りの `Node` が失われ、入れたはずのキーが引けなくなります。
- `resize` で `equals` を呼ばないのは、同じキーが2つ入っていることはないからです。場所を計算し直して移すだけで済みます。
- `resize` を呼ぶのは、新しいキーで件数が増えたときだけです。値を置き換えただけなら、件数は変わりません。

## 演習3：売上の集計を直す

### 実装する前の問い

1. **ほとんどの場合、まとまりません。** `hashCode` を書いていないと、`Object` の `hashCode` が使われ、インスタンスごとに（ほぼ）違う値になります。`totalByKey` は売上1件ごとに `new SalesKey(…)` をするので、同じ店舗・同じ商品でも、ハッシュ値が同じになるとは限りません（まれに同じになっても、当てにはできません）。ハッシュ値が違うと、たいていは別の場所を探しますし、たまたま同じ場所になっても、`HashMap` は先にハッシュ値を比べて、違えば別のキーと判断します。どちらの場合も `equals` で比べられることのないまま、新しいキーとして入ります。
2. **並んでいるのは `sales` の `List` で、結果は `HashMap` に入れ直しているからです。** `HashMap` は入れた順を覚えておらず、順に見ると、ハッシュ値から計算した場所の順に出てきます。`ORDER BY` が保証するのは、SQL の結果の順番までです。
3. **キーの中身は変わっても、入っている場所と、入れたときに覚えたハッシュ値は、S01・P001 のままだからです。**
   - S01・P001 で引くと、入っている場所を探し、ハッシュ値も合います。しかし、キーの中身はもう S02 なので、`equals` が `false` になります
   - S02・P001 で引くと、S02・P001 のハッシュ値で探すので、別の場所を見るか、同じ場所でもハッシュ値が合いません。`equals` は呼ばれません

   入っているのに引けず、`remove` もできません。実際の `SalesKey` は、フィールドが `final` で setter もないので、この問題は起きません。

### `SalesKey.java` の `equals` と `hashCode`

<!-- code-check: solutions/src/main/java/com/example/algo/day4/SalesKey.java -->
```java
    @Override
    public boolean equals(Object o) {
        if (this == o) {
            return true;
        }
        if (!(o instanceof SalesKey other)) {
            return false;   // null や、ほかの型のとき
        }
        return storeId.equals(other.storeId) && productCode.equals(other.productCode);
    }

    @Override
    public int hashCode() {
        // equals で比べるフィールドと、同じフィールドから計算する
        return Objects.hash(storeId, productCode);
    }
```

### `SalesSummary.java` の `totalByKey`

<!-- code-check: solutions/src/main/java/com/example/algo/day4/SalesSummary.java -->
```java
        // LinkedHashMap は、キーを最初に入れた順を覚えている（HashMap は覚えていない）
        Map<SalesKey, Long> totals = new LinkedHashMap<>();
```

ファイルの先頭の `import` も、`java.util.HashMap` を `java.util.LinkedHashMap` に変えます。

**解説**

- `equals` の引数の型は `Object` です。`equals(SalesKey other)` と書くと、`Object` の `equals` を上書きしたことにならず（別のメソッドが増えるだけ）、`HashMap` からは呼ばれません。`@Override` を付けておくと、このまちがいはコンパイルエラーになります。
- `o instanceof SalesKey other` は、`o` が `null` のときも `false` になるので、`null` を別に調べる必要はありません。
- `hashCode` を `return storeId.hashCode();` としても、約束は守られていて、結果は正しくなります。ただし、同じ店舗の商品が全部同じ場所に集まるので、遅くなります。`equals` で比べるフィールドは、すべて使って計算します。
- 合計を `Long` で持つのは、売上1件は `int` に収まっても、合計は `int` の上限（約21億）を超えることがあるからです。`int` のまま足すと、例外は出ずに負の数などのまちがった値になります。

`SalesKey` は、`record` にすれば、`equals` と `hashCode` を書かずに済みます。新しく作るなら、こちらのほうが短く、書きまちがいもありません（ただし、値を取り出すメソッドは `getStoreId()` ではなく `storeId()` になるので、この演習のテストはそのままでは動きません）。また、`record` が自動で作る `hashCode` は、同じ中身なら同じ値になりますが、計算のしかたは決められていません。演習のテストは `Objects.hash(storeId, productCode)` と同じ値かどうかも調べるので、メソッド名を直しても、そのテストは失敗することがあります。業務で `record` を使うときは、ハッシュ値そのものではなく、集計の結果をテストします。

<!-- code-check: skip record を使った別の書き方の例 -->
```java
public record SalesKey(String storeId, String productCode) {
    public SalesKey {
        Objects.requireNonNull(storeId, "店舗コードに null は渡せません");
        Objects.requireNonNull(productCode, "商品コードに null は渡せません");
    }
}
```

## 演習4：hashCode の良し悪しを測る

### `Exercise4Main.java`

<!-- code-check: solutions/src/main/java/com/example/algo/day4/Exercise4Main.java -->
```java
        // BadKey：1,000件から 8,000件まで、4段階で測る
        DoublingRunner.run("hashCode がいつも同じキーを n 件入れる", 1_000, 4, n -> {
            List<BadKey> keys = keys(n, BadKey::new);
            return () -> putAll(keys);
        });
```

### 実行結果の例

時間はパソコンによって違います。比の傾向を見てください。

<!-- code-check: skip 実行結果 -->
```
== hashCode がばらけるキーを n 件入れる ==
n =   100,000   時間 =      1.06 ms   前の件数との比 =
n =   200,000   時間 =      2.54 ms   前の件数との比 = ×2.4
n =   400,000   時間 =      4.96 ms   前の件数との比 = ×2.0
n =   800,000   時間 =      7.60 ms   前の件数との比 = ×1.5
n = 1,600,000   時間 =     18.51 ms   前の件数との比 = ×2.4
比の中央値 = ×2.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== hashCode がいつも同じキーを n 件入れる ==
n =     1,000   時間 =      0.69 ms   前の件数との比 =
n =     2,000   時間 =      2.74 ms   前の件数との比 = ×4.0
n =     4,000   時間 =     11.29 ms   前の件数との比 = ×4.1
n =     8,000   時間 =     51.46 ms   前の件数との比 = ×4.6
比の中央値 = ×4.1（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**

- 予想：`GoodKey` は、`put` が平均 O(1) で n 回なので O(n)、約 ×2。`BadKey` は、全部が同じ場所に集まって `put` が1回 O(n) になり、n 回なので O(n²)、約 ×4。
- 実測：`GoodKey` の比の中央値は ×2.2、`BadKey` は ×4.1 で、どちらも予想とおおよそ合っています。
- `BadKey` の 8,000件（約 51 ms）は、`GoodKey` の 160万件（約 19 ms）より時間がかかっています。件数は200分の1なのに、時間は約2.8倍です。
- 考察の例：`GoodKey` の比が ×2 から少しずれるのは、途中で配列を大きくして移す回数や、メモリの確保にかかる時間が、件数によって変わるためと考えられます。10万件から160万件まで（16倍）では約17倍なので、全体としては O(n) の増え方です。

**解説**

- 2つのキーの違いは `hashCode` の1行だけで、`equals` も結果も同じです。`hashCode` を自分で書くときは、正しく引けるかだけでなく、値がばらけるかにも気を配ります。`Objects.hash(…)` や `record` に任せれば、ふつうは心配ありません。
