---
layout: default
title: "Day 2: 配列と連結リスト：ArrayList を自分で作る - 解答例"
---
# Day 2: 配列と連結リスト：ArrayList を自分で作る - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：計算量を見積もる

| | 答え | 理由 |
|---|---|---|
| (a) | O(1) | `ArrayList` の `get(i)` は、場所を計算1回で求める |
| (b) | O(n) | `LinkedList` の `get(i)` は、端から矢印をたどる。真ん中なら n/2 回たどる |
| (c) | O(n²) | `ArrayList` の先頭に足すたびに、それまでの要素を全部後ろにずらす。0 + 1 + … + (n−1) 回ずらす |
| (d) | O(n) | `LinkedList` の先頭に足すのは、矢印のつなぎ替えだけで O(1)。それを n 回 |
| (e) | O(n) | 拡張 for 文は、矢印を1つずつ順にたどる。1件あたり O(1) で n 件 |
| (f) | O(n) | 末尾への追加は、ならすと O(1)。たまに起きるコピーを全部足しても、n の約3倍以内 |
| (g) | O(n²) | ループは n 回だが、中の `LinkedList.get(i)` が O(n)。Day 1 で学んだ隠れたループ |

**解説**

- (c) と (d) は、同じ「先頭に n 回足す」処理でも、データ構造によって O(n²) と O(n) に分かれます。先頭に足すことが多いなら `LinkedList`、と言いたくなりますが、実際には `ArrayDeque` を使います（Day 3）。
- (f) は「たまに O(n) のコピーが起きるから O(n²)」と答えがちです。1.5倍ずつ増やすのでコピーはたまにしか起きず、合計は n に比例します（Day 2 の3節「ArrayList は『伸びる配列』」）。
- (e) と (g) は、同じ `LinkedList` を同じ回数読むのに、O(n) と O(n²) に分かれます。違いは「次の要素へ進む」か「毎回端から数え直す」かです。

## 演習2：ArrayList を自分で作る

### 実装する前の問い

1. **後ろの端からずらします。** 前の端から（`index` 番目を `index+1` 番目へ…と）ずらすと、`index+1` 番目にあった要素を、動かす前に上書きして消してしまいます。後ろの端（`size-1` 番目を `size` 番目へ）から順にずらせば、上書きする場所はいつも「もう動かし終えた要素」の場所になります。`remove` で前にずらすときは逆に、前の端からずらします。
2. **10個ずつだと約500億回、約1.5倍ずつだと約250万回です。** 10個ずつ増やすと、10件ごとにそれまでの全部をコピーするので、合計は 10 + 20 + … + 999,990 ≈ n² / 20 ＝ 約500億回（O(n²)）です。約1.5倍ずつなら、コピーが起きるのは約30回だけで、合計は n の約2.5倍、約250万回（ならして O(1)）です。

### `MyArrayList.java` の `add(int index, E element)`

<!-- code-check: solutions/src/main/java/com/example/algo/day2/MyArrayList.java -->
```java
    public void add(int index, E element) {
        if (index < 0 || index > size) {
            throw new IndexOutOfBoundsException("index: " + index + ", size: " + size);
        }
        if (size == elements.length) {
            grow();
        }
        // 後ろの端からずらす。前からずらすと、まだ動かしていない要素を上書きしてしまう
        for (int i = size; i > index; i--) {
            elements[i] = elements[i - 1];
        }
        elements[index] = element;
        size++;
    }
```

### `MyArrayList.java` の `remove(int index)`

<!-- code-check: solutions/src/main/java/com/example/algo/day2/MyArrayList.java -->
```java
    public E remove(int index) {
        checkIndex(index);
        E removed = (E) elements[index];
        // 前の端からずらす（index+1 番目を index 番目へ、…）
        for (int i = index; i < size - 1; i++) {
            elements[i] = elements[i + 1];
        }
        elements[size - 1] = null;
        size--;
        return removed;
    }
```

`remove` のメソッドの前には `@SuppressWarnings("unchecked")` を付けています（`Object` を `E` に変換するときの警告を消すため。`get` と同じ）。

### `MyArrayList.java` の `grow()`

<!-- code-check: solutions/src/main/java/com/example/algo/day2/MyArrayList.java -->
```java
    private void grow() {
        // 今の容量の約1.5倍にする（elements.length >> 1 は「半分」）。コピーの回数が、ならすと1件あたり一定になる
        int newCapacity = elements.length + (elements.length >> 1);
        Object[] bigger = new Object[newCapacity];
        for (int i = 0; i < size; i++) {
            bigger[i] = elements[i];
        }
        elements = bigger;
    }
```

**解説**

- `add(int index, E element)` の範囲は `0〜size` です。`size` を指定すると末尾に足すことになるので、`get` や `remove` の範囲（`0〜size-1`）とは1つ違います。そのため `checkIndex` は使わずに、自分で確かめています。
- `remove` で最後の場所を `null` にしているのは、取り除いた要素への参照を配列に残さないためです。残っていると、もう使わないオブジェクトがメモリから片付けられません。
- `elements.length >> 1` は、ビットを1つ右にずらす計算で、「2で割って切り捨て」と同じです。括弧を付けずに `elements.length + elements.length >> 1` と書くと、`>>` は `+` より後に計算されるので `(elements.length + elements.length) >> 1`、つまり今の容量のままになり、容量が増えません。`java.util.ArrayList` も、同じように「今の容量 ＋ その半分」で増やしています。容量は 10 → 15 → 22 → 33 → 49 … と増えます（テストの `容量は 10 → 15 → 22 → 33 と、約1.5倍ずつ増える` で確かめています）。
- 2倍にしても、ならすと O(1) になります（この演習では、`java.util.ArrayList` と同じ1.5倍を求めています）。倍率を大きくすると、コピーは減りますが、使わない場所（余り）が増えます。
- 本物の `ArrayList` は、ずらすところやコピーするところで、`for` 文の代わりに `System.arraycopy`（メモリをまとめてコピーする、速いメソッド）を使っています。計算量は同じです。

## 演習3：壊れた削除ループを直す

### 実装する前の問い

1. **結果がまちがう問題は直り、遅い問題は残ります。** `i = 1` で1つ目のキャンセルを `remove(1)` すると、2つ目のキャンセルが添字1に詰まってきます。`i--` で1つ戻しておけば、次のループでもう一度 `i = 1` を見るので、飛ばしません。しかし、`remove(i)` を取り除く件数だけ呼ぶのは同じで、そのたびに後ろの要素をずらします。
2. **`remove(i)` のたびに、後ろの要素を全部1つずつ前にずらすからです。** 60万行のうち30万行を取り除くので、1回あたり最大60万件のずらしが30万回起きます。1回が O(n)、取り除く件数も n に比例するので、全体は **O(n²)** です。

### `OrderCleaner.java` の `removeCancelled`

<!-- code-check: solutions/src/main/java/com/example/algo/day2/OrderCleaner.java -->
```java
    public void removeCancelled(List<OrderRow> rows) {
        // removeIf は、残す要素を前に詰めながら1回だけ走査する。ArrayList でも LinkedList でも O(n)
        rows.removeIf(OrderRow::cancelled);
    }
```

**解説**

- `removeIf` は、条件に合う要素をまとめて取り除くメソッドです。`ArrayList` の `removeIf` は、取り除く要素を先に調べてから、残す要素を1回だけ前に詰めるので、O(n) です。
- 「後ろから回す」「取り除いたら `i--` する」と直すと、飛ばす問題はなくなりますが、`remove(i)` を何度も呼ぶので O(n²) のままです。テストの `60万行（半分がキャンセル）の ArrayList でも1秒以内に終わる` が赤のままになります。
- 「残す行だけで新しいリストを作る」書き方も O(n) ですが、この演習の条件（渡された `rows` そのものを書き換える）に合いません。呼び出し元が同じリストを使い続けている業務のコードでは、どちらが求められているかを確かめます。

### 発展：removeIf を使わずに書く

「次に残す行を書き込む位置」`write` を持ち、残す行だけを前に詰めていきます。最後に、余った後ろの部分をまとめて消します。

<!-- code-check: skip 別の書き方の例 -->
```java
public void removeCancelled(List<OrderRow> rows) {
    int write = 0;
    for (int read = 0; read < rows.size(); read++) {
        OrderRow row = rows.get(read);
        if (!row.cancelled()) {
            rows.set(write, row);
            write++;
        }
    }
    // write 番目から後ろは、もう要らない。subList(…).clear() は後ろの部分をまとめて消す
    rows.subList(write, rows.size()).clear();
}
```

`ArrayList` なら、全体で O(n) です。ただし `get(read)` と `set(write, …)` を使っているので、`LinkedList` が渡されると O(n²) になります。

取り除き方によって、どのリストで速いかが変わります。

| 取り除き方 | `ArrayList` | `LinkedList` |
|---|---|---|
| `removeIf` | O(n)（まとめて1回で詰める） | O(n) |
| 上の「`write` の位置に詰める」書き方 | O(n) | O(n²)（`get`・`set` のたびにたどる） |
| `Iterator` で回し、`iterator.remove()` で1件ずつ消す | **O(n²) になり得る**（消すたびに後ろがずれる） | O(n)（消すのはつなぎ替えだけ） |
| 番号で回し、`remove(i)` で1件ずつ消す（雛形） | O(n²)、しかも飛ばす | O(n²)、しかも飛ばす |

`Iterator.remove()` は、飛ばす問題は起きませんが、`ArrayList` では `remove(i)` と同じく、消すたびに後ろの要素を全部ずらします。今回のように取り除く行が多いと O(n²) です。`ArrayList` では `removeIf` か「まとめて詰め直す」書き方、`LinkedList` では `Iterator.remove()` か `removeIf` を使います。どちらのリストが渡されるか分からないときは、どちらでも O(n) の `removeIf` が安全です。

## 演習4：ArrayList と LinkedList を測る

### `Exercise4Main.java`

<!-- code-check: solutions/src/main/java/com/example/algo/day2/Exercise4Main.java -->
```java
        // LinkedList：2,000件から 32,000件まで、5段階で測る
        DoublingRunner.run("LinkedList を get(i) で全件読む", 2_000, 5, n -> {
            List<Integer> list = new LinkedList<>(numbers(n));
            return () -> sumByIndex(list);
        });
```

### 実行結果の例

時間はパソコンによって違います。比の傾向を見てください。

<!-- code-check: skip 実行結果 -->
```
== ArrayList を get(i) で全件読む ==
n =   250,000   時間 =      0.41 ms   前の件数との比 =
n =   500,000   時間 =      0.67 ms   前の件数との比 = ×1.7
n = 1,000,000   時間 =      1.42 ms   前の件数との比 = ×2.1
n = 2,000,000   時間 =      3.16 ms   前の件数との比 = ×2.2
n = 4,000,000   時間 =      7.75 ms   前の件数との比 = ×2.5
比の中央値 = ×2.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== LinkedList を get(i) で全件読む ==
n =     2,000   時間 =      1.25 ms   前の件数との比 =
n =     4,000   時間 =      4.98 ms   前の件数との比 = ×4.0
n =     8,000   時間 =     20.64 ms   前の件数との比 = ×4.1
n =    16,000   時間 =     84.09 ms   前の件数との比 = ×4.1
n =    32,000   時間 =    336.76 ms   前の件数との比 = ×4.0
比の中央値 = ×4.0（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**

- 予想：`ArrayList` は、`get(i)` が O(1) なので全体で O(n)、約 ×2。`LinkedList` は、`get(i)` が O(n) なので全体で O(n²)、約 ×4。
- 実測：`ArrayList` の比の中央値は約 ×2.2、`LinkedList` は約 ×4.0 で、どちらも予想と合っています。
- 同じくらいの時間（5〜8 ms）がかかるのは、`ArrayList` の約400万件と、`LinkedList` の約4,000件です。件数が1,000倍違います。
- 考察の例：`ArrayList` の比が ×2 より少し大きいのは、件数が増えるとデータが CPU のキャッシュに入りきらなくなり、メモリから読む時間が増えるためと考えられます。計算の回数（n 回）は予想どおりで、1回あたりの重さが少し変わっています。

**解説**

- 業務のコードで `List` を受け取るメソッドを書くときは、中身が `ArrayList` とは限りません。`get(i)` で回すと、`LinkedList` が渡されたときだけ急に遅くなります。全件を順に読むなら、どちらでも O(n) になる拡張 for 文で書きます。
