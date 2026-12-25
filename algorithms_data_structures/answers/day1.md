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

- (b) は「内側のループが外側より短いから O(n) くらいでは」と思いがちです。回数を足すと n(n−1)/2 になり、件数が2倍になると約4倍になります。組み合わせを全部見る処理は O(n²) です。`names` が `ArrayList` なので、中の `get(i)`・`get(j)` は O(1) です。もし `names` が `LinkedList` だったら、`get` のたびに先頭（か末尾）からたどる O(n) がかかり、全体は O(n³) になります。
- (e) は Day 1 で一番大切な問題です。ループが1重に見えても、中で呼んでいるメソッドの計算量を掛け算します。`list` を `HashSet` にすれば O(m + n) になります（演習2と同じ直し方）。
- (f) を速くするには、先頭から消さずに拡張 for 文で全部表示してから `list.clear()` します。先頭から取り出したいなら `ArrayDeque` を使います（Day 3）。

## 演習2：退会した会員の注文を速く探す

### 実装する前の問い

1. **会員IDの集合（`HashSet`）を、注文のループに入る前に1回だけ作ります。** 集合なら、会員が増えても、1回調べる手間は平均 O(1) です。集合を作るには、会員の件数 n 回の登録が必要です。会員の一覧は注文ごとに変わらないので、一度作れば、すべての注文の確認に使い回せます。
2. **ループの中で注文ごとに作り直すと、登録だけで m × n 回になります。** 集合を調べる（`contains` を呼ぶ）のは、注文1件につき1回、合わせて m 回です。調べる手間が平均 O(1) でも、登録が m × n 回あるので、全体は O(m × n) のままで、`findSlow` と同じ増え方になります。1件の登録は1回の比較より手間がかかるので、実際には `findSlow` より遅くなることもあります。

**考え方**：「ループの中で、毎回同じ結果になる準備をしていないか」を見ます。毎回同じなら、ループの外に出して1回だけにします。これは `HashSet` に限らず、ループの中の SQL（N+1 問題）や、ループの中でのファイルの読み込みにも使える判断です。

### `OrderMatcher.java` の `find` メソッド

<!-- code-check: solutions/src/main/java/com/example/algo/day1/OrderMatcher.java -->
```java
    public List<Order> find(List<Order> orders, List<String> activeMemberIds) {
        // 会員IDを先に HashSet に入れておく（登録が n 回）。HashSet の contains は平均 O(1)
        Set<String> active = new HashSet<>(activeMemberIds);
        List<Order> result = new ArrayList<>();
        // 注文は元の順番のまま1件ずつ調べる（m 回）。登録と合わせて、全体は平均 O(m + n)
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

- 遅い原因は、ループの中の `List.contains`（O(n)）で、全体が O(m × n) になっていました。会員IDを先に `HashSet` に入れておくと、`contains` が平均 O(1) になります。
- `HashSet` を作るのに n 回、注文を見るのに m 回かかるので、全体は平均 **O(m + n)** です。10万件どうしなら、直す前は最大100億回の比較、直したあとは10万回の登録と10万回の `contains` です。登録や `contains` の1回は、比較1回と同じ手間ではありませんが、件数が増えても平均するとほぼ変わりません。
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
比の中央値 = ×3.8（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== find ==
n =     8,000   時間 =      0.59 ms   前の件数との比 =
n =    16,000   時間 =      0.98 ms   前の件数との比 = ×1.7
n =    32,000   時間 =      2.57 ms   前の件数との比 = ×2.6
n =    64,000   時間 =      4.68 ms   前の件数との比 = ×1.8
n =   128,000   時間 =     10.65 ms   前の件数との比 = ×2.3
n =   256,000   時間 =     28.04 ms   前の件数との比 = ×2.6
比の中央値 = ×2.3（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答え**

- コードから見積もると、`find` は **O(m + n)** です（`HashSet` を作るのに n 回、注文を見るのに m 回）。この計測では注文と会員を同じ件数 n にしているので O(2n) = O(n)、件数を2倍にすると約 ×2 になるはずです。
- 測った比の中央値は約 ×2.3 で、見積もりと合っています。ただし、この倍率だけでは O(n) と O(n log n)（約 ×2.1）を見分けられません。「O(n) だ」といえるのは、コードから見積もったからです。
- 8,000件のとき、`findSlow` は約 84 ms、`find` は約 0.6 ms で、100倍以上の差があります。件数が増えるほど差は広がります。`findSlow` は、注文が増えると `contains` を呼ぶ回数が増え、会員が増えると `contains` 1回の手間も増えるからです。`find` では、会員が増えても `contains` 1回の手間は平均するとほぼ変わりません。その代わり、集合を作る手間（登録が n 回）が最初に1回だけかかります。
- （振り返り）Day 1 の1節「なぜ計算量を考えるのか」の最初の問いも、同じように説明できます。注文も会員も100件から10万件へ1,000倍になると、`findSlow` の比較の最大回数は 1,000 × 1,000 = 100万倍になります。「`for` が1つだから1,000倍」と予想した人は、`contains` の中のループを数えていなかったことになります。実際の時間は、会員 ID がリストのどの位置で見つかるかなどによって変わるので、ちょうど100万倍になるとはかぎりません。
- （振り返り）注文も会員もずっと100件ほどなら、`findSlow` のままでもかまいません。比較は最大でも 100 × 100 = 1万回で、上の例では 1,000件ずつでも約 1.4 ms だからです。ただし、「今は100件」というだけで決めず、これから増えないかを確かめます。増える見込みがあるなら、`find` の形にしておきます。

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
        // get(i) ではなく拡張 for 文で回す（LinkedList が渡されても、端からたどり直さない）
        boolean first = true;
        for (String value : values) {
            if (!first) {
                line.append(',');
            }
            line.append(value);
            first = false;
        }
        return line.toString();
    }
```

**解説**

- Java の `String` は、作ったあとで中身を変えられません。`line += x` は「`line` と `x` をつないだ **新しい文字列** を作る」処理で、そのたびに `line` の中身を全部コピーします。
- k 個目をつなぐときには、それまでにつないだ約 12 × k 文字（1個11文字＋カンマ）を、カンマを足すときと値を足すときの2回コピーします。合計は約 2 × 12 × (1 + 2 + … + n) ≈ 12 × n² 文字です。n = 10万なら、約1,200億文字のコピーになります。
- 一般には、できあがる1行の長さ（総文字数）を L とすると、`joinSlow` は1回ごとに最大 L 文字をコピーするので最悪 **O(n × L)** です。この演習のように1個の長さがほぼ同じなら L は n に比例するので、**O(n²)** になります。
- `StringBuilder` は、中に余裕のある配列を持っていて、そこに書き足していきます。配列がいっぱいになったときだけ、大きな配列に作り直します。ならすと1文字あたり O(1) なので、全体は **出力の総文字数に比例する O(L)** です。1個の長さがほぼ同じなら O(n) です。
- ループは `get(i)` ではなく拡張 for 文にしています。`get(i)` で回すと、`LinkedList` が渡されたときに毎回近いほうの端からたどり直すので、それだけで O(n²) になります（Day 1 の4節「実装の落とし穴：隠れたループ」の「よくある間違い」）。この「余裕を持たせて、たまに作り直す」仕組みは、Day 2 で `ArrayList` を作るときにも出てきます。
