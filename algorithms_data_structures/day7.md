---
layout: default
title: "Day 7: ソートと Comparator"
---
# Day 7: ソートと Comparator

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 並べ替え（ソート）は、単純な方法だと O(n²)、半分に分けて並べてから合わせるマージソートだと O(n log n)。Java の標準の `sort` も O(n log n) なので、業務ではそれを使う
2. 並べる順番は、2つを比べる決まり `Comparator` で渡す。`comparing` で比べる項目を選び、同じときの次の項目を `thenComparing` で足し、逆の順にしたい項目だけに `reversed` を付ける
3. 比べ方をまちがえても、例外は出ず、順番だけがおかしくなることが多い。`TreeSet`・`TreeMap` では、比べた結果が 0 になる別の注文が「同じもの」とみなされ、消えてしまう
</div>

## この日のゴール

- 挿入ソートとマージソートの手順と計算量を説明できる
- 複数の項目・大きい順・`null` を含む並べ替えを、`Comparator` で書ける
- 引き算での比較や、`reversed()` がかかる範囲など、`Comparator` のまちがいに気づいて直せる
- 安定ソートとは何かを説明できる
- Java で並べるか、SQL の `ORDER BY` で並べるか、そもそも並べないかを選べる

**準備**：Day 6 までと同じ `algorithms-exercises` プロジェクトを使います。Day 7 の演習は `com.example.algo.day7` パッケージにあります。

## 1. 挿入ソート（正しい場所に、1件ずつ入れる）

**ソート** とは、データを決まった順番に並べ替えることです。小さい順を **昇順**（しょうじゅん）、大きい順を **降順**（こうじゅん）といいます。

トランプの手札を並べるとき、1枚ずつ取って、並んでいる手札の正しい場所に差し込む人が多いと思います。これと同じ方法が **挿入ソート**（そうにゅうソート）です。左側を「並んだ部分」として、次の1件を、正しい場所まで戻して入れます。

{% include figure.html src="day7/insertion.svg" alt="20、5、31、2、14 を小さい順に並べる。最初は、先頭の 20 だけが並んだ部分。5 を 20 の前に入れて 5、20。31 はそのままの場所で 5、20、31。2 を先頭に入れて 2、5、20、31。14 を 5 と 20 の間に入れて 2、5、14、20、31 になる。" caption="図7-1　挿入ソート：並んだ部分が、1件ずつ伸びていく" %}

```java
/** values を小さい順に並べ替える（渡された配列を書き換える） */
static void insertionSort(int[] values) {
    for (int i = 1; i < values.length; i++) {
        int current = values[i];              // 今から入れる1件
        int j = i;
        while (j > 0 && values[j - 1] > current) {
            values[j] = values[j - 1];        // current より大きいものを、1つ後ろへずらす
            j--;
        }
        values[j] = current;                  // 空いた場所に入れる
    }
}
```

### 計算量は O(n²)

一番手間がかかるのは、大きい順に並んでいるときです。どの1件も先頭まで戻すので、ずらす回数は 1 + 2 + … + (n − 1) = n(n − 1) ÷ 2 回になり、計算量は **O(n²)** です。ばらばらの順でも、平均するとその半分くらいずらすので、やはり O(n²) です。

反対に、**もう並んでいる** ときは、1件につき1回比べるだけで、ずらしません。このときは O(n) で終わります。件数が少ないときや、ほとんど並んでいるときには、速い方法です。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`values[j - 1] >= current` と書く**：数だけなら結果は同じだが、同じ値のものまで追い越すので、エンティティを並べたときに、同じ順位のものの順番が入れ替わる（6節「標準ライブラリのソートと、安定ソート」）
- **`j > 0` を書き忘れる、後ろに書く**：一番小さいものを先頭まで戻したときに、`values[-1]` を見て、例外になる
</div>

## 2. マージソート（半分に分けて並べ、合わせる）

件数が増えても速い方法の代表が、**マージソート** です。「マージ」は「合わせる」という意味で、次の2つを組み合わせます。

1. 半分に分けて、**それぞれを並べる**
2. 並んだ2つの列を、**順番を保って1つに合わせる**

1の「それぞれを並べる」にも、同じマージソートを使います。Day 5 で学んだ再帰です。分けていくと、いつか1件になります。1件なら、もう並んでいるので、そこで止まります。

{% include figure.html src="day7/merge-sort.svg" alt="20、5、31、2、14、9、40、23 を、4件ずつ、2件ずつ、1件ずつに分ける。1件になったら、2つずつ合わせる。5、20 と 2、31 と 9、14 と 23、40 になり、次に 2、5、20、31 と 9、14、23、40 になり、最後に 2、5、9、14、20、23、31、40 になる。" caption="図7-2　マージソート：1件になるまで分けてから、合わせていく" %}

```java
/** values を小さい順に並べた配列を返す */
static int[] mergeSort(int[] values) {
    if (values.length <= 1) {
        return values;                        // 0件か1件なら、もう並んでいる（終了条件）
    }
    int mid = values.length / 2;
    int[] left = mergeSort(Arrays.copyOfRange(values, 0, mid));                // 前半を並べる
    int[] right = mergeSort(Arrays.copyOfRange(values, mid, values.length));   // 後半を並べる
    return merge(left, right);                // 並んだ2つを合わせる
}
```

`Arrays.copyOfRange(values, from, to)` は、添字 `from` から `to` の手前までを写した、新しい配列を作ります。

### 並んだ2つを合わせる

2つの列は、どちらも小さい順に並んでいます。すると、残っている中で一番小さいものは、**どちらかの先頭** にあります。先頭どうしを比べて、小さいほうを取り出すことを繰り返せば、全部が並びます。

{% include figure.html src="day7/merge.svg" alt="並んだ left は 2、5、20、31、並んだ right は 9、14、23、40。2、5、9 はもう merged に入れた。残りの先頭は left の 20 と right の 14。14 のほうが小さいので、次に merged へ入れるのは 14。" caption="図7-3　先頭どうしを比べて、小さいほうから入れていく" %}

```java
/** 小さい順に並んだ left と right を合わせて、全体が小さい順に並んだ配列を返す */
static int[] merge(int[] left, int[] right) {
    int[] merged = new int[left.length + right.length];
    int i = 0;    // left の、まだ入れていない先頭
    int j = 0;    // right の、まだ入れていない先頭
    while (i < left.length && j < right.length) {    // どちらにも残っているあいだ
        if (left[i] <= right[j]) {
            merged[i + j] = left[i];                 // 同じなら、left を先に入れる
            i++;
        } else {
            merged[i + j] = right[j];
            j++;
        }
    }
    while (i < left.length) {                        // left だけが残ったら、全部入れる
        merged[i + j] = left[i];
        i++;
    }
    while (j < right.length) {                       // right だけが残ったら、全部入れる
        merged[i + j] = right[j];
        j++;
    }
    return merged;
}
```

`i + j` は、これまでに入れた件数なので、次に入れる場所の添字になります。

### 計算量は O(n log n)

図7-2 を、段ごとに見ます。

- **1段の手間は O(n)**：どの段でも、全部で n 件を、1件ずつ写したり、合わせたりします。
- **段の数は約 log₂n**：半分に分けることを繰り返すので、8件なら3段、100万件でも約20段です。

掛け合わせて、**O(n log n)** です。どんな順番のデータでも、分け方は同じなので、一番遅い場合でも O(n log n) です。

| 件数 | 挿入ソートでずらす回数（一番多いとき） | マージソートで比べる回数（多くても、およそ） |
|---|---|---|
| 1,000 | 約50万回 | 約1万回 |
| 100,000 | 約50億回 | 約170万回 |
| 1,000,000 | 約5,000億回 | 約2,000万回 |

その代わり、合わせるための配列が別に要るので、使うメモリも O(n) 増えます。再帰の深さは約 log₂n なので、100万件でも20段ほどで、Day 5 で見た `StackOverflowError` の心配はありません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **残りを入れ忘れる**：片方が先になくなったら、もう片方の残りを全部入れる。忘れると、件数が減ったり、配列の後ろが 0 のままになったりする
- **`List` の先頭を `remove(0)` で取り出しながら合わせる**：`ArrayList` の `remove(0)` は、後ろを全部ずらすので O(n)（Day 2）。合わせるだけで O(n²) になってしまう。添字 `i`・`j` を進める
</div>

## 3. Comparator で並べる決まりを書く <span class="sec-core">★重点</span>

業務で、ソートそのものを自分で書くことは、ほとんどありません。標準の `sort` に、**並べる決まり** だけを渡します。

[Day 1 のトピック「エンティティを入れるときの落とし穴」](day1#entity-pitfalls)の `OrderEntity`（注文1件を表すクラス）が4件入った `ArrayList`、`orders` で考えます。

| 注文番号 | 会員 ID | 金額 |
|---|---|---|
| A001 | M-00002 | 3000 |
| A002 | M-00001 | 1000 |
| A003 | M-00001 | 3000 |
| A004 | M-00002 | 5000 |

`sort` は、渡したリストの順番を書き換えます。この節のどの例も、上の表の順に入れ直したリストから始めるものとします。

### 2つを比べて、負・0・正を返す

数なら、大小は決まっています。でも注文は、金額の順にも、会員 ID の順にも並べられます。どの順かを伝えるのが **`Comparator`**（コンパレーター。「比べるもの」という意味）です。2つを受け取って `int` を返す、`compare` メソッドを持っています。

| `compare(a, b)` が返す値 | 意味 |
|---|---|
| 負の数 | `a` が先 |
| 0 | 同じ順位 |
| 正の数 | `b` が先 |

```java
// 金額の小さい順
orders.sort((a, b) -> Integer.compare(a.getAmount(), b.getAmount()));
```

`(a, b) -> …` は、`compare` の中身だけを書くラムダ式です。`Integer.compare(x, y)` は、`x` が小さければ負の数、同じなら 0、大きければ正の数を返します。`sort` は、2つを比べるたびにこの決まりを呼び、その結果だけを頼りに並べます。

### `comparing` と `thenComparing` で組み立てる

同じことは、**どの項目で比べるか** だけを渡して書けます。こちらのほうが短く、まちがいも少ないので、ふだんはこの書き方を使います。

```java
// 金額の小さい順
orders.sort(Comparator.comparingInt(OrderEntity::getAmount));

// 会員 ID の小さい順。同じ会員の中は、注文番号の小さい順
orders.sort(Comparator.comparing(OrderEntity::getMemberId)
        .thenComparing(OrderEntity::getOrderId));
```

`OrderEntity::getAmount` は、「`getAmount` を呼んで取り出した値」を表す書き方（メソッド参照）です。

| 書き方 | 意味 |
|---|---|
| `Comparator.comparing(項目)` | その項目の小さい順。文字列・日付など、`compareTo` を持つもの |
| `Comparator.comparingInt(項目)` | その項目（`int`）の小さい順。`comparingLong`・`comparingDouble` もある |
| `.thenComparing(項目)` | そこまでの結果が 0（同じ順位）のときだけ、次の項目で比べる |
| `.reversed()` | そこまでの決まりを、**全部** 逆にする |

`compareTo` は、`String`・`LocalDate`・`Integer` などが持っている、自分と相手を比べるメソッドです。この順番を、その型の **自然順序** といいます。

### 大きい順にする

金額の大きい順なら、`reversed()` を付けます。

```java
// 金額の大きい順。同じ金額なら、注文番号の小さい順
orders.sort(Comparator.comparingInt(OrderEntity::getAmount).reversed()
        .thenComparing(OrderEntity::getOrderId));
// A004（5000）→ A001（3000）→ A003（3000）→ A002（1000）
```

2つ目の項目だけを大きい順にしたいときは、**その項目の `Comparator` を作って逆にしてから**、`thenComparing` に渡します。

```java
// 会員 ID の小さい順。同じ会員の中は、金額の大きい順
orders.sort(Comparator.comparing(OrderEntity::getMemberId)
        .thenComparing(Comparator.comparingInt(OrderEntity::getAmount).reversed()));
// A003（M-00001、3000）→ A002（M-00001、1000）→ A004（M-00002、5000）→ A001（M-00002、3000）
```

### `null` があるとき

比べる項目が `null` だと、`NullPointerException` になります。会員登録をしていない人の注文は、会員 ID が `null`、という場合などです。`null` を先頭と最後のどちらに置くかを、はっきり書きます。

```java
// 会員 ID の小さい順。会員 ID が null の注文は最後
orders.sort(Comparator.comparing(OrderEntity::getMemberId,
        Comparator.nullsLast(Comparator.naturalOrder())));
```

`comparing` の2つ目の引数は、**取り出した値どうしの比べ方** です。`Comparator.naturalOrder()` は自然順序、`Comparator.nullsLast(…)` は「`null` は最後、それ以外は中の比べ方で」という決まりです。先頭に置くなら `nullsFirst` を使います。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
並べる決まりの最後には、**注文番号のような、重ならない項目** を入れておくと安全です。違う注文の結果が 0 にならないので、いつ並べても同じ順番になります。`TreeSet`・`TreeMap` では、これがないと注文が消えます（トピック「エンティティを入れるときの落とし穴」）。
</div>

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`Comparator.nullsLast(Comparator.comparing(OrderEntity::getMemberId))` と書く**：これは、**注文そのもの** が `null` のときの決まり。会員 ID が `null` なら、やはり例外になる。`nullsLast` は、`comparing` の2つ目の引数に書く
- **`nullsLast` を付けたあとで `reversed()` する**：`null` の場所も逆になり、先頭に来る。大きい順で `null` を最後にするなら、`Comparator.nullsLast(Comparator.reverseOrder())` を使う（`reverseOrder()` は、自然順序の逆）
- **`Comparator.comparing(o -> o.getAmount()).reversed()` がコンパイルエラーになる**：後ろに `.reversed()` などを続けると、`o` の型を Java が決められない。`OrderEntity::getAmount` と書けば通る
</div>

## 4. 実装の落とし穴：比べ方をまちがえても、例外が出ないことが多い

### 引き算で比べる

「負・0・正を返せばよい」ので、引き算で書いたコードをよく見かけます。

```java
// まちがい：差が int に入りきらないと、正と負が逆になる
results.sort((a, b) -> a.getProfit() - b.getProfit());
```

`int` に入るのは、約 −21億から約 21億までです。損益が 18億円の支店と −9億円の支店を比べると、差は 27億で、入りきりません。

```java
System.out.println(1_800_000_000 - (-900_000_000));                  // -1594967296（負の数になる）
System.out.println(Integer.compare(1_800_000_000, -900_000_000));    // 1（正しい）
```

黒字の支店のほうが小さいことになり、順番が逆になります。**差が21億を超えないあいだは正しく動く** ので、テストでは気づきにくいまちがいです。`comparingInt` か `Integer.compare` を使えば、起きません。

### `reversed()` がかかる範囲

`reversed()` は、**それより前に書いた決まりを、全部** 逆にします。「会員 ID の小さい順。同じ会員の中は、金額の大きい順」のつもりで、最後に付けると、次のようになります。

```java
// まちがい：会員 ID まで、大きい順になる
orders.sort(Comparator.comparing(OrderEntity::getMemberId)
        .thenComparingInt(OrderEntity::getAmount)
        .reversed());
```

{% include figure.html src="day7/reversed.svg" alt="ほしいのは、会員 ID の小さい順で、同じ会員の中は金額の大きい順。正しい書き方は、金額の比べ方だけに reversed() を付ける。結果は A003、A002、A004、A001 で、会員 M-00001 が先、その中は 3000、1000 の順。まちがった書き方は、最後に reversed() を付ける。会員 ID まで逆になり、A004、A001、A003、A002 で、会員 M-00002 が先になる。" caption="図7-4　reversed() は、それより前の決まり全部にかかる" %}

会員が1人だけのテストデータでは、どちらも同じ結果になります。**1つ目の項目が違うデータと、同じデータの両方** で確かめます。

### つじつまの合わない比べ方

`Comparator` には、守らなければならない約束があります。

- `a` が `b` より先なら、`b` は `a` より後（`compare(a, b)` と `compare(b, a)` の正負が逆になる）
- `a` が `b` より先、`b` が `c` より先なら、`a` は `c` より先
- `a` と `b` が同じ順位なら、ほかのどれと比べても、`a` と `b` は同じ結果になる

よくあるのは、**0 を返さない** 書き方です。

```java
// まちがい：同じ金額のとき、どちらから比べても -1（自分が先）になる
orders.sort((a, b) -> a.getAmount() > b.getAmount() ? 1 : -1);
```

標準の `sort` は、並べている途中でつじつまが合わないことに気づくと、次の例外を出します。

```
java.lang.IllegalArgumentException: Comparison method violates its general contract!
```

「比べるメソッドが、約束を破っている」という意味です。ただし、**いつも気づいてくれるわけではありません**。上の比べ方で、同じ値が多いデータを100通り並べてみると、10件と31件では1回も例外にならず、100件では24通り、1,000件では100通り全部で例外になりました（Java 21 で試した例）。件数の少ないテストは通り、本番のデータで初めて例外になる、ということが起きます。

この例外が出たら、疑うのは `sort` ではなく、渡した `Comparator` です。引き算、0 を返さない書き方、`null` を「何とでも同じ」とみなす書き方がないかを調べます。

### 元のリストが書き換わる

`list.sort(…)` と `Collections.sort(list)` は、新しいリストを作らずに、**渡したリストそのもの** を並べ替えます。ほかの処理が同じリストを使っていると、そちらの順番まで変わります。元の順番を残したいときは、写してから並べます。

```java
List<OrderEntity> sorted = new ArrayList<>(orders);    // リストを写す（中の注文は、同じもの）
sorted.sort(Comparator.comparingInt(OrderEntity::getAmount));
```

`List.of(…)` や、ストリームの `toList()` で作ったリストは書き換えられないので、`sort` を呼ぶと `UnsupportedOperationException` になります。このときも、写してから並べます。

### 文字列の順は、人が思う順とはかぎらない

`String` の自然順序は、文字の番号の順です。`["田中", "佐藤", "青木", "10", "9", "b", "B", "a"]` を並べると、`[10, 9, B, a, b, 佐藤, 田中, 青木]` になります。

- **数字の文字列**：`"10"` が `"9"` より前になる。数の順にしたいなら、数に直して比べるか、`"009"` のように桁をそろえておく
- **漢字の名前**：五十音順にはならない。ふりがなの項目を持っておき、それで並べる

## 5. 計算時間を測る

ばらばらの順の注文 n 件を、金額の小さい順に並べる時間を測ります。

いつもどおり、**先にコードから見積もり** ます。

挿入ソートは、ばらばらの順なら **O(n²)** です。件数を2倍にすると、約4倍のはずです。

挿入ソートで測った例です（時間はパソコンによって違います）。

```
== 挿入ソートで n 件を並べる ==
n =     1,000   時間 =      0.34 ms   前の件数との比 =
n =     2,000   時間 =      1.48 ms   前の件数との比 = ×4.4
n =     4,000   時間 =      5.58 ms   前の件数との比 = ×3.8
n =     8,000   時間 =     22.77 ms   前の件数との比 = ×4.1
比の中央値 = ×4.1（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

件数を2倍にするごとに約4倍になっていて、見積もりと合っています。マージソートは、演習4で自分で見積もって、測ります。

### 並べる前に、並べる必要があるかを考える

並べ替えは O(n log n) で、1回なら、10万件でもそれほど困りません。困るのは、**並べなくてよいところで並べている** ときと、**何度も並べている** ときです。

| ほしいもの | 方法 | 計算量（n 件） |
|---|---|---|
| 金額が一番大きい1件 | `Collections.max(orders, 比べ方)` | O(n) |
| 金額の順の一覧 | 1回だけ `sort` | O(n log n) |
| 足しながら、いつも一番小さいものを取り出す | `PriorityQueue`（Day 8） | 1回 O(log n) |
| データベースにあるデータの、順番どおりの一覧 | SQL の `ORDER BY` | — |

データがデータベースにあるなら、**SQL の `ORDER BY` で並べて取ってくる** のが基本です。特に、「新しい順に20件」のように一部だけがほしいときは、データベースの中で並べて20件に絞れば、Java に送られるのは20件で済みます。全件を Java に取ってきて並べると、使わない分まで送ることになります。

Java で並べるのは、次のようなときです。

- もう画面に出している一覧を、別の項目で並べ直す
- データベースと、ほかのシステムやファイルから取ってきたデータを、混ぜて並べる
- Java で計算した値（割引後の金額など）の順に並べる

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **一番大きい1件のために、全件を並べる**：`sort` してから `get(0)` で取ると O(n log n)。`Collections.max` なら O(n) で、元のリストの順番も変わらない。リストが0件だと例外になるので、先に確かめる
- **ループの中で、毎回写して並べる**：会員 m 人のそれぞれについて、ばらばらの順の注文 n 件を新しいリストに写して並べると、O(m × n log n)。並べた結果は毎回同じなので、ループの前に1回だけ並べる
- **`ORDER BY` の項目が重なるのに、ページに分けて取る**：「金額の順に21件目から20件」のように分けて取るとき、同じ金額の注文の順番は決まっていない。1ページ目と2ページ目に同じ注文が出たり、どちらにも出なかったりする。`ORDER BY amount DESC, order_id` のように、最後に重ならない項目を足す
</div>

## 6. 標準ライブラリのソートと、安定ソート

### 標準のソート

| 並べるもの | 書き方 | 元のデータ |
|---|---|---|
| リスト | `list.sort(比べ方)` | 書き換わる |
| リスト（自然順序） | `Collections.sort(list)` | 書き換わる |
| 配列 | `Arrays.sort(array)`・`Arrays.sort(array, 比べ方)` | 書き換わる |
| ストリーム | `stream.sorted(比べ方)` | 書き換わらない |

リストやオブジェクトの配列の `sort` は、マージソートを改良したもので、一番遅い場合でも O(n log n) です。もう並んでいる部分を見つけて利用し、短い部分は挿入ソートで並べます。全部が並んでいるデータなら、O(n) で終わります。

`int[]` のような数の配列には、別の方法が使われています。`Arrays.sort(int[])` には `Comparator` を渡せないので、大きい順にしたいときは、並べてから後ろから読むか、`List<Integer>` にして並べます。

### 安定ソート

**安定ソート** とは、**同じ順位のものが、元の順番のまま残る** ソートです。リストとオブジェクトの配列の `sort` は、安定ソートです。

注文番号の順に並んだリストを、会員 ID だけで並べ直してみます。

{% include figure.html src="day7/stable.svg" alt="注文番号の順に並んだ A001（M-00002）、A002（M-00001）、A003（M-00001）、A004（M-00002）を、会員 ID だけで並べる。結果は A002、A003、A001、A004。同じ会員の中では、A002 が A003 より前、A001 が A004 より前という、元の順番が残る。" caption="図7-5　安定ソート：同じ会員の中は、元の順番のまま" %}

会員 ID しか比べていないのに、同じ会員の中は、注文番号の順のままです。画面の一覧で、「日付」の見出しを押してから「会員」の見出しを押すと、同じ会員の中は日付の順に見える、という動きは、安定ソートのおかげです。

2節の `merge` で、同じなら `left` を先に入れたのは、このためです。`left` は元の順番で前にあったほうなので、先に入れれば、順番が入れ替わりません。`left[i] < right[j]` と書くと、同じ値のときに `right` が先になり、安定ではなくなります。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **並べる順番を、元の順番まかせにする**：安定ソートが守るのは、`sort` に渡したときの順番。`HashMap` から取り出したリストや、`ORDER BY` のない SQL の結果は、渡す前の順番が決まっていない（Day 4）。順番に意味があるなら、`thenComparing` で書く
- **大きい順にするために、並べてから `Collections.reverse` する**：同じ順位のものの順番まで逆になる。3節の4件を金額の順に並べて逆にすると、同じ 3000円の A001 と A003 が、A003、A001 の順になる。`reversed()` を付けた `Comparator` で並べれば、A001、A003 のまま
- **`stream.sorted()` で、元のリストも並んだと思う**：新しい結果ができるだけで、元のリストは変わらない。結果を変数に入れて使う
</div>

## トピック：エンティティを入れるときの落とし穴 <span class="sec-core">★重点</span> {#entity-pitfalls}

`Comparator` は、`sort` のほかに、**いつも順番どおりに並んでいる入れ物** にも使います。`TreeSet`（重なりのない集まり）と、`TreeMap`（キーの順に並ぶ `Map`）です。しくみは Day 8 で学びますが、エンティティを入れると、Day 7 のまちがいが、もっと困った形で出てきます。

3節「Comparator で並べる決まりを書く」と同じ4件の注文を、金額の順に並べておきたいので、`TreeSet` に入れました。

```java
OrderEntity a001 = new OrderEntity("A001", "M-00002", 3000);
OrderEntity a002 = new OrderEntity("A002", "M-00001", 1000);
OrderEntity a003 = new OrderEntity("A003", "M-00001", 3000);
OrderEntity a004 = new OrderEntity("A004", "M-00002", 5000);
List<OrderEntity> orders = List.of(a001, a002, a003, a004);

// まちがい：金額だけで比べている
Set<OrderEntity> byAmount = new TreeSet<>(Comparator.comparingInt(OrderEntity::getAmount));
byAmount.addAll(orders);                // A001 から順に入れる

System.out.println(orders.size());      // 4
System.out.println(byAmount.size());    // 3（A003 がない）
```

例外は出ず、注文が1件、黙って消えました。

{% include figure.html src="day7/treeset-lost.svg" alt="注文 A001（3000円）、A002（1000円）、A003（3000円）、A004（5000円）を、金額だけで比べる TreeSet に入れる。A003 は、先に入っている A001 と比べた結果が 0 なので、同じものとみなされて入らない。TreeSet の中は A002、A001、A004 の3件になる。金額が同じなら注文番号で比べるようにすると、A002、A001、A003、A004 の4件が全部入る。" caption="比べた結果が 0 なら「同じもの」とみなされ、あとから入れたほうが消える" %}

`HashSet` は、`hashCode` と `equals` で「同じか」を決めました（Day 4）。**`TreeSet` と `TreeMap` は、`equals` を使いません**。比べた結果が 0 なら、同じものとみなします。

| | 比べた結果が 0 のとき |
|---|---|
| `list.sort` | 同じ順位として、どちらも残る |
| `TreeSet` の `add` | もう入っているとみなして、入れない（`false` を返す） |
| `TreeSet` の `contains` | 金額が同じだけの、別の注文でも `true` になる |
| `TreeMap` の `put` | 同じキーとみなして、**値だけ** を上書きする |

避けるには、次のどちらかにします。

- **最後に、重ならない ID でも比べる**：違う注文の結果が 0 にならない

  ```java
  Set<OrderEntity> byAmount = new TreeSet<>(
          Comparator.comparingInt(OrderEntity::getAmount)
                  .thenComparing(OrderEntity::getOrderId));
  byAmount.addAll(orders);
  System.out.println(byAmount.size());    // 4
  ```

- **`List` に入れて、並べる**：全部入れ終わってから順番に見るだけなら、`ArrayList` に入れて1回 `sort` すれば済む。同じ順位のものも消えない

`TreeMap` で「注文番号から注文を引く」なら、注文ではなく、注文番号（`String`）をキーにします。文字列の順に並び、`Comparator` も要りません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`sort` で正しく動いた `Comparator` を、そのまま `TreeSet` に使う**：`sort` では、金額だけで比べても注文は消えない。同じ `Comparator` でも、使う場所によって、0 の意味が変わる
- **テストの金額が、全部違う**：同じ金額の注文がなければ、1件も消えない。**比べる項目が同じで、ID が違う2件** を、必ずテストに入れる
- **入れたあとで、金額を書き換える**：`TreeSet`・`TreeMap` の中の場所は、入れたときの金額で決まっている。書き換えても場所は変わらないので、見つからなくなる。[Day 6 のトピック](day6#entity-pitfalls)（並べたあとで金額を書き換える）と同じ。一度取り出してから書き換え、入れ直す
</div>

<div class="callout" markdown="1">
**もっと知りたい人へ**：「同じとは何か」を、`==`・`equals` から詳しく見る話は、別の教材「[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)」の [Day 2](https://kj-saito-com.github.io/object_memory/day2) で扱います。
</div>

## 7. 他の言語では

どの言語にも、安定ソートが用意されています。違うのは、比べ方の渡し方です。計算量は、Java のリストの `sort` と、Python の標準的な処理系（CPython）の `sort` が、一番遅い場合で O(n log n) です。JavaScript は、安定であることは言語の仕様で決まっていますが、計算量は決まっておらず、ブラウザなどの実行環境によります。

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 元のリストを並べ替える | `list.sort(比べ方)` | `array.sort(比べ方)` | `a_list.sort(key=…)` |
| 並べた新しいリストを作る | 写してから `sort` | `array.toSorted(比べ方)` | `sorted(a_list, key=…)` |
| 金額の小さい順 | `comparingInt(OrderEntity::getAmount)` | `(a, b) => a.amount - b.amount` | `key=lambda o: o.amount` |
| 金額の大きい順 | `.reversed()` を付ける | `(a, b) => b.amount - a.amount` | `key=…, reverse=True` |
| 会員 ID → 金額の大きい順 | `thenComparing` でつなぐ | 1つ目の結果が 0 なら、2つ目を返す | `key=lambda o: (o.member_id, -o.amount)` |

Python は、2つを比べる決まりではなく、**比べるときに使う値（キー）** を1件ずつ作って渡します。複数の項目は、`( , )` でまとめたタプルにすると、左から順に比べてくれます。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `sort()` は、何も渡さないと、数も文字列に直して並べます。`[10, 9, 1].sort()` は `[1, 10, 9]` です。JavaScript の数は小数も表せる形で、Java の `int` のようには桁あふれしないので、ふつうの数なら `a - b` と引き算で書けます
- JavaScript の `sort((a, b) => a > b)` は、まちがいです。`true`・`false` は 1・0 として扱われ、負の数を返せないので、正しく並びません
- Python の `a_list.sort()` は `None` を返します。`result = a_list.sort()` と書くと、`result` には何も入りません。新しいリストがほしいなら `sorted(a_list)` を使います
- Python では、`None` と数を比べると `TypeError` になります。`key=lambda o: (o.ship_date is None, o.ship_date or date.max)` のように、`None` かどうかを先に比べます
</div>

## 8. 演習

演習は4つです。演習2が<span class="sec-core">★重点</span>（短縮して実施するときもやる）です。答えや計測の結果は、記録ファイル `notes/day7.md` に書きます。

### 演習1：並べ替えの動きを追い、方法を選ぶ

**1-1**：次の2つの列を、2節の `merge` で合わせます。`notes/day7.md` の表に、1回ごとに **比べた2つの値** と、**どちらを入れたか** を書きます。最後に、比べた回数も書きます。

```java
int[] left = {3, 8, 20};
int[] right = {5, 8, 11, 30};
```

**1-2**：次の5件の注文を、この順に入れた `ArrayList` を、(a)〜(c) の `Comparator` でそれぞれ並べます（毎回、この順番から始めます）。並んだあとの **注文番号の順** を、`notes/day7.md` に書きます。

| 注文番号 | 会員 ID | 金額 |
|---|---|---|
| B001 | M-00003 | 2000 |
| B002 | M-00001 | 800 |
| B003 | M-00003 | 4500 |
| B004 | M-00001 | 2000 |
| B005 | M-00002 | 800 |

```java
// (a)
Comparator.comparingInt(OrderEntity::getAmount)

// (b)
Comparator.comparing(OrderEntity::getMemberId)
        .thenComparing(Comparator.comparingInt(OrderEntity::getAmount).reversed())

// (c)
Comparator.comparing(OrderEntity::getMemberId)
        .thenComparingInt(OrderEntity::getAmount)
        .reversed()
```

**1-3**：次の (d)〜(f) の計算量を、O 記法で答えてください。`notes/day7.md` に、**計算量と、その理由** を書きます。標準の `sort` は、一番遅い場合の O(n log n) で考えます。2つを比べる手間は O(1) とします。

```java
// (d)  orders は ArrayList<OrderEntity>（n 件。1件以上）
orders.sort(Comparator.comparingInt(OrderEntity::getAmount));
OrderEntity max = orders.get(orders.size() - 1);

// (e)  memberIds は ArrayList<String>（m 件）、orders は (d) と同じ
for (String memberId : memberIds) {
    List<OrderEntity> sorted = new ArrayList<>(orders);
    sorted.sort(Comparator.comparingInt(OrderEntity::getAmount).reversed());
    for (OrderEntity order : sorted) {
        if (memberId.equals(order.getMemberId())) {
            System.out.println(memberId + " の一番大きい注文：" + order.getOrderId());
            break;
        }
    }
}

// (f)  values は、もう小さい順に並んでいる int[]（n 件）。insertionSort は1節のもの
insertionSort(values);
```

**1-4**：次の (g)〜(i) では、**SQL の `ORDER BY` で並べる・Java の `sort` で並べる・並べない** のどれを選びますか。`notes/day7.md` に、選んだものと理由を書きます。

- (g) データベースにある100万件の注文を、新しい順に20件ずつ、画面に出す
- (h) データベースの注文500件と、取引先から届いた CSV ファイルの注文300件を、1つの一覧にして、注文日の順に出す
- (i) Java のリストにある1万件の注文から、金額が一番大きい1件を、1回だけ取り出す

### 演習2：注文を、決まった順に並べる <span class="sec-core">★重点</span>

発送する注文の一覧を、画面で選んだ順に並べます。注文は `DeliveryOrder`（注文番号 `orderNo`・金額 `amount`・発送予定日 `shipDate`）です。**発送予定日は、決まっていなければ `null`** です。

| メソッド | 並べる順 |
|---|---|
| `sortByAmountDesc` | 金額の大きい順。同じなら、注文番号の小さい順 |
| `sortByShipDate` | 発送予定日の早い順。未定（`null`）は最後。同じ日どうし、未定どうしは、注文番号の小さい順 |

- **ファイル**：`src/main/java/com/example/algo/day7/OrderSorter.java`
- **書き換える場所**：2つの `// TODO: 演習2` の部分
- **テスト**：`src/test/java/com/example/algo/day7/OrderSorterTest.java`

どちらのメソッドも、並べた新しいリストを返し、渡されたリストは書き換えません。リストと、その中の注文に `null` は渡されず、注文番号は重ならないものとします。

`DeliveryOrder` はレコードなので、項目を取り出すメソッドは `getAmount()` ではなく `amount()` です。メソッド参照は `DeliveryOrder::amount` と書きます。

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day7.md` に書きます。
   - 「金額の大きい順。同じなら、注文番号の小さい順」を作るとき、`reversed()` は、`thenComparing` の前と後のどちらに書きますか。それはなぜですか
   - 発送予定日が `null` の注文があるとき、`Comparator.comparing(DeliveryOrder::shipDate)` だけで並べると、何が起きますか
2. `OrderSorterTest` を実行します。7件のうち、名前が `金額：` と `発送予定日：` で始まる5件が赤になることを確かめます。
3. `sortByAmountDesc` を書き、もう一度実行します。`金額：` の2件が緑になります。`Comparator` を使うには、ファイルの先頭に `import java.util.Comparator;` を足します。
4. `sortByShipDate` を書きます。7件すべて緑になれば完成です。

### 演習3：並べる決まりの、まちがいを直す

支店ごとの損益を、報告書に載せる順に並べます。**地域コードの小さい順、同じ地域の中は損益の大きい順、損益も同じなら支店コードの小さい順** です。この `Comparator` に、**まちがいが2つ** あります。

- **ファイル**：`src/main/java/com/example/algo/day7/BranchRanking.java`
- **書き換える場所**：`REPORT_ORDER`（`// TODO: 演習3`）
- **テスト**：`src/test/java/com/example/algo/day7/BranchRankingTest.java`

リストと、その中の支店に `null` は渡されず、支店コードは重ならないものとします。

**手順**

1. **テストを実行する前に**、次の4つの支店を、上の決まりどおりに並べるとどうなるかを考え、支店コードの順を `notes/day7.md` に書きます。

   | 地域コード | 支店コード | 損益（円） |
   |---|---|---|
   | R2 | B-03 | 9,000,000 |
   | R1 | B-01 | 1,000,000 |
   | R2 | B-02 | 4,000,000 |
   | R1 | B-04 | 3,000,000 |

2. `BranchRankingTest` を実行します。5件のうち、`地域が違えば…` と `15億円の黒字と…` の2件が赤になることを確かめます。`地域が違えば…` は、上の4つの支店を並べるテストです。
3. **書き換える前に**、赤になった2件の失敗メッセージで、期待した順（`expected`）と実際の順（`but was`）を比べます。どこが違うかと、コードのどこが原因だと思うかを、`notes/day7.md` に書きます。手が止まったら、手順の下のヒントを開きます。
4. `地域が違えば…` が赤になる原因を直し、もう一度実行します。このテストが緑になります。
5. `15億円の黒字と…` がまだ赤なら、その原因を直します。4 で直したときに、一緒に直っていることもあります。
6. 5件すべて緑になれば完成です。`notes/day7.md` に、2つのまちがいが何だったかと、**同じ地域の支店だけのテスト（`同じ地域の中は…`）では、なぜ気づけなかったか** を書きます。

<details markdown="1">
<summary>ヒント（手が止まったら開く）：原因を探すための2つの問い</summary>

答えを記録に書く必要はありません。

- 今のコードの `.reversed()` は、どの項目の順番を逆にしていますか
- 損益が 1,500,000,000円の支店と、-1,000,000,000円の支店を、今のコードの引き算で比べると、結果は正・負のどちらになりますか。それはなぜですか

</details>

### 演習4：マージソートを完成させて、時間を測る

2節の `mergeSort` を、注文のリストと `Comparator` で使えるようにしたものが `MergeSorter` です。半分に分ける `sort` はできています。並んだ2つのリストを合わせる `merge` を書きます。

- **ファイル**：`src/main/java/com/example/algo/day7/MergeSorter.java` と `Exercise4Main.java`
- **書き換える場所**：`merge` メソッドと、`Exercise4Main` の `main` メソッドの、`// TODO: 演習4` の部分
- **テスト**：`src/test/java/com/example/algo/day7/MergeSorterTest.java`

`merge` に渡される `left` と `right` は、それぞれ `comparator` の順に並んでいて、`get(i)` は O(1) です。どちらも書き換えてはいけません（テストでは、書き換えられないリストを渡すので、`remove` を呼ぶと `UnsupportedOperationException` になります）。同じ順位のときは、`left` の注文を先にします。片方が0件のときも、もう片方をそのまま返さずに、新しいリストを返します。

**手順**

1. `MergeSorterTest` を実行します。10件のうち、`merge：片方が0件なら…` と `sort：0件・1件なら…` 以外の8件が赤になることを確かめます。
2. `merge` を書き換えます。標準の `sort` は使わずに、自分で書きます。2節の `merge` の配列をリストに、`left[i] <= right[j]` を `comparator.compare(…) <= 0` に変えた形です。
3. もう一度 `MergeSorterTest` を実行し、10件すべて緑になることを確かめます。
4. 時間を測る前に、件数を2倍にすると時間が何倍になるはずかを、コードから見積もって、`notes/day7.md` の「予想」に書きます。
5. `Exercise4Main` の `// TODO: 演習4` の部分に、マージソートの計測を書き足します。件数は 8,000件から始めて、6段階（256,000件まで）です。上にある挿入ソートの計測の書き方をまねします。
6. `Exercise4Main` を実行して、`notes/day7.md` の「実測」に結果を書きます。
7. 予想と実測を比べた考察を、`notes/day7.md` に書きます。

## 9. Day 7 の完了チェック

Day 7 は通常 Day です。全部をやるときは、次の4つがそろえば完了です。演習2・3と、演習4のマージソートは JUnit で、演習1と、演習4の計測は講師が `notes/day7.md` を読んで確認します。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1（講師が確認）：**合わせる動きを追った表**、(a)〜(c) の **注文番号の順**、(d)〜(f) の **計算量と、その理由**、(g)〜(i) の **選んだ方法と、その理由** が `notes/day7.md` に書いてある
- ★ 演習2（JUnit で確認）：**`OrderSorterTest` が7件すべて緑** になった。実装前の2つの問いにも答えてある
- 演習3（JUnit で確認）：**`BranchRankingTest` が5件すべて緑** になった。テストの前に考えた順番、テスト結果との違いから考えた原因、2つのまちがいが何だったか、なぜ気づけなかったかも書いてある
- 演習4（JUnit と講師が確認）：**`MergeSorterTest` が10件すべて緑** になった。**コードからの予想・実測の結果・両者を比べた考察** が `notes/day7.md` に書いてある
</div>

- **短縮して実施するときは、「この日の要点」と、★の付いた3節「Comparator で並べる決まりを書く」・トピック「エンティティを入れるときの落とし穴」を読み、演習2をやります。** JUnit で確かめる完了条件は、`OrderSorterTest` が全件通ることです。
- 演習4は、倍率が目安からずれても、結果を記録し、コードの処理回数と結びつけて説明できていれば完了です。

## 10. まとめ

{% include figure.html src="day7/summary.svg" alt="Day7のまとめ。1：ソートの計算量。挿入ソートは O(n²)、マージソートは O(n log n)。業務では標準の sort を使う。2：Comparator。comparing で比べる項目を選び、thenComparing で同じときの次の項目、reversed で逆の順にする。3：落とし穴。引き算で比べると桁があふれるので Integer.compare を使う。最後の reversed は全体が逆になるので、逆にする項目だけに付ける。null があると例外になるので nullsLast を使う。4：比べた結果が 0 のとき。sort では元の順番のまま、TreeSet では入らない、TreeMap では値が上書きされる。最後に ID でも比べる。" caption="図7-6　Day 7 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 8 では、データを足したり消したりしても順番が保たれる「二分探索木」と「ヒープ」を学びます。`TreeMap`・`PriorityQueue` や、データベースのインデックス（B-tree）のしくみにつながります。
