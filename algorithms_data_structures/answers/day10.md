---
layout: default
title: "Day 10: 総合演習：遅い業務コードを計測して直す - 解答例"
---
# Day 10: 総合演習：遅い業務コードを計測して直す - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：どこを、どう直すかを考える

### 1-1：在庫の夜間バッチ

- (a) 集計を0秒にできたら **98秒**（100 − 2）。突き合わせを2秒にできたら **42秒**（10 + 2 + 2 + 28）
- (b) **帳票の書き出し**。42秒のうち28秒（約67 %）で、一番大きい
- (c) **約6,400秒（約1時間47分）**。件数が10倍になると、O(n) の3つは10倍で、100 + 20 + 280 = 400秒。O(n²) の突き合わせは100倍で、6,000秒

**解説**

- (c) では、突き合わせの割合が 60 % から約94 % に増えます。割合は、件数によって変わります。

### 1-2：直すかどうかと、直し方

| | 計算量 | 直すか | 直し方・直さない理由 |
|---|---|---|---|
| (d) | O(m × n) | 直す | 先に `cancelledIds` を `HashSet` に入れる。平均 O(m + n) になる |
| (e) | O(n²) | 直す | 拡張 for 文で回す。O(n) になる。`LinkedList` の `get(i)` は、近いほうの端からたどる |
| (f) | O(n) | 直さない | 内側は多くても47回で、件数 n が増えても変わらない |
| (g) | O(n²) | 直す | `PriorityQueue` に入れて `poll()` で取り出す。全部で多くても 2n 件なので、O(n log n) になる |

**解説**

- (d) は、キャンセルがいつも数件しかないと分かっているなら、そのままでも困りません。「n が増えるかどうか」を確かめて決めます。
- (e) は、`orders` を `ArrayList` にしても、`get(i)` が O(1) になるので、O(n) です。
- (g) は、途中で足されることがあるので、はじめに1回 `sort` するだけでは足りません。足されないなら、1回 `sort` して順に処理するほうが簡単です。

### 1-3：データベース

- (h) **401回**。注文の一覧で1回、会員で200回、支店で200回
- (i) **3回**。注文の一覧で1回、会員をまとめて1回、支店をまとめて1回。会員も支店も多くても200種類なので、1,000個までの `IN` に収まる
- (j) インデックスに並んでいるのは `order_date` で、`YEAR` で計算した結果ではないから。列をそのまま残して、範囲の条件に直す

<!-- code-check: skip SQL -->
```sql
SELECT * FROM orders WHERE order_date >= '2026-01-01' AND order_date < '2027-01-01';
```

- (k) 発展：**注文の行が、明細の数だけ繰り返されるから**。明細が3件ある注文の金額は、3回足される。明細を使わないなら、`JOIN` をやめて `SELECT SUM(amount) FROM orders` とする

**解説**

- (h) で、同じ会員の注文が何件もあっても、今のコードは毎回 SQL を送るので、401回です。
- (h) は、注文・会員・支店を `JOIN` して、1回で取り出すこともできます。注文1件に会員は1人、会員1人に支店は1つなので、行は増えません。会員や支店の行がない注文も残すなら、`LEFT JOIN` にします。
- (k) では、反対に、明細が1件もない注文は、結果から消えます。大きくなるだけとはかぎりません。

## 演習2：夜間処理を、測って直す

### 計算量の見積もり

| メソッド | 直す前 | 理由 | 直したあと |
|---|---|---|---|
| `removeDuplicates` | O(n²) | `ArrayList` の `contains` が O(n) で、それを n 回 | 平均 O(n) |
| `totalByMember` | O(n²) | 会員のリストを前から探す。会員の数も n に比例して増える | 平均 O(n) |
| `shippingFee` | O(n) | 内側のループは、多くても3回 | そのまま |
| `shipments` | O(n²) | `remove(0)` のたびに、残りを全部ずらす | O(n) |
| `topOrders` | O(n² log n) か O(n²) | 1件足すたびに、全部を並べ直す | O(n log n) |
| `toCsv` | O(n²) | `+=` のたびに、それまでの文字列を全部コピーする | O(n) |

**解説**

- `topOrders` は、1回の `sort` を最悪の O(n log n) と考えれば、n 回で O(n² log n) です。実際には、Java の `sort` は、すでに並んでいる部分をうまく使うので、「並んだリストの最後に1件足したもの」なら、1回 O(n) で済み、全体は O(n²) になります。どちらで答えても正解です。

### 直す前の時間の例

受け付けた注文が2万件のときの、`Exercise2Main` の結果です。時間も割合も、パソコンによって違います。

<!-- code-check: skip 実行結果 -->
```
== 夜間処理（受け付けた注文 20,000件） ==
removeDuplicates       252.29 ms    18.8 %
totalByMember          173.86 ms    12.9 %
shippingFee              0.98 ms     0.1 %
shipments               11.12 ms     0.8 %
topOrders              766.24 ms    57.0 %
toCsv                  138.83 ms    10.3 %
total                 1343.33 ms
```

この結果なら、`topOrders` → `removeDuplicates` → `totalByMember` → `toCsv` → `shipments` の順に直します。

### `topOrders`

<!-- code-check: solutions/src/main/java/com/example/algo/day10/NightlyJob.java -->
```java
    public List<SalesOrder> topOrders(List<SalesOrder> orders, int k) {
        List<SalesOrder> ranking = new ArrayList<>(orders);
        ranking.sort(BIGGEST_FIRST);    // 全部そろってから、1回だけ並べる
        return new ArrayList<>(ranking.subList(0, Math.min(k, ranking.size())));
    }
```

### `removeDuplicates`

<!-- code-check: solutions/src/main/java/com/example/algo/day10/NightlyJob.java -->
```java
    public List<SalesOrder> removeDuplicates(List<SalesOrder> orders) {
        List<SalesOrder> result = new ArrayList<>();
        Set<String> seen = new HashSet<>();    // もう見た注文番号
        for (SalesOrder order : orders) {
            if (seen.add(order.orderNo())) {    // もう入っていれば false
                result.add(order);
            }
        }
        return result;
    }
```

### `totalByMember`

<!-- code-check: solutions/src/main/java/com/example/algo/day10/NightlyJob.java -->
```java
    public List<MemberTotal> totalByMember(List<SalesOrder> orders) {
        Map<String, Long> totals = new LinkedHashMap<>();    // 初めて出てきた順に並ぶ
        for (SalesOrder order : orders) {
            totals.merge(order.memberId(), (long) order.amount(), Long::sum);
        }
        List<MemberTotal> result = new ArrayList<>(totals.size());
        for (Map.Entry<String, Long> entry : totals.entrySet()) {
            result.add(new MemberTotal(entry.getKey(), entry.getValue()));
        }
        return result;
    }
```

### `toCsv`

<!-- code-check: solutions/src/main/java/com/example/algo/day10/NightlyJob.java -->
```java
    public String toCsv(List<SalesOrder> orders) {
        StringBuilder csv = new StringBuilder();
        for (SalesOrder order : orders) {
            csv.append(order.orderNo()).append(',').append(order.memberId()).append(',').append(order.amount()).append('\n');
        }
        return csv.toString();
    }
```

### `shipments`

<!-- code-check: solutions/src/main/java/com/example/algo/day10/NightlyJob.java -->
```java
    public List<List<String>> shipments(List<SalesOrder> orders) {
        Queue<SalesOrder> waiting = new ArrayDeque<>(orders);    // 発送を待っている注文
        List<List<String>> result = new ArrayList<>();
        while (!waiting.isEmpty()) {
            List<String> shipment = new ArrayList<>();
            while (shipment.size() < SHIPMENT_SIZE && !waiting.isEmpty()) {
                shipment.add(waiting.poll().orderNo());
            }
            result.add(shipment);
        }
        return result;
    }
```

**解説**

- `topOrders` は、Day 8 の「上位 k 件を求める」の方法（`PriorityQueue` に k 件だけ残す）でも正解です。k が小さければ、比べる回数はさらに減ります。ここでは、1回の `sort` で十分に速いので、簡単なほうにしました。
- `topOrders` の最後で、`subList` をそのまま返さず、`new ArrayList<>(…)` で新しいリストにしています。`subList` は、もとのリストの一部を見せているだけで、別のリストではありません。
- `removeDuplicates` の `seen.add` は、もう入っていれば `false` を返します。「調べて、なければ入れる」を1行で書けます。
- `totalByMember` を `HashMap` にすると、`結果：会員ごとの合計は…` のテストが赤になります。合計は合っていますが、並び順が変わるからです。
- `totalByMember` の `merge` は、キーがなければ値を入れ、あれば、今の値と新しい値を `Long::sum` で足して入れ直します。`get` と `put` で書いても正解です。
- `shipments` は、`ArrayDeque` を使わず、拡張 for 文で注文を順に見て、便が10件になるたびに新しい便を作っても正解です。大切なのは、`remove(0)` で残りをずらさないことです。添字を進めて `orders.get(i)` で読む書き方は、`ArrayList` なら O(n) ですが、`LinkedList` を渡されると O(n²) に戻ります（Day 2）。テストでは、`LinkedList` も渡して確かめています。

### 直したあとの時間の例

<!-- code-check: skip 実行結果 -->
```
== 夜間処理（受け付けた注文 20,000件） ==
removeDuplicates         2.84 ms    16.4 %
totalByMember            4.53 ms    26.2 %
shippingFee              1.08 ms     6.3 %
shipments                2.10 ms    12.1 %
topOrders                3.42 ms    19.8 %
toCsv                    3.32 ms    19.2 %
total                   17.30 ms
```

全体で、約1,343 ms が約17 ms になりました。`shippingFee` の割合は 0.1 % から 6.3 % に増えていますが、遅くなったのではなく、ほかが速くなったためです。

### 2つの問い

1. **内側のループは、送料の段階の数（3回）までで、注文が増えても変わらないからです。** 計算量は O(n) で、測っても全体の 0.1 % でした。直しても、全体は速くなりません。
2. **O(n²) なので、件数が増えると、急に遅くなるからです。** 2万件で約11 ms でも、件数が100倍の200万件になると、約1万倍の約110秒です。直せば O(n) なので、約2 ms の100倍の、約0.2秒で済むはずです。

**解説**

- 2 で、`shipments` がはじめのうち速いのは、`remove(0)` の「ずらす」が、メモリのまとまりを一度に写す、とても速い処理だからです。1回が速くても、O(n²) であることは変わりません。

## 演習3：N+1 問題を直す

### 実装する前の問い

1. **今は 5,000回、直すと1回です。** 今は、同じ会員でも、注文1件ごとに送ります。会員 ID を重ならないように集めると1,000種類で、1回の `IN` に収まります。
2. **「会員 ID → 会員」の `Map` に入れておき、注文を順に見ながら、会員 ID で引きます。** 行の順番は注文の順番で決まるので、`findByIds` の結果の順番は関係なくなります。

### `OrderListService.java` の `toLines`

<!-- code-check: solutions/src/main/java/com/example/algo/day10/OrderListService.java -->
```java
    public List<String> toLines(List<SalesOrder> orders) {
        Set<String> idSet = new HashSet<>();    // 重ならないように集める
        for (SalesOrder order : orders) {
            idSet.add(order.memberId());
        }

        Map<String, Member> membersById = new HashMap<>();
        List<String> ids = new ArrayList<>(idSet);
        for (int from = 0; from < ids.size(); from += MemberTable.MAX_IN) {    // 0件なら、1回もまわらない
            int to = Math.min(from + MemberTable.MAX_IN, ids.size());
            for (Member member : memberTable.findByIds(ids.subList(from, to))) {
                membersById.put(member.memberId(), member);
            }
        }

        List<String> lines = new ArrayList<>();
        for (SalesOrder order : orders) {
            Member member = membersById.get(order.memberId());
            lines.add(order.orderNo() + " " + (member == null ? NO_MEMBER : member.name()));
        }
        return lines;
    }
```

**解説**

- 会員 ID を `List` に集めると、同じ ID が何度も入り、SQL の回数が増えます。`HashSet` に入れれば、重なりがなくなります。
- `subList(from, to)` の to 番目は入りません。`Math.min` を付けないと、最後のまとまりで、リストの件数を超えて例外になります。
- 注文が0件なら `ids` も0件なので、`for` 文は1回もまわらず、SQL も送りません。
- SQL の回数は、直す前は **注文の件数** と同じで、直したあとは **会員 ID の種類の数 ÷ 1,000**（切り上げ）です。同じ会員の注文が多いほど、差が大きくなります。

## 演習4：直す前とあとを測る

### `Exercise4Main.java` の `main` に足すコード

<!-- code-check: solutions/src/main/java/com/example/algo/day10/Exercise4Main.java -->
```java
        // 直したあと：8,000件から 256,000件まで、6段階で測る
        NightlyJob fast = new NightlyJob();
        DoublingRunner.run("直したあと（NightlyJob）", 8_000, 6, n -> {
            List<SalesOrder> received = NightlyData.received(n);
            return () -> result = fast.run(received);
        });
```

### 実行結果の例

時間はパソコンによって違います。

<!-- code-check: skip 実行結果 -->
```
== 直す前（SlowNightlyJob） ==
n =     1,000   時間 =      2.72 ms   前の件数との比 =
n =     2,000   時間 =     10.93 ms   前の件数との比 = ×4.0
n =     4,000   時間 =     46.86 ms   前の件数との比 = ×4.3
n =     8,000   時間 =    177.83 ms   前の件数との比 = ×3.8
比の中央値 = ×4.0（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== 直したあと（NightlyJob） ==
n =     8,000   時間 =      1.14 ms   前の件数との比 =
n =    16,000   時間 =      3.33 ms   前の件数との比 = ×2.9
n =    32,000   時間 =      7.41 ms   前の件数との比 = ×2.2
n =    64,000   時間 =     24.17 ms   前の件数との比 = ×3.3
n =   128,000   時間 =     36.89 ms   前の件数との比 = ×1.5
n =   256,000   時間 =     51.57 ms   前の件数との比 = ×1.4
比の中央値 = ×2.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**

- 予想：直す前は O(n²) で、約4倍。直したあとは、`topOrders` の `sort` が一番大きく、平均 O(n log n) で、2倍より少し大きい。
- 実測：比の中央値は、直す前が ×4.0、直したあとが ×2.2。
- 考察の例：どちらも見積もりと合っている。同じ 8,000件で、約178 ms が約1.1 ms になり、約160倍速くなった。直す前のコードで 256,000件を処理すると、件数が32倍なので、時間は 32 × 32 = 1,024倍の、約182秒（約3分）かかるはず。直したあとは約0.05秒で終わった。

**解説**

- 直したあとの比は、×1.4 から ×3.3 まで、大きくばらついています。時間が短いので、メモリの片付け（ガベージコレクション）などの影響を受けやすいためと考えられます。1段ごとの比ではなく、中央値で見ます（Day 1）。
- 「何倍速くなったか」は、件数によって変わります。O(n²) と O(n log n) の差なので、件数が増えるほど、差は開きます。人に伝えるときは、「8,000件で約160倍」のように、件数と一緒に書きます。
