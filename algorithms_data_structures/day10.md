---
layout: default
title: "Day 10: 総合演習：遅い業務コードを計測して直す"
---
# Day 10: 総合演習：遅い業務コードを計測して直す

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 遅い処理は、勘で直さない。部分ごとに時間を測り、一番遅いところから、1回に1か所だけ直す。目標の時間に収まったら終わる
2. 原因の多くは、ループの中に隠れた「件数に比例する処理」。探すなら `HashMap`・`HashSet`、先頭から取り出すなら `ArrayDeque`、並べるのは1回だけ、文字列は `StringBuilder` でつなぐ
3. データベースとのやり取りは、SQL の **回数** と、1回の **時間** を分けて見る。1件ごとに SQL を送る N+1 問題は、まとめて取り出す形に直す
4. 速くしても、結果が変わったら失敗。並び順、重なったときに選ばれるもの、使い回したエンティティの書き換えに気をつけ、直す前と結果を比べる
</div>

## この日のゴール

- 処理を部分に分けて時間を測り、どこから直すかを、数字で説明できる
- 遅いコードの計算量を見積もり、これまでに学んだデータ構造で直せる
- N+1 問題に気づき、SQL の回数を減らせる
- 直す前とあとで結果が同じことを、テストで確かめられる
- 直さなくてよいところを、理由を付けて残せる

**準備**：Day 9 までと同じ `algorithms-exercises` プロジェクトを使います。Day 10 の演習は `com.example.algo.day10` パッケージにあります。

<div class="callout" markdown="1">
**前提の復習**：この Day では、次のことを使います。Day 5・7・9 の知識がなくても解けます。

- **Day 1**：計算量はコードから見積もり、測って確かめる。`List` の `contains` は O(n)
- **Day 2・3**：`ArrayList` の `remove(0)` は、残りを全部ずらすので O(n)。キューは `ArrayDeque` で作る
- **Day 4**：`HashMap`・`HashSet` で引くのは平均 O(1)。ただし、並び順は覚えていない。入れた順が要るなら `LinkedHashMap`
- **Day 6・8**：並んでいれば、速く探せる。データベースのインデックスも同じ。`PriorityQueue` は、一番小さいものをすぐ取り出せる
</div>

## 1. 直す手順（測ってから、1か所ずつ） <span class="sec-core">★重点</span>

「夜間バッチが朝までに終わらない」と言われたとき、コードを眺めて、怪しいところを片っ端から直すのは、よい方法ではありません。遅くもないところを直して時間を使い、何が効いたのかも分からなくなります。次の手順で進めます。

{% include figure.html src="day10/cycle.svg" alt="測る、一番遅いところを選ぶ、コードを読んで計算量を見積もる、1か所だけ直す、結果が同じか確かめる、の順に進み、また測るに戻る。目標の時間に収まったら終わる。" caption="図10-1　測って、選んで、読んで、1か所直して、確かめる" %}

1. **測る**：処理を部分に分けて、それぞれの時間を測る。このとき、「想定している最大の件数で、1時間以内に終わる」のような **目標** も決めておく。目標は、あとに続く処理や仕事が始まる時刻から逆算する
2. **選ぶ**：一番時間のかかっている部分を選ぶ
3. **読む**：その部分のコードから、計算量を見積もる。件数が増えたら、どうなるかも考える
4. **直す**：1か所だけ直す
5. **確かめる**：直す前と、結果が同じかどうかを確かめる。そして、また測る

1回に1か所だけ直すのは、**どの変更が効いたか** と、**どの変更で結果が変わったか** が、すぐ分かるようにするためです。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
直し始める前に、「結果が同じこと」を確かめるテストを用意します。テストがないなら、直す前のコードで結果を作って取っておき、直したあとの結果と比べます。演習2では、直す前のコードを `SlowNightlyJob` として残し、これと比べます。
</div>

## 2. どこから直すか（全体に占める割合） <span class="sec-core">★重点</span>

月末の請求バッチが、全部で100秒かかっているとします。部分ごとに測ると、次のとおりでした。

| 部分 | 時間 | 割合 |
|---|---|---|
| 読み込み | 3秒 | 3 % |
| 突き合わせ | 80秒 | 80 % |
| 並べ替え | 5秒 | 5 % |
| 書き出し | 12秒 | 12 % |

並べ替えを工夫して、5秒を1秒にしました。5倍も速くなりましたが、全体は100秒が96秒になっただけです。一方、突き合わせを80秒から1秒にすると、全体は21秒になります。

{% include figure.html src="day10/time-share.svg" alt="直す前は、読み込み3秒、突き合わせ80秒、並べ替え5秒、書き出し12秒で、合わせて100秒。並べ替えを5秒から1秒にしても、全体は96秒。突き合わせを80秒から1秒にすると、全体は21秒になる。" caption="図10-2　割合の小さいところを直しても、全体はほとんど変わらない" %}

**割合が x % の部分は、どんなに速くしても、全体を x % より多くは減らせません。** だから、割合の大きいところから直します。

突き合わせを直すと、次に大きいのは、21秒のうち12秒（約57 %）の書き出しです。**一番遅いところは、直すたびに変わる** ので、毎回測り直します。

### 割合が小さくても、増え方に気をつける

測るのは、ふつう、今の件数です。件数が増えると、割合も変わります。

たとえば、1万件のとき、O(n²) の部分が1秒、O(n) の部分が9秒かかったとします。件数が10倍の10万件になると、O(n²) の部分は約100倍の100秒、O(n) の部分は約10倍の90秒になり、順位が入れ替わります。

**時間の割合と、計算量の両方** を見て決めます。測るデータも、本番に近い件数にします。

## 3. 遅くなる原因と直し方 <span class="sec-core">★重点</span>

業務のコードが件数とともに急に遅くなるとき、原因の多くは、**ループの中に隠れた、件数に比例する処理** です。これまでの Day で学んだものを、直し方と一緒にまとめます。

| 遅い書き方（ループの中） | 1回の手間 | 直し方 | 直したあとの1回の手間 | 学んだ Day |
|---|---|---|---|---|
| `list.contains(x)` | O(n) | 先に `HashSet` に入れる | 平均 O(1) | 1・4 |
| `List` を回して、ID の同じものを探す | O(n) | 先に `HashMap` に入れて引く | 平均 O(1) | 4 |
| `arrayList.remove(0)` | O(n) | `ArrayDeque` の `poll()` | O(1) | 3 |
| `linkedList.get(i)` | O(n) | 拡張 for 文で回す | O(1) | 2 |
| `list.sort(…)` | 最悪 O(n log n) | 全部そろってから1回だけ並べる。途中で取り出すなら `PriorityQueue` | ― | 8 |
| `text += …` | O(つないだ文字数) | `StringBuilder` の `append` | 足す文字数だけ（ならして） | 1 |

「探すループ」を直す例です。注文の明細から、商品の単価を引いて、合計金額を求めます。

```java
// 直す前：明細 m 件 × 商品 n 件。O(m × n)
long total = 0;
for (OrderLine line : lines) {
    for (Product product : products) {
        if (product.code().equals(line.productCode())) {
            total += (long) product.price() * line.quantity();
            break;
        }
    }
}
```

```java
// 直したあと：平均 O(m + n)。商品コードは重ならないものとする
Map<String, Product> productByCode = new HashMap<>();
for (Product product : products) {
    productByCode.put(product.code(), product);
}
long total = 0;
for (OrderLine line : lines) {
    Product product = productByCode.get(line.productCode());
    if (product != null) {
        total += (long) product.price() * line.quantity();
    }
}
```

直し方の形は、どれも似ています。**ループの中で毎回していることを、ループの前に1回だけ済ませておく** か、**その操作が得意な入れ物に替える** かのどちらかです。

### 二重ループなら、いつも遅いわけではない

ループが二重でも、内側の回数が **件数と関係なく決まっている** なら、O(n) です。たとえば、注文ごとに、7つしかない曜日の表を順に見るだけなら、多くても7回です。計算量は、ループの数ではなく、**何が増えたら、何回増えるか** で考えます。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **ループの中で `HashMap` を作り直す**：作るのに O(n) かかるので、探すループと変わらない。作るのは、ループの前に1回だけ
- **`HashMap` に入れてから、`containsValue` で探す**：値から探すのは、全部を見る（Day 4）。探すときに使うものを、キーにする
- **1回しか探さないのに、`HashMap` を作る**：作る手間のほうが大きい。1回だけなら、前から探せばよい（Day 6）
</div>

## 4. データベースとのやり取り（N+1 問題） <span class="sec-core">★重点</span>

Day 1 で名前だけ出てきた、**N+1 問題** です。注文の一覧を取り出し、注文ごとに明細を取り出します。

```java
List<OrderEntity> orders = findOrders();                     // SQL を1回
for (OrderEntity order : orders) {
    List<Item> items = findItems(order.getOrderId());        // 注文1件ごとに、SQL を1回
    System.out.println(order.getOrderId() + " " + items.size() + "件");
}
```

一覧の SQL が1回、明細の SQL が注文の件数 N 回で、合わせて **N + 1 回** です。Java のコードは一重のループで、計算量も悪くないように見えます。しかし、SQL は1回送るたびに、ネットワークを通ってデータベースまで行き、結果を持って帰ってきます。この往復に2ミリ秒かかるなら、注文1,000件で、往復だけで約2秒です。

{% include figure.html src="day10/n-plus-one.svg" alt="上：注文の一覧を1回で取り出したあと、注文1件ごとに明細の SQL を送る。注文が1,000件なら、1 + 1,000 = 1,001回。下：注文の一覧を1回で取り出し、注文番号をまとめて渡して、明細を1回で取り出す。合わせて2回。" caption="図10-3　N+1 問題では、注文の数だけ往復する" %}

### まとめて取り出し、Map から引く

注文番号を先に集め、`IN` を使って、明細を **まとめて1回で** 取り出します。

```sql
SELECT * FROM order_items WHERE order_id IN ('A001', 'A002', 'A003');
```

戻ってきた明細を、注文番号ごとの `Map` に分けておけば、あとはメモリの中で引くだけです。

```java
List<OrderEntity> orders = findOrders();                     // SQL を1回
List<String> orderIds = new ArrayList<>();
for (OrderEntity order : orders) {
    orderIds.add(order.getOrderId());                        // 注文番号は主キーなので、重ならない
}

Map<String, List<Item>> itemsByOrderId = new HashMap<>();
if (!orderIds.isEmpty()) {                                   // 0件なら、SQL を送らない
    for (Item item : findItemsByOrderIds(orderIds)) {        // SQL を1回
        itemsByOrderId.computeIfAbsent(item.orderId(), id -> new ArrayList<>()).add(item);
    }
}

for (OrderEntity order : orders) {
    List<Item> items = itemsByOrderId.getOrDefault(order.getOrderId(), List.of());
    System.out.println(order.getOrderId() + " " + items.size() + "件");
}
```

`computeIfAbsent` は、キーがなければ新しいリストを作って入れ、あれば今あるリストを返します。気をつけることは、3つです。

- **`IN` に書ける数には、上限があることが多い**：1,000個までのデータベースもある。多いときは、1,000個ずつに分けて送る
- **0件のときは送らない**：`IN ()` は、多くのデータベースでエラーになる
- **戻ってくる順番は、決まっていない**：`IN` に書いた順に返るとはかぎらない。だから、並び順に頼らず、`Map` から引く

### JOIN で1回にする

表をつなぐ `JOIN` を使えば、1回の SQL で取り出せます。注文と会員のように、相手が **多くても1件** なら、`JOIN` が簡単です。

ただの `JOIN` では、相手が **1件もない** 注文は、結果から消えます。退会した会員の注文や、明細が0件の注文も一覧に残すなら、`LEFT JOIN` を使います。

注文と明細のように、相手が **何件もある** ときは、注文の行が、明細の数だけ繰り返されます。注文が同じ行のまま何度も出てくるので、件数や金額を数えるときは、重ねて数えないようにします。

### 回数と、1回の時間を分けて見る

データベースが関係する処理が遅いときは、次の2つを分けて調べます。

| 調べること | 原因の例 | 直し方 |
|---|---|---|
| SQL を **何回** 送っているか | N+1 問題 | `IN`・`JOIN` でまとめる |
| **1回の SQL** が何秒かかっているか | インデックスがない、条件の書き方で使えない | `EXPLAIN` で調べ、インデックスや条件を直す（Day 8 の6節「B-tree とデータベースのインデックス」） |

SQL の回数は、SQL をログに出す設定にすると分かります。同じ形の SQL が、値だけを変えてずらりと並んでいたら、N+1 問題を疑います。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **開発環境で気づかない**：データが10件なら11回なので、すぐ終わる。データベースも近くにあることが多く、往復の時間も短い
- **N+1 問題を避けようとして、表を全部取り出す**：要らない行まで運ぶので、かえって遅くなったり、メモリが足りなくなったりする。要る行だけを、`WHERE` で絞る
- **O/R マッパー（SQL を自動で作る部品）を使っているから大丈夫、と思う**：`order.getItems()` のような、ただの getter に見えるところで、SQL が送られることがある
</div>

## 5. 実装の落とし穴：速くしたら、結果が変わった <span class="sec-core">★重点</span>

性能を直すときに一番困るのは、速くならないことよりも、**速くなったのに、結果が変わっていること** です。例外も出ないので、気づくのが遅れます。

### 並び順が変わる

`List` を `HashMap` に替えると、並び順がなくなります。会員を M-900、M-100、M-500 の順に入れて、キーを順に見た結果です。

```
HashMap        → [M-100, M-500, M-900]
LinkedHashMap  → [M-900, M-100, M-500]
```

`HashMap` の順番は、たまたまこうなっただけで、入れた順でも、決まった順でもありません（Day 4）。もとのコードが「初めて出てきた順」で返していたなら、`LinkedHashMap` を使います。

### 重なったときに、選ばれるものが変わる

3節「遅くなる原因と直し方」の商品の例で、もし、同じ商品コードが2件あったらどうなるでしょうか。

{% include figure.html src="day10/first-last.svg" alt="商品のリストに、P-01 の100円、P-02 の300円、P-01 の120円がある。前から探して見つかったら止めるループでは、最初の100円が選ばれる。put で Map に入れると、あとの120円で上書きされ、120円が選ばれる。putIfAbsent で入れると、最初の100円が選ばれる。" caption="図10-4　前から探すと最初の1件、put で入れると最後の1件になる" %}

前から探して `break` するループは、**最初の1件** を選びます。`put` で `Map` に入れると、あとから来たもので上書きされ、**最後の1件** が残ります。同じ結果にしたいなら、`putIfAbsent`（キーがなければ入れる）を使います。

そもそも、重なっていること自体が、データのまちがいかもしれません。「重ならないはず」と決めつけず、どちらにするべきかを確かめます。

### 直さなくてよいところまで直す

コードを変えれば、まちがいが入るおそれがあり、確かめる手間もかかります。次のような部分は、そのままにします。

- 件数が、これからも増えない（都道府県、曜日など）
- 想定している最大の件数で測って、全体が目標に収まっている

2つ目では、O(n²) の処理が残ることもあります。それでもかまいませんが、件数が想定より増えると、急に遅くなります。**なぜ残したか** と、**どうなったら見直すか**（「想定の件数が増えたら、その件数で測り直す」など）を、一緒に書いておきます。次に見る人が、見落としなのか、分かって残したのかで迷いません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **速さだけをテストする**：速いけれどまちがっているコードも、通ってしまう。結果のテストが先
- **きれいなデータだけで比べる**：重なりがある、0件、同じ金額、ちょうど境目の値のデータでも、直す前と比べる
</div>

## 6. 計算時間を測る <span class="sec-core">★重点</span>

### 件数が少ないと、差に気づけない

3節「遅くなる原因と直し方」の、探すループと `HashMap` を、明細と商品を同じ件数にして測りました（時間はパソコンによって違います）。

| 明細・商品の件数 | 探すループ | `HashMap`（作る時間も入れる） |
|---|---|---|
| 100件ずつ | 0.007 ms | 0.002 ms |
| 1,000件ずつ | 0.6 ms | 0.02 ms |
| 10,000件ずつ | 82 ms | 0.3 ms |
| 100,000件ずつ | 8,300 ms | 9 ms |

100件では、どちらも一瞬です。テストデータが100件しかなければ、遅いことに気づけません。10万件では、約8秒と約0.01秒の差になります。

探すループは O(m × n) です。ここでは両方を同じ件数 n で増やしているので、件数が10倍になると、約100倍になるはずです。1万件から10万件では約100倍で、見積もりと合っています。

`HashMap` のほうは、1万件から10万件で、10倍より大きく増えています。件数が多くなると、メモリの離れた場所を読みに行く手間も増えるためと考えられます（Day 8）。それでも、ループとの差は、けた違いです。

### 部分ごとに測る

1節「直す手順」の「測る」では、次のように、部分の前後で時刻を取ります。

```java
long start = System.nanoTime();
List<OrderEntity> orders = load();
long loaded = System.nanoTime();
List<Invoice> invoices = match(orders);
long matched = System.nanoTime();

System.out.printf("読み込み   %.1f ms%n", (loaded - start) / 1_000_000.0);
System.out.printf("突き合わせ %.1f ms%n", (matched - loaded) / 1_000_000.0);
```

演習2の `Exercise2Main` も、同じ考え方で、メソッドごとの時間と割合を表示します。実際の業務では、バッチのログに、部分ごとの開始と終了の時刻を出しておくと、遅くなったときにすぐ調べられます。どのメソッドに時間がかかっているかを自動で調べる道具（**プロファイラ**）もあります。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **1回だけ測って、数 % の差で決める**：測るたびにばらつく。何回か測り、大きな差だけを見る（Day 1）
</div>

## トピック：エンティティを入れるときの落とし穴 <span class="sec-core">★重点</span> {#entity-pitfalls}

同じ注文を何度もデータベースから取り出しているとき、一度取り出したものを `Map` に入れて **使い回す** のは、よくある直し方です。このとき、使い回すエンティティを **書き換えている** と、結果が変わります。

[Day 1 のトピック「エンティティを入れるときの落とし穴」](day1#entity-pitfalls)の `OrderEntity`（注文1件を表すクラス）を使います。1つの注文を、何回かに分けて発送します。発送1回ごとに、注文の金額に送料500円を足した金額を、伝票に書きます。`findOrder(注文番号)` は、注文をデータベースから取り出すメソッドで、呼ばれるたびに新しいインスタンスを作って返します。A001 は 3,000円、A002 は 1,000円です。

```java
// 直す前：発送1回ごとに、SQL を1回送る
List<String> deliveries = List.of("A001", "A002", "A001", "A001");    // 発送する注文番号
for (String orderId : deliveries) {
    OrderEntity order = findOrder(orderId);
    order.setAmount(order.getAmount() + 500);
    System.out.println(order.getOrderId() + " " + order.getAmount());
}
```

```
A001 3500
A002 1500
A001 3500
A001 3500
```

SQL を減らすため、取り出した注文を `Map` に入れて使い回します。`computeIfAbsent` は、キーがないときだけ `findOrder` を呼びます。

```java
// 悪い例：使い回している注文を、書き換える
Map<String, OrderEntity> orderById = new HashMap<>();
for (String orderId : deliveries) {
    OrderEntity order = orderById.computeIfAbsent(orderId, id -> findOrder(id));
    order.setAmount(order.getAmount() + 500);
    System.out.println(order.getOrderId() + " " + order.getAmount());
}
```

```
A001 3500
A002 1500
A001 4000
A001 4500
```

SQL は4回から2回に減りましたが、A001 の金額が、発送のたびに500円ずつ増えています。

{% include figure.html src="day10/cached-entity.svg" alt="上：毎回取り直すと、A001 はいつも3000円から始まり、500円を足して3500円になる。下：Map に入れて使い回すと、同じインスタンスに500円を足し続けるので、3500円、4000円、4500円になる。" caption="使い回すと、前の回の書き換えが残る" %}

`Map` から返ってくるのは、いつも **同じインスタンス** です。直す前のコードは、毎回新しいインスタンスを書き換えて捨てていたので、たまたま困っていなかっただけです。

**使い回すものは、書き換えません。** 計算した結果は、別の変数に入れます。

```java
// 良い例：注文は読むだけにして、伝票の金額は別の変数に入れる
Map<String, OrderEntity> orderById = new HashMap<>();
for (String orderId : deliveries) {
    OrderEntity order = orderById.computeIfAbsent(orderId, id -> findOrder(id));
    int slipAmount = order.getAmount() + 500;
    System.out.println(order.getOrderId() + " " + slipAmount);
}
// 直す前と同じ、3500、1500、3500、3500 になる
```

Day 3 の「Undo のスタックに積んだ注文を書き換えると、履歴まで変わる」と、根は同じです（[Day 3 のトピック](day3#entity-pitfalls)）。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **同じ注文が1回しか出てこないデータで確かめる**：使い回しが起きないので、正しく見える。同じ注文が2回以上出てくるデータで、直す前と比べる
- **使い回す `Map` を、いつまでも残しておく**：データベースの金額が変わっても、古い金額を使い続ける。件数が増えれば、メモリも使い続ける。1回の処理の中だけで使い、終わったら捨てる
- **呼び出した先のメソッドで書き換える**：渡した先で `setAmount` を呼んでも、`Map` の中の注文が変わる。ループの中だけを見ていると気づけない
</div>

<div class="callout" markdown="1">
**もっと知りたい人へ**：「メソッドから受け取ったものは、新しいのか、使い回しなのか」「書き換えられないようにするには、どう作ればよいか」といった話は、別の教材「[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)」の [Day 5](https://kj-saito-com.github.io/object_memory/day5)（新しいのか、使い回しなのか）と [Day 3](https://kj-saito-com.github.io/object_memory/day3)（書き換えられない作り方）で扱います。
</div>

## 7. 他の言語では

直す手順も、原因の見つけ方も、どの言語でも同じです。

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 時間を測る | `System.nanoTime()` | `performance.now()` | `time.perf_counter()` |
| ID で引く | `HashMap` | `Map` | `dict` |
| あるか調べる | `HashSet` | `Set` | `set` |
| 先頭から取り出す | `ArrayDeque` | 配列と、次に読む位置の番号 | `collections.deque` |
| 文字列をたくさんつなぐ | `StringBuilder` | 配列に入れて `join('')` | リストに入れて `''.join(a_list)` |
| 遅いところを調べる道具 | プロファイラ（JDK Flight Recorder など） | ブラウザの開発者ツール | `cProfile` モジュール |

N+1 問題は、どの言語から SQL を送っても起きます。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `array.includes(x)` や、Python の `x in a_list` は、`List` の `contains` と同じで、前から探す O(n) です。何度も調べるなら、`Set`・`set` に入れます
- JavaScript の `for` 文の中で、1件ごとに `await fetch(…)` と書くと、1件の返事を待ってから次を送ります。N+1 問題と同じ形なので、まとめて取り出せる API がないかを先に調べます
- JavaScript の `Map` と、Python の `dict`（3.7 から）は、入れた順に並びます。同じつもりで Java の `HashMap` を使うと、順番が変わります
</div>

## 8. 演習

演習は4つです。演習1〜3が<span class="sec-core">★重点</span>、演習4は<span class="sec-adv">発展</span>です。演習1にも発展の追加問題があります。答えや計測の結果は、記録ファイル `notes/day10.md` に書きます。

### 演習1：どこを、どう直すかを考える <span class="sec-core">★重点</span>

**1-1**：在庫の夜間バッチを、1万件のデータで測りました。(a)〜(c) の答えと、その計算を `notes/day10.md` に書きます。

| 部分 | 計算量 | 時間（1万件） |
|---|---|---|
| 取込 | O(n) | 10秒 |
| 在庫の突き合わせ | O(n²) | 60秒 |
| 集計 | O(n) | 2秒 |
| 帳票の書き出し | O(n) | 28秒 |

- (a) 集計の時間を0秒にできたら、全体は何秒になりますか。突き合わせを2秒にできたら、全体は何秒になりますか
- (b) 突き合わせを2秒にしたあと、次に調べるのはどの部分ですか
- (c) **何も直さずに**、件数が10万件になると、全体は約何秒になりますか。計算量のとおりに増えるものとします

**1-2**：次の (d)〜(g) について、**計算量**・**直すかどうか**・**直すなら、どう直すか** を `notes/day10.md` に書きます。

```java
// (d)  orders は ArrayList<OrderEntity>（m 件）、cancelledIds は ArrayList<String>（n 件）
int count = 0;
for (OrderEntity order : orders) {
    if (cancelledIds.contains(order.getOrderId())) {
        count++;
    }
}

// (e)  orders は LinkedList<OrderEntity>（n 件）
long total = 0;
for (int i = 0; i < orders.size(); i++) {
    total += orders.get(i).getAmount();
}

// (f)  prefectures は、都道府県の名前が入った ArrayList<String>（47件）、addresses は ArrayList<String>（n 件）
//      startsWith の手間は O(1) とする
int unknown = 0;
for (String address : addresses) {
    boolean found = false;
    for (String prefecture : prefectures) {
        if (address.startsWith(prefecture)) {
            found = true;
            break;
        }
    }
    if (!found) {
        unknown++;
    }
}

// (g)  waiting は ArrayList<Integer>（n 件）。問い合わせの優先順位の番号が入っていて、小さいものから処理する
//      処理している途中で、waiting に新しい番号が足されることがある（足されるのは、全部で n 件まで）
while (!waiting.isEmpty()) {
    Integer next = Collections.min(waiting);    // 一番小さいものを、全部を見て探す
    waiting.remove(next);                       // remove(Object)。前から探して取り除く
    handle(next);                               // 1件の処理。O(1) とする
}
```

**1-3**：データベースの問題です。`notes/day10.md` に、答えと理由を書きます。

- (h) 次の処理は、注文が200件のとき、SQL を何回送りますか。`find` で始まるメソッドは、どれも、呼ばれるたびに SQL を1回送ります

```java
for (OrderEntity order : findOrders()) {
    Member member = findMember(order.getMemberId());
    Branch branch = findBranch(member.branchId());
    System.out.println(order.getOrderId() + " " + member.name() + " " + branch.name());
}
```

- (i) (h) を、`IN` でまとめて取り出す形に直すと、SQL は何回になりますか。`IN` に書ける数は、1,000個までとします
- (j) `orders` 表の `order_date` にはインデックスがあります。それでも、次の SQL は、ふつうはインデックスで範囲を絞れません。それはなぜですか。どう直しますか

```sql
SELECT * FROM orders WHERE YEAR(order_date) = 2026;
```

- (k) <span class="sec-adv">発展</span>：注文の合計金額を求めるつもりで、次の SQL を書いたら、正しい合計より大きくなりました。それはなぜですか。`amount` は注文1件の金額で、`orders` 表にあります

```sql
SELECT SUM(o.amount) FROM orders o JOIN order_items i ON i.order_id = o.order_id;
```

### 演習2：夜間処理を、測って直す <span class="sec-core">★重点</span>

受け付けた注文をまとめて処理する、夜間処理です。結果は正しいのですが、件数が増えると、とても遅くなります。次のセールを前に、倉庫の担当者から「注文が増えても、朝5時の出荷準備に間に合いますか」と聞かれました。1節「直す手順」のとおりに直し、最後の報告で、この問いに答えます。

- **ファイル**：`src/main/java/com/example/algo/day10/NightlyJob.java`
- **書き換える場所**：`run` **以外** のメソッドの中身。メソッドの名前・引数・戻り値の型は変えない
- **測るプログラム**（変更しない）：`src/main/java/com/example/algo/day10/` の2つ
  - `Exercise2Main.java`：2万件で、メソッドごとの時間を測る。直す前でもすぐ終わるので、直すところを選ぶときに使う
  - `Exercise2GoalMain.java`：20万件で、目標に収まったかを確かめる。直す前に実行すると何分もかかるので、最後に使う
- **テスト**：`src/test/java/com/example/algo/day10/` の2つ
  - `NightlyJobTest.java`：結果が正しいかを確かめる。直す前から緑
  - `NightlyJobLoadTest.java`：20万件の処理が30秒以内に終わるかを確かめる。直す前は赤

| メソッド | すること |
|---|---|
| `removeDuplicates` | 2回届いた注文を、最初の1件だけにする |
| `totalByMember` | 会員ごとに金額を合計する。会員が初めて出てきた順に並べる |
| `shippingFee` | 送料の合計を求める |
| `shipments` | 前から10件ずつ、便に分ける |
| `topOrders` | 金額の大きい注文を、上から k 件選ぶ |
| `toCsv` | 注文の一覧を、CSV の文字列にする |

次の決まりがあります。

- どのメソッドも、渡されたリストを書き換えない。渡されるリストに `null` は入っていない
- `run` と `removeDuplicates` に渡されるリストには、同じ注文番号の注文が2回以上入っていることがある。ほかのメソッドに渡されるリストでは、注文番号は重ならない
- 渡されるリストは、`ArrayList` のように、`get(i)` が O(1) のもの。`removeDuplicates` の結果は、あとのメソッドに渡されるので、これも `get(i)` が O(1) のリストで返す（`LinkedList` では返さない）
- 注文番号と会員 ID に使う文字は、半角の英数字とハイフンだけ。カンマや改行は入らないので、`toCsv` では、そのままつないでよい

**業務の目標** は、次のとおりです。**どのメソッドを直し、どこで終わりにするかは、測った結果から自分で決めます。** 全部を直す必要はありません。

- **件数**：1日の注文は、ふだんは2万件くらい。セールの日に、最大で20万件になると想定している
- **時間**：20万件の日でも、夜間処理の全体（`run`）が **10秒以内** に終わる。注文は4時50分に締め切り、倉庫は5時に出荷準備を始める。その間の10分のうち、夜間処理のあとに続く「倉庫へのデータ送信」と「伝票の印刷」に9分、予備に50秒を取ってあるので、この処理に使えるのは残りの10秒
- **測り方**：この演習では、自分のパソコンを本番の環境とみなす。自分のパソコンで `Exercise2GoalMain` を実行し、最初に表示される全体（`run`）の時間を見る（注文のデータを作る時間は入らない）

**手順**

1. **測る前に**、6つのメソッドの計算量をコードから見積もり、`notes/day10.md` の表に書きます。一番遅そうなメソッドも予想します。注文は n 件で、会員の数も n に比例して増えるものとします。
2. `NightlyJobTest` を実行し、7件すべて緑になることを確かめます。
3. `Exercise2Main` を実行し、2万件のときのメソッドごとの時間を、`notes/day10.md` の「直す前」に書きます。計算量から、件数が10倍の **20万件になったときの時間** も見積もります（O(n) は約10倍、O(n²) は約100倍。O(n log n) は約10倍と考えてかまいません）。
4. 20万件で一番時間がかかりそうなメソッドを、**1つだけ** 直します。
5. `NightlyJobTest` を実行し、7件が緑のままであることを確かめます。続けて `Exercise2Main` を実行し、20万件のときの全体の時間を見積もり直します。直したメソッドと、見積もった時間を、`notes/day10.md` に書きます。
6. 見積もりが10秒より十分に短くなるまで、4と5を繰り返します。
7. `Exercise2GoalMain` を実行し、20万件の全体が10秒以内に収まったかを確かめます。続けてメソッドごとの時間も表示されるので、収まっていなければ、それを見て4に戻ります。件数が増えると、見積もりより遅くなることもあるので、最後は必ず、想定の件数で測ります。
8. `NightlyJobLoadTest` を実行し、緑になることを確かめます。
9. `notes/day10.md` の「報告」に、次のことを書きます。夜間処理を引き継ぐ人に渡すつもりで書きます。
   - 結果が変わっていないことを、何で確かめたか（`NightlyJobTest` が確かめている内容と、その結果）
   - 20万件のときの全体の時間。直す前は手順3の **見積もり**、直したあとは手順7の **実測** と分かるように書く。目標に収まり、5時の出荷準備に間に合うかどうかも書く
   - 直さずに **残したメソッド** の全部について、計算量と、残した理由
   - どうなったら、その判断を見直すか（目標を決めている、件数と時間の両方から考える）

<div class="callout" markdown="1">
**30秒と10秒の違い**：`NightlyJobLoadTest` の30秒は、とても遅い処理が残っていないかを、どのパソコンでも見分けられるように、余裕を持たせた時間です。業務の目標ではないので、緑になっても、10秒に収まったとはかぎりません。目標に収まったかは、`Exercise2GoalMain` で確かめます。
</div>

**ヒント**：使うクラスの `import` を、ファイルの先頭に足します。`totalByMember` は、5節「実装の落とし穴：速くしたら、結果が変わった」の「並び順が変わる」に気をつけます。

### 演習3：N+1 問題を直す <span class="sec-core">★重点</span>

注文の一覧に、会員の名前を付けます。今は、注文1件ごとに SQL を送っています。

- **ファイル**：`src/main/java/com/example/algo/day10/OrderListService.java`
- **書き換える場所**：`toLines` メソッドの `// TODO: 演習3` の部分
- **テスト**：`src/test/java/com/example/algo/day10/OrderListServiceTest.java`

本物のデータベースの代わりに、`MemberTable` クラスを使います。中身は `Map` ですが、**SQL を送った回数** を数えています。

- `findById(会員 ID)`：1人を取り出す。いなければ `null`
- `findByIds(会員 ID の集まり)`：`IN` でまとめて取り出す。1回に渡せるのは1個以上1,000個（`MemberTable.MAX_IN`）までで、それ以外は例外になる。返ってくる順番は決まっておらず、いない会員は返ってこない

会員の表にいない会員（退会した会員）の名前は、今と同じように `（退会）` とします。会員 ID が m 種類なら、SQL の回数は、m ÷ 1,000 を切り上げた回数にします。

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day10.md` に書きます。
   - 注文が5,000件、会員が1,000人のとき、今のコードは SQL を何回送りますか。直すと何回になりますか
   - `findByIds` の結果は、注文の順には並んでいません。注文の順に名前を付けるには、どうしますか
2. `OrderListServiceTest` を実行します。7件のうち、`結果：` で始まる2件と `回数：注文が0件なら…` 以外の4件が赤になることを確かめます。
3. `toLines` を直します。7件すべて緑になれば完成です。

**ヒント**：リストの from 番目から to 番目の手前までは、`list.subList(from, to)` で取り出せます。最後のまとまりは1,000個より少ないことがあるので、`to` は `Math.min` で、リストの件数を超えないようにします。

### 演習4：直す前とあとを測る <span class="sec-adv" data-about="演習2で直した夜間処理の全体が、どれだけ速くなったかを測る">発展</span>

夜間処理の全体（`run`）の時間を、直す前の `SlowNightlyJob` と、演習2で直した `NightlyJob` で測ります。**演習2が終わってから** 実行します。

- **ファイル**：`src/main/java/com/example/algo/day10/Exercise4Main.java`
- **書き換える場所**：`main` メソッドの `// TODO: 演習4` の部分

**手順**

1. 実行する前に、直す前と直したあとの `run` 全体の計算量を見積もり（演習2で残したメソッドも入れて考えます）、件数を2倍にすると約何倍になるはずかを、`notes/day10.md` の「予想」に書きます。
2. `// TODO: 演習4` の部分に、直したあとの計測を書き足します。上にある「直す前」の書き方をまねし、件数は 8,000件から始めて、6段階（256,000件まで）にします。
3. `Exercise4Main` を実行して、`notes/day10.md` の「実測」に結果を書きます。
4. `notes/day10.md` に考察を書きます。予想と実測を比べ、直す前のコードで 256,000件を処理すると約何秒かかるはずかも、8,000件の時間から見積もります。

## 9. Day 10 の完了チェック

次の★の3つがそろえば、Day 10 は完了です。演習2・3は JUnit と講師が、演習1は講師が `notes/day10.md` を読んで確認します。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- ★ 演習1（講師が確認）：(a)〜(c) の **答えと計算**、(d)〜(g) の **計算量・直すかどうか・直し方**、(h)〜(j) の **答えと理由** が `notes/day10.md` に書いてある
- ★ 演習2（JUnit と講師が確認）：**`NightlyJobTest` の7件と `NightlyJobLoadTest` の1件が緑** で、`Exercise2GoalMain` の全体の時間が **10秒以内** に収まった。**計算量と20万件の時間の見積もり・直した順番** と、**結果の確かめ方・直す前の見積もりと直したあとの実測・残したメソッドの理由・見直す条件** の報告も書いてある
- ★ 演習3（JUnit で確認）：**`OrderListServiceTest` が7件すべて緑** になった。実装前の2つの問いにも答えてある
- 発展：演習1の (k) に答えた。演習4の予想・実測の結果・考察を `notes/day10.md` に書いた
</div>

- **演習2で、どのメソッドを直したか、いくつ直したかは、完了の判定に使いません。** 時間はパソコンによって違うので、解答例と違ってかまいません。結果が同じこと、全体が目標に収まったこと、残した理由を自分の測った時間で説明できていることを見ます。
- 時間のかかるメソッドを順に直しても、パソコンが遅くて10秒に収まらないときは、測った結果を講師に見せてください。

## 10. まとめ

{% include figure.html src="day10/summary.svg" alt="Day10のまとめ。1：手順。測って一番遅いところを選び、1回に1か所だけ直し、結果が同じか確かめる。目標の時間に収まったら終わる。2：原因と直し方。探すループは HashMap か HashSet、remove(0) は ArrayDeque、毎回の sort は1回だけの sort、文字列の += は StringBuilder。3：データベース。1件ごとの SQL は IN か JOIN でまとめる。1回の SQL が遅いなら EXPLAIN を見る。列を計算した条件は、列をそのまま残す形に直す。4：落とし穴。HashMap に替えると並び順が変わる。put に替えると、重なったときに最後が残る。使い回したエンティティは、書き換えが残る。直す前と結果を比べる。" caption="図10-5　Day 10 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

これで、10日間のカリキュラムは終わりです。業務でコードを書くときは、次の3つを思い出してください。

- **書くとき**：この件数が10倍になったら、どうなるかを考える
- **選ぶとき**：「[アルゴリズムとデータ構造とは](basics#business)」の「業務での選び方」を見返す
- **直すとき**：測ってから、1か所ずつ。結果が同じことを確かめる
