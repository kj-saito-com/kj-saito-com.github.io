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

| メソッド | 直す前 | 理由 | 直した場合 |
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
removeDuplicates       294.11 ms    22.3 %
totalByMember          187.13 ms    14.2 %
shippingFee              1.09 ms     0.1 %
shipments               11.70 ms     0.9 %
topOrders              708.63 ms    53.7 %
toCsv                  118.14 ms     8.9 %
total                 1320.80 ms
```

20万件のときの時間は、O(n²) のメソッドは100倍、O(n) の `shippingFee` は10倍として見積もります。

| メソッド | 2万件（ms） | 20万件の見積もり（秒） |
|---|---|---|
| `removeDuplicates` | 294 | 約29 |
| `totalByMember` | 187 | 約19 |
| `shippingFee` | 1 | 約0.01 |
| `shipments` | 12 | 約1.2 |
| `topOrders` | 709 | 約71 |
| `toCsv` | 118 | 約12 |
| 全体 | 1,321 | 約132 |

### 直した順番と、終わりにしたところ

この結果では、次の4つを直したところで、目標の10秒に収まりました。

| 順番 | 直したメソッド | どう直したか | 20万件の全体の見積もり（秒） |
|---|---|---|---|
| 1 | `topOrders` | 全部そろってから、1回だけ `sort` する | 約61 |
| 2 | `removeDuplicates` | もう見た注文番号を `HashSet` に入れる | 約32 |
| 3 | `totalByMember` | 会員ごとの合計を `LinkedHashMap` に入れる | 約13 |
| 4 | `toCsv` | `StringBuilder` でつなぐ | 約1.3 |

`Exercise2GoalMain` で、20万件のときの時間を確かめた結果です。目標に収まったかは、1行目の全体（`run`）の時間で決めます。下の内訳は、メソッドを1つずつ別に測ったものなので、`total` は全体の時間と少し違います。

<!-- code-check: skip 実行結果 -->
```
注文 200,000件：全体（run）は 1.52 秒。目標の 10 秒に収まりました

== 夜間処理（受け付けた注文 200,000件） ==
removeDuplicates         9.00 ms     0.6 %
totalByMember           20.80 ms     1.4 %
shippingFee              2.42 ms     0.2 %
shipments             1428.35 ms    96.3 %
topOrders               18.79 ms     1.3 %
toCsv                    4.55 ms     0.3 %
total                 1483.91 ms
```

`shipments` の割合は、約96 % になりました。それでも、全体が目標に収まっているので、ここで終わりにします。**割合は、次に直すところを選ぶためのもので、終わりにするかどうかは、目標で決めます。**

### 報告の例

**倉庫の担当者への返事**

> セールで注文が20万件に増えても、朝5時の出荷準備に間に合う見込みです。20万件で試したところ、注文をまとめる処理は約1.5秒で終わったので、そのあとのデータの送信と最初の便の伝票の印刷が、予定どおり合わせて9分で終われば、5時から準備を始められます。

約1.5秒は、20万件で測った **実測** です。送信と印刷の9分は、測っていない **予定** の時間です。そのため、全体としては「間に合う見込み」と書き、9分で終わるという条件を添えています。

**エンジニアへの引き継ぎ**（直した順番は、上の「直した順番と、終わりにしたところ」の表のとおり）

- 結果の確かめ方：`NightlyJobTest` の7件が緑。重なった注文は最初の1件が残ること、会員や CSV の並び順、送料の境目などに加え、でたらめな注文100通りで、全体の結果が直す前と同じことを確かめている
- 20万件のときの全体の時間：直す前は約132秒（2万件の実測からの見積もり）、直したあとは1.52秒（20万件の実測）。目標の10秒に収まった
- 残したメソッド

| 残したメソッド | 計算量 | 20万件の時間（ms） | 残した理由 |
|---|---|---|---|
| `shippingFee` | O(n) | 2 | 内側のループは、送料の段階の数（3回）までで、注文が増えても変わらない。測っても短い |
| `shipments` | O(n²) | 1,428 | 想定最大の20万件で、全体が目標に収まっている。今、コードを変えて確かめ直す理由がない |

- どうなったら見直すか：想定の件数が20万件より増えるときは、その件数で測り直す。`shipments` は O(n²) なので、件数が2倍になると約4倍の時間がかかる。測り直すときは、まずここを見る。締め切りや出荷準備の時刻、あとに続く処理の時間が変わり、この処理に使える時間が10秒より短くなるときも、目標を決め直して見直す

**解説**

- `shipments` だけを見積もると、40万件で約6秒、60万件で約13秒です。ただし、これは見積もりで、パソコンによっても変わります。「何件を超えたら直す」と言い切るより、「想定が増えたら測り直す」と書くほうが確かです。
- ほかのメソッドを残した報告でも、全部を直した報告でも、測った時間と理由が合っていれば正解です。たとえば、`shipments` の直し方は簡単なので、「件数が増える予定があるから、今のうちに直した」という判断もあります。
- `topOrders` の見積もりは約71秒ですが、直す前のコードを20万件で測ると、約130秒かかりました。件数が増えると、メモリの離れた場所を読む手間も増えるためと考えられます。見積もりは、選ぶときの目安です。目標に収まったかどうかは、想定の件数で測って確かめます。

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

**解説**

- `topOrders` は、Day 8 の「上位 k 件を求める」の方法（`PriorityQueue` に k 件だけ残す）でも正解です。k が小さければ、比べる回数はさらに減ります。ここでは、1回の `sort` で十分に速いので、簡単なほうにしました。
- `topOrders` の最後で、`subList` をそのまま返さず、`new ArrayList<>(…)` で新しいリストにしています。`subList` は、もとのリストの一部を見せているだけで、別のリストではありません。
- `removeDuplicates` の `seen.add` は、もう入っていれば `false` を返します。「調べて、なければ入れる」を1行で書けます。
- `totalByMember` を `HashMap` にすると、`結果：会員ごとの合計は…` のテストが赤になります。合計は合っていますが、並び順が変わるからです。
- `totalByMember` の `merge` は、キーがなければ値を入れ、あれば、今の値と新しい値を `Long::sum` で足して入れ直します。`get` と `put` で書いても正解です。

### `shipments` を直すなら

直す場合は、注文を前から1回だけ見て、便がいっぱいになるたびに、新しい便を作ります。O(n) になります。

<!-- code-check: skip 別の書き方の例（完成版では、直さずに残している） -->
```java
    public List<List<String>> shipments(List<SalesOrder> orders) {
        List<List<String>> result = new ArrayList<>();
        for (SalesOrder order : orders) {
            if (result.isEmpty() || result.get(result.size() - 1).size() == SHIPMENT_SIZE) {
                result.add(new ArrayList<>());    // 最初か、今の便がいっぱいなら、新しい便を作る
            }
            result.get(result.size() - 1).add(order.orderNo());
        }
        return result;
    }
```

**解説**

- もとのコードは、注文を別のリストに写し、先頭から取り出して減らしていました。注文は、はじめから全部そろっていて、途中で増えないので、取り出さなくても、順に見るだけで済みます。
- `waiting` を `ArrayDeque` に替えて、`poll()` で取り出しても O(n) になります。処理の途中で新しい注文が届き、後ろに足されるような処理なら、こちらが向いています（Day 3）。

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
n =     1,000   時間 =      2.47 ms   前の件数との比 =
n =     2,000   時間 =      9.91 ms   前の件数との比 = ×4.0
n =     4,000   時間 =     43.33 ms   前の件数との比 = ×4.4
n =     8,000   時間 =    172.00 ms   前の件数との比 = ×4.0
比の中央値 = ×4.0（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== 直したあと（NightlyJob） ==
n =     8,000   時間 =      2.76 ms   前の件数との比 =
n =    16,000   時間 =     10.83 ms   前の件数との比 = ×3.9
n =    32,000   時間 =     33.21 ms   前の件数との比 = ×3.1
n =    64,000   時間 =    140.77 ms   前の件数との比 = ×4.2
n =   128,000   時間 =    525.34 ms   前の件数との比 = ×3.7
n =   256,000   時間 =   2115.97 ms   前の件数との比 = ×4.0
比の中央値 = ×3.9（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**（演習2で `shipments` を残した場合）

- 予想：直す前は O(n²) で、約4倍。直したあとも、O(n²) の `shipments` を残したので、件数が増えると約4倍に近づく。
- 実測：比の中央値は、直す前が ×4.0、直したあとが ×3.9。
- 考察の例：どちらも見積もりと合っている。増え方は同じでも、同じ 8,000件で、約172 ms が約2.8 ms になり、約60倍速くなった。直す前のコードで 256,000件を処理すると、件数が32倍なので、時間は 32 × 32 = 1,024倍の、約176秒（約3分）かかるはず。直したあとは約2.1秒で終わった。

**解説**

- `shipments` も直した場合は、`topOrders` の `sort` が一番大きく、平均 O(n log n) になります。比の中央値は ×2 くらいです。
- 計算量が同じ O(n²) でも、かかる時間は大きく違います。`shipments` の `remove(0)` の「ずらす」は、メモリのまとまりを一度に写す、とても速い処理だからです。一方で、比は約4倍のままなので、件数がもっと増えれば、いつかは目標に収まらなくなります。残したメソッドに「見直す条件」を書くのは、このためです。
- 「何倍速くなったか」は、件数によって変わることがあります。人に伝えるときは、「8,000件で約60倍」のように、件数と一緒に書きます。
