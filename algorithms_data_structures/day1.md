---
layout: default
title: "Day 1: 計算量：件数が増えると何倍遅くなるか"
---
# Day 1: 計算量：件数が増えると何倍遅くなるか

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 処理の速さは「件数が2倍になったら、時間は何倍になるか」で考える。これを計算量（O 記法）で表す
2. ループの中の `contains`・`remove(0)`・文字列の `+=` は、それ自体が隠れたループ。外側のループの回数と掛け算になる（O(m × n)）
3. 計算量はまずコードから見積もり、件数を2倍ずつ増やして測って、見積もりと合っているかを確かめる
</div>

## この日のゴール

- 計算量とは何かを説明でき、O(1)・O(log n)・O(n)・O(n log n)・O(n²) の違いが分かる
- コードを読んで、ループの形から計算量を見積もれる
- ループの中に隠れたループ（`contains` など）を見つけ、速い書き方に直せる
- 件数を2倍ずつ増やして時間を測り、見積もった計算量と合っているかを確かめられる
- エンティティ（1件のデータを表すクラス）を `List.contains` で探すときの落とし穴を説明でき、ID の `Set` で判定できる

**はじめに**：まだ読んでいなければ、先に「[アルゴリズムとデータ構造とは](basics)」の前半「手順としまい方」を読んでください。この教材全体の前提になる話です。

**準備**：[演習の準備](setup)を済ませ、Eclipse に `algorithms-exercises` を取り込んでおきます。Day 1 の演習は `com.example.algo.day1` パッケージにあります。

## 1. なぜ計算量を考えるのか <span class="sec-core">★重点</span>

ある会社で、こんな処理を作ったとします。

> 注文の一覧と、有効な会員の一覧を受け取り、「退会した会員の注文」（有効な会員の一覧に入っていない会員の注文）を探す。

開発中は、注文100件・会員100人のテストデータで試し、一瞬で終わりました。ところが本番では注文も会員も10万件あり、同じ処理が何分たっても終わりません。

コードはまちがっていません。結果も正しく出ます。問題は、**件数が増えたときに、時間がどのくらい増えるか**を考えずに書いたことです。

処理にかかる時間は、パソコンの速さで変わります。そこで、時間そのものではなく「件数 n に対して、処理の回数がどう増えるか」で速さを比べます。これを **計算量**（けいさんりょう）といいます。

{% include figure.html src="day1/growth.svg" alt="横軸が件数n、縦軸が処理の回数のグラフ。O(1)とO(log n)はほとんど増えない。O(n)はまっすぐ増える。O(n log n)はO(n)より少し急に増える。O(n²)は件数が少し増えただけで急に増え、すぐに図の上にはみ出す。" caption="図1-1　件数 n が増えたときの、処理の回数の増え方" %}

1秒に1億回の計算ができるパソコンで、おおよその時間を出すと次のようになります。

| 件数 n | O(n) の処理 | O(n²) の処理 |
|---|---|---|
| 100 | 0.000001 秒 | 0.0001 秒 |
| 1万 | 0.0001 秒 | 1 秒 |
| 100万 | 0.01 秒 | 約 2.8 時間 |

件数が100件のうちは、どちらも一瞬です。差が出るのは件数が増えてからです。**テストデータが少ないと、遅いコードに気づけません。** だから、書くときに計算量を考えます。

## 2. O 記法の読み方 <span class="sec-core">★重点</span>

計算量は、`O(n)`（オーダー エヌ）のように **O 記法**（オーきほう）で書きます。カッコの中は「件数 n が増えたとき、回数が何に比例して増えるか」です。

書くときは、次の2つの決まりで式を簡単にします。

- **一番大きく増える部分だけを残す**：`n² + n` は、n が大きいと `n` がほとんど効かないので `O(n²)`
- **定数倍は書かない**：`3n + 5` は `O(n)`。`n² / 2` は `O(n²)`

定数倍を捨てるのは、「件数が2倍になったら何倍になるか」には定数倍が関係しないからです。`3n` も `n` も、件数が2倍になれば2倍です。

| 計算量 | 読み方 | 件数が2倍になると | 例 |
|---|---|---|---|
| O(1) | オーダー 1 | 変わらない | 配列の `a[i]`、`ArrayList.get(i)` |
| O(log n) | オーダー ログ エヌ | 1回ぶん増えるだけ | 並んだデータから半分ずつ絞って探す（二分探索） |
| O(n) | オーダー エヌ | 2倍 | 全件を1回ずつ見る |
| O(n log n) | オーダー エヌ ログ エヌ | 2倍より少し多い | 速いソート（`Collections.sort` など） |
| O(n²) | オーダー エヌ じじょう | 4倍 | 全件の組み合わせを見る（入れ子のループ） |

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
業務のコードでは、まず **O(n²) を見つけること** が大切です。O(n) と O(n log n) の差は小さく、ほとんどの場合は気にしなくて大丈夫です。全件の組み合わせを見るループのように、回数が n² に比例して増える処理では、件数が10倍になると、回数は約100倍になります。時間もおよそ100倍と見積もれますが、ぴったり100倍になるとはかぎりません。実際の時間は、測って確かめます（5節「計算時間を測る」）。
</div>

## 3. ループの形で見積もる <span class="sec-core">★重点</span>

計算量は、ほとんどの場合 **ループの形** で見積もれます。

{% include figure.html src="day1/loops.svg" alt="左：8件を1重ループで処理すると、マスが横に8個並ぶ（8回）。右：8件を入れ子のループで処理すると、8×8の64マスになる（64回）。" caption="図1-2　1重ループは n 回、入れ子のループは n × n 回" %}

**1重ループ：O(n)**

```java
int sum = 0;
for (int price : prices) {   // n 回まわる
    sum += price;            // 1回 O(1)
}
```

**入れ子のループ：O(n²)**

全件の組み合わせを見るときは、ループが入れ子になります。

```java
for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {   // 外側1回につき n 回 → 全部で n × n 回
        if (i != j && names.get(i).equals(names.get(j))) {
            System.out.println("重複: " + names.get(i));
        }
    }
}
```

**入れ子でも、内側の回数が件数に関係なければ O(n)**

```java
for (Order order : orders) {          // n 回
    for (int k = 0; k < 7; k++) {     // 曜日の数（いつも7回）
        // …
    }
}
// 7n 回 → 定数倍は書かないので O(n)
```

**ループが並んでいるだけなら、足し算**

```java
for (Order order : orders) { … }      // m 回
for (String id : memberIds) { … }     // n 回
// m + n 回 → O(m + n)。入れ子ではないので掛け算にならない
```

**1回ごとに半分になるなら：O(log n)**

小さい順に並んだデータから目的の値を探すとき、真ん中の値と比べれば、左右どちらか半分を一度に捨てられます。このように、残りが1回ごとに半分になるループは、約 log n 回で終わります。1回の手間が O(1) なら、全体は O(log n) です。

{% include figure.html src="day1/halving.svg" alt="並んだ16件の中から目的の値を探すとき、毎回半分を捨てると、16件→8件→4件→2件→1件と、4回で1件に絞れる。件数が2倍になっても、回数は1回しか増えない。" caption="図1-3　半分ずつ絞ると、16件でも4回で1件になる" %}

16件なら4回、100万件でも約20回です。件数が2倍になっても、回数は1回しか増えません。この探し方（二分探索）は Day 6 で、これを使った DB のインデックスは Day 8 で学びます。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
見積もるときは「**入れ子になっているか**」と「**内側のループが何回まわるか（件数に比例するか）**」の2つを見ます。
</div>

## 4. 実装の落とし穴：隠れたループ <span class="sec-core">★重点</span>

ループの形だけを見ていると、見落とすものがあります。**メソッドの中に隠れたループ** です。

1節「なぜ計算量を考えるのか」の、退会した会員の注文を探す処理は、次のように書かれていました。`order.memberId()` は、注文に入っている会員 ID を返します。

```java
List<Order> result = new ArrayList<>();
for (Order order : orders) {                              // 注文 m 件
    if (!activeMemberIds.contains(order.memberId())) {    // ← ここにループが隠れている
        result.add(order);
    }
}
```

ループは1重に見えます。しかし `List` の `contains` は、探す値を **先頭から1件ずつ比べる** メソッドです。中で、会員の件数 n 回のループをしています。

{% include figure.html src="day1/hidden-loop.svg" alt="上：List の contains は、探す値を先頭から1つずつ比べるので、最大でn回比べる。注文がm件あれば m×n 回になる。下：HashSet の contains は、値から入れる場所を計算して、その場所だけを見るので、平均1回で済む。" caption="図1-4　List.contains は毎回全部を見る。HashSet.contains は場所を計算して1か所だけ見る" %}

つまり、このコードは注文 m 件それぞれについて会員 n 件と比べるので、最悪 **m × n 回** 比べる **O(m × n)** の処理です。注文10万件・会員10万人なら、最大100億回になります。

m と n は別々に増えます。注文の件数が決まっていて会員だけが増えるなら、時間は会員の件数に比例して（線形に）増えます。注文も会員も同じくらいの件数 n で増えていく場合は、n × n なので O(n²) です。

同じ「含まれているか」を調べるのでも、`HashSet` の `contains` は、値から入れ場所を計算してそこだけを見るので、平均1回で終わります。なぜそうなるのかは Day 4 で学びます。今日は「`List` の `contains` は O(n)、`HashSet` の `contains` は O(1)」と覚えておきます。

主な操作の計算量をまとめます。

| 操作 | `ArrayList` | `LinkedList` | `HashSet` / `HashMap` |
|---|---|---|---|
| i 番目を読む（`get(i)`） | O(1) | **O(n)** | — |
| 末尾に足す（`add(x)`） | O(1)（※） | O(1) | 平均 O(1) |
| 先頭に足す・先頭を消す（`add(0, x)`・`remove(0)`） | **O(n)** | O(1) | — |
| 含まれるか（`contains`・`indexOf`） | **O(n)** | **O(n)** | 平均 O(1) |

※ `ArrayList` の末尾への追加は、たまに中の配列を作り直すので遅くなりますが、ならすと O(1) です。理由は Day 2 で学びます。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

次の操作は、1回ごとに件数に比例する時間（O(n)）がかかります。ループの中にあると、外側のループの回数と掛け算になります（外側が m 回なら O(m × n)、同じリストを1件ずつ処理するなら O(n²)）。件数が多くなりうる場所では避けます。

- **ループの中の `List.contains`・`indexOf`**：探すなら、先に `HashSet` や `HashMap` に入れておく
- **ループの中の `ArrayList.remove(0)`**：先頭を消すと、残りが全部1つずつ前にずれる（Day 2・3 で学ぶ）
- **ループの中の文字列の `+=`**：つなぐたびに、それまでの文字列全体をコピーし直す。`StringBuilder` を使う
- **`LinkedList` を `for (int i…)` と `get(i)` で回す**：`get(i)` のたびに近いほうの端からたどり直す。拡張 for 文で回す
</div>

データベースを使うときの **N+1 問題**（一覧を1回取ったあと、1件ごとに別の SQL を発行してしまう問題）も、同じ「ループの中の隠れたループ」です。Day 10 の総合演習で扱います。

## 5. 計算時間を測る <span class="sec-core">★重点</span>

見積もった計算量が正しいかは、実際に時間を測って確かめます。

### 時間の測り方

Java では `System.nanoTime()` で、ナノ秒（10億分の1秒）単位の時刻が取れます。処理の前後の差が、かかった時間です。

```java
long start = System.nanoTime();
// 測りたい処理
long elapsed = System.nanoTime() - start;
System.out.println(elapsed / 1_000_000.0 + " ms");
```

ただし、1回だけ測っても正しい時間は分かりません。

- **はじめのうちは遅い**：Java は、よく動くコードを途中から速い機械語に変えます（JIT コンパイル）。最初の何回かは、まだ変換されていないので遅くなります
- **ばらつく**：ほかのソフトの動きやメモリの片付け（ガベージコレクション）で、同じ処理でも時間が変わります

### 件数を2倍ずつ増やして測る

計算量は、まず **コードから見積もります**（3節「ループの形で見積もる」・4節「実装の落とし穴：隠れたループ」）。そのうえで、**件数を2倍ずつ増やして、時間が何倍になるか** を測り、見積もりと合っているかを確かめます。見積もりが O(n) なら約2倍ずつ、O(n²) なら約4倍ずつ増えるはずです。

{% include figure.html src="day1/doubling.svg" alt="左：O(n)の処理は、件数を1000、2000、4000、8000と2倍にすると、時間も1、2、4、8と2倍ずつ増える。右：O(n²)の処理は、時間が1、4、16、64と4倍ずつ増える。" caption="図1-5　件数を2倍にしたとき、O(n) は ×2、O(n²) は ×4 で増える" %}

演習のプロジェクトには、この測り方をする `DoublingRunner` クラスを用意しています。空回し（はじめの遅い時間を捨てる）と、3回測って一番速い時間を使う工夫が入っています。

次のコードの `n -> { … }` は **ラムダ式** といい、「件数 n を受け取って行う処理」を、そのまま引数として渡す書き方です。中で返している `() -> …` は、「あとで呼ばれたときに行う処理」です。`DoublingRunner` は、返された処理の時間だけを測ります。

```java
DoublingRunner.run("findSlow", 1_000, 4, n -> {
    List<Order> orders = SampleData.orders(n);                 // n 件のデータを作る（時間に入らない）
    List<String> active = SampleData.activeMemberIds(n);
    return () -> matcher.findSlow(orders, active);             // この処理の時間だけを測る
});
```

実行すると、次のように表示されます（時間はパソコンによって違います）。

```
== findSlow ==
n =     1,000   時間 =      1.42 ms   前の件数との比 =
n =     2,000   時間 =      5.40 ms   前の件数との比 = ×3.8
n =     4,000   時間 =     21.90 ms   前の件数との比 = ×4.1
n =     8,000   時間 =     84.25 ms   前の件数との比 = ×3.8
比の中央値 = ×3.8（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

`findSlow` は、コードから見積もると O(m × n) です。この計測では注文と会員を同じ件数 n にして増やしているので、O(n²)、つまり約 ×4 になるはずです。測った比の中央値も約 ×4 なので、見積もりと合っています。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
測った倍率だけから、計算量を決めることはできません。たとえば O(n log n) の処理は、この教材で測る件数（数千〜数十万件）では、件数を2倍にすると約 ×2.1 になり、O(n) の ×2 とほとんど見分けがつきません。**計算量はコードから見積もり、測るのは「見積もりと合っているか」を確かめるため** です。見積もりと大きく違う倍率が出たら、隠れたループを見落としていないかコードを読み直します。
</div>

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **1回だけ測って判断する**：1段ごとの比はばらつきます。何段階か測って、全体の傾向（中央値）で判断します
- **データを作る時間まで測る**：測りたい処理だけを、時間の計測ではさみます
- **件数が少なすぎる**：1ミリ秒より短い時間は、ばらつきのほうが大きくなります。時間が短すぎるときは件数を増やします
</div>

## 6. もう少し詳しく <span class="sec-adv">発展</span>

### 最悪の場合と平均

`List.contains` は、探す値が先頭にあれば1回で終わり、ないときは n 回比べます。計算量は、ふつう **一番遅い場合（最悪の場合）** で書きます。業務では「たまたま速いデータ」に頼れないからです。

`HashSet` の `contains` を「平均 O(1)」と書いたのは、ふつうは1回で終わるものの、作りの悪い `hashCode` を使うと遅くなる場合があるからです。これも Day 4 で学びます。

### 時間だけでなく、メモリも

速くするために、データを `HashSet` に入れ直すと、そのぶんメモリを使います。使うメモリの量も、件数に対してどう増えるかで表します（**空間計算量**）。演習2の速い版は、会員の件数 n に比例するメモリ（O(n)）を使う代わりに、時間を O(m × n) から O(m + n) にしています。業務のデータ量なら、たいていはこの交換が得です。

## トピック：エンティティを入れるときの落とし穴 <span class="sec-core">★重点</span> {#entity-pitfalls}

ここまでの例では、`List` に会員 ID（`String`）を入れていました。業務のコードでは、注文や会員など、**1件のデータを表す自分たちのクラス** のオブジェクトもよく入れます。このようなクラスを、この教材では **エンティティ** と呼びます。

```java
// 注文1件を表すエンティティ（例）。equals は書いていない
public class OrderEntity {
    private String orderId;    // 注文番号
    private String memberId;   // 注文した会員の ID
    private int amount;        // 金額

    public OrderEntity(String orderId, String memberId, int amount) {
        this.orderId = orderId;
        this.memberId = memberId;
        this.amount = amount;
    }

    public String getOrderId() { return orderId; }
    public String getMemberId() { return memberId; }
    public int getAmount() { return amount; }
    public void setAmount(int amount) { this.amount = amount; }
}
```

`ArrayList` の `contains` は、先頭から1件ずつ **`equals` で** 比べます。見つからないときは全件と比べるので、最悪 O(n) です（4節「実装の落とし穴：隠れたループ」）。エンティティを入れたときは、速さに加えて、「`equals` が何を同じとみなすか」も問題になります。

`equals` を自分のクラスにも親クラスにも書いていないと、すべてのクラスの親である `Object` の `equals` が使われます。これは「同じインスタンス（`new` で作った1つのオブジェクト）か」だけを調べ、中身は比べません。この教材で「`equals` を書いていない」というときは、この場合を指します。

```java
List<OrderEntity> orders = new ArrayList<>();
OrderEntity order = new OrderEntity("A001", "M-00001", 1000);
orders.add(order);

// 同じ注文を DB から取り直した、などで、同じ注文番号の別のインスタンスができた
OrderEntity again = new OrderEntity("A001", "M-00001", 1000);

System.out.println(orders.contains(order));   // true （リストに入れたのと同じインスタンス）
System.out.println(orders.contains(again));   // false（注文番号は同じでも、別のインスタンス）
```

例外は出ず、「ない」という結果が返るだけなので、気づきにくいバグです。テストでは入れたのと同じインスタンスで探していて通り、本番では取り直したもので探して見つからない、ということも起きます。

業務で「同じ注文」といえば、ふつうは **注文番号（ID）が同じ** という意味です。ID で判定するなら、**ID の `Set`** を作って調べます。

```java
Set<String> orderIds = new HashSet<>();
for (OrderEntity o : orders) {              // 作るのに O(n)
    orderIds.add(o.getOrderId());
}
System.out.println(orderIds.contains(again.getOrderId()));   // true。1回の判定は平均 O(1)
```

`String` の `equals` は文字の並びを比べるので、別のインスタンスの ID でも正しく見つかります。「ID が同じなら同じ注文」という決まりも、コードにはっきり表れます。

速くなるのは、**同じ `Set` で何度も調べるとき** です。`Set` を作るのに O(n) かかるので、1回調べるだけなら、一覧を先頭から見て ID を比べるのと、計算量は変わりません。何度も調べるなら、探すたびに作り直さず、ループの前に1回だけ作ります。ただし、作ったあとで `orders` に注文を足したり消したりしても、`orderIds` は自動では変わりません。一覧が変わったら、変わったあとの一覧から `Set` を作り直します。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`equals` を書いていないエンティティを、`List.contains`・`indexOf` で探す**：同じ ID の別のインスタンスは見つからない
- **`equals` を書けば速くもなると思う**：ID で比べる `equals` を書けば見つかるようになるが、先頭から比べるのは変わらないので O(n) のまま
- **`Set<OrderEntity>` に変えるだけで済ませる**：`HashSet` も `equals`（と `hashCode`）で判定するので、どちらも書いていなければ、同じ ID の別のインスタンスはやはり見つからない。`equals` と `hashCode` の書き方は Day 4 で学ぶ
</div>

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
「含まれているか」を調べるコードを書くときは、**探す速さ** と **何を同じとみなすか** の2つを確かめます。
</div>

## 7. 他の言語では

考え方は、どの言語でも同じです。名前と、標準で用意されている部品が違います。

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| リストに含まれるか（O(n)） | `list.contains(x)` | `array.includes(x)` | `x in a_list` |
| 集合に含まれるか（平均 O(1)） | `HashSet` の `contains(x)` | `Set` の `has(x)` | `x in a_set` |
| 配列の先頭を取り出す（O(n)） | `list.remove(0)` | `array.shift()` | `a_list.pop(0)` |
| 先頭を速く取り出す（O(1)） | `ArrayDeque` の `poll()` | 標準にはない（読む位置を変数で進めるなど） | `collections.deque` の `popleft()` |
| 文字列をたくさんつなぐ | `StringBuilder` | `array.join(",")` | `",".join(a_list)` |
| 時間を測る | `System.nanoTime()` | `performance.now()` | `time.perf_counter()` |

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `array.shift()` と Python の `a_list.pop(0)` は、Java の `remove(0)` と同じく、残りを全部前にずらすので O(n) です。キューとして使い、ループの中で呼ぶと O(n²) になります
- JavaScript・Python の文字列の `+=` は、処理系の工夫で速く動くこともあります。ただし保証されていないので、たくさんつなぐときは `join` を使います
</div>

## 8. 演習

演習は4つです。演習1〜3が<span class="sec-core">★重点</span>、演習4は<span class="sec-adv">発展</span>です。

答えや計測の結果は、演習プロジェクトの記録ファイル `notes/day1.md` に書きます。書く欄は用意してあります。

### 演習1：計算量を見積もる <span class="sec-core">★重点</span>

次の (a)〜(f) の計算量を、O 記法で答えてください。`n` は `prices`・`names`・`list` の件数、`m` は `ids` の件数です。コードは実行せず、読んで答えます。

`notes/day1.md` に、**計算量と、その理由**（どのループが何回まわるか、中で呼んでいるメソッドが何回かかるか）を書きます。理由まで書けたら完了です。答えは解答例のページにあります。

```java
// (a)
int max = Integer.MIN_VALUE;
for (int p : prices) {
    max = Math.max(max, p);
}

// (b)  names は ArrayList<String>
int pairs = 0;
for (int i = 0; i < names.size(); i++) {
    for (int j = i + 1; j < names.size(); j++) {
        if (names.get(i).equals(names.get(j))) {
            pairs++;
        }
    }
}

// (c)
for (String name : names) {
    for (int k = 0; k < 3; k++) {
        System.out.println(name + " " + k);
    }
}

// (d)
int steps = 0;
for (int size = n; size > 1; size /= 2) {
    steps++;
}

// (e)  list は ArrayList<String>
int found = 0;
for (String id : ids) {
    if (list.contains(id)) {
        found++;
    }
}

// (f)  list は ArrayList<String>。発展
while (!list.isEmpty()) {
    String first = list.remove(0);
    System.out.println(first);
}
```

### 演習2：退会した会員の注文を速く探す <span class="sec-core">★重点</span>

1節「なぜ計算量を考えるのか」と4節「実装の落とし穴：隠れたループ」に出てきた、退会した会員の注文を探す処理を、速く書き直します。

- **ファイル**：`src/main/java/com/example/algo/day1/OrderMatcher.java`
- **書き換える場所**：`find` メソッドの `// TODO: 演習2` の部分
- **テスト**：`src/test/java/com/example/algo/day1/OrderMatcherTest.java`

`OrderMatcher` には2つのメソッドがあります。

| メソッド | 中身 |
|---|---|
| `findSlow` | 4節「実装の落とし穴：隠れたループ」のコード。結果は正しいが O(m × n) で遅い。**変更しない** |
| `find` | 今は `findSlow` を呼んでいるだけ。ここを速く書き直す |

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day1.md` に書きます。本文の説明をなぞるのではなく、自分の言葉で理由を書いてください。
   - 会員IDの集合（`HashSet`）は、どこで作りますか。そう考えた理由は何ですか
   - もし注文のループの中で、注文1件ごとに会員IDの集合を作り直したら、集合への登録と比較の回数は、注文 m 件・会員 n 件に対してどう増えますか
2. `OrderMatcherTest` を実行します（右クリック →「実行」→「JUnit テスト」）。結果の正しさを確かめるテストは緑、`注文10万件・会員10万件でも1秒以内に終わる` だけが赤になることを確かめます。
3. `find` を書き直します。条件は次のとおりです。
   - 結果は `findSlow` と同じ（同じ注文が、同じ順番で入っている）
   - 引数のリストは変更しない
   - 注文10万件・会員10万件でも1秒以内に終わる
4. もう一度 `OrderMatcherTest` を実行し、6件すべて緑になれば完成です。

**ヒント**：「ある会員IDが有効かどうか」を、毎回リストの先頭から探さずに調べる方法を考えます。図1-4 を見直してください。

<div class="callout" markdown="1">
**テストの「1秒以内」の意味**：この1秒は、O(m × n) のような遅い処理が残っていないかを見分けるための時間です。直せば1秒よりずっと短く終わり、直さなければ1秒では終わらない件数にしてあります。「業務では1秒以内に終わればよい」という意味ではありません。業務で何秒までなら待てるかは、処理ごとに決めます（Day 10）。ほかの Day のテストの制限時間も、同じ考え方です。
</div>

### 演習3：時間を測って計算量を確かめる <span class="sec-core">★重点</span>

演習2で書いた `find` が本当に速くなったかを、5節「計算時間を測る」の方法で確かめます。

- **ファイル**：`src/main/java/com/example/algo/day1/Exercise3Main.java`
- **書き換える場所**：`main` メソッドの `// TODO: 演習3` の部分

**手順**

1. `Exercise3Main` を、そのまま実行します（右クリック →「実行」→「Java アプリケーション」）。`findSlow` の結果が表示されます。`findSlow` は O(m × n) で、ここでは注文と会員を同じ件数にして増やしているので、比の中央値がおよそ ×4 になることを確かめます。
2. `// TODO: 演習3` の場所に、`find` を測るコードを書きます。上にある `findSlow` の書き方をまねし、件数は 8,000件から始めて6段階（256,000件まで）にします。
3. 実行する前に、演習2で書いた `find` の計算量をコードから見積もり、件数を2倍にしたら時間が約何倍になるはずかを、`notes/day1.md` の「予想」に書きます。
4. 実行して、`notes/day1.md` の「実測」に次のことを書きます。
   - `findSlow` と `find` の比の中央値
   - 同じ 8,000件のとき、`findSlow` と `find` の時間は、それぞれ何ミリ秒か
   - 予想と実測を比べた考察：合っていたか。ずれていたら、コードの処理の回数と結びつけて、何が原因だと考えるか（倍率が目安からずれていても、記録して考察できていれば完了です）

### 演習4：文字列をつなぐ処理を速くする <span class="sec-adv" data-about="ループの中の += を直し、10万個の文字列を1秒以内につなぐ">発展</span>

- **ファイル**：`src/main/java/com/example/algo/day1/CsvJoiner.java`
- **書き換える場所**：`join` メソッドの `// TODO: 演習4` の部分
- **テスト**：`src/test/java/com/example/algo/day1/CsvJoinerTest.java`

`joinSlow` は、文字列のリストをカンマでつないで1行にします（例：`["a", "b", "c"]` → `"a,b,c"`）。ループの中で `+=` を使っているので、10万個では1秒以内に終わりません。`join` を速く書き直し、`CsvJoinerTest` をすべて緑にしてください。`String.join` と `Collectors.joining` は使わずに書きます。

書けたら、次の問いにも答えてください：`joinSlow` で、文字列が n 個のとき、文字のコピーはおよそ何文字ぶん起きるか。

`join` の引数は `List` なので、`LinkedList` が渡されることもあります。4節「実装の落とし穴：隠れたループ」の「よくある間違い」を思い出して書いてください。

## 9. Day 1 の完了チェック

次の★の3つがそろえば、Day 1 は完了です。演習2は JUnit で、演習1・3は講師が `notes/day1.md` を読んで確認します。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- ★ 演習1（講師が確認）：(a)〜(e) の **計算量と、その理由**（どのループが何回まわるか、中で呼ぶメソッドが何回かかるか）が `notes/day1.md` に書いてある
- ★ 演習2（JUnit で確認）：**`OrderMatcherTest` が6件すべて緑** になった。実装前の2つの問いにも答えてある
- ★ 演習3（講師が確認）：**コードからの予想・実測の結果・両者を比べた考察** が `notes/day1.md` に書いてある
- 発展：演習1の (f) に答えた。演習4で `CsvJoinerTest` が6件すべて緑になった
</div>

- **演習3は、倍率が目安（×2 や ×4）からずれても完了にできます。** 測った結果をそのまま記録し、ずれも含めて、コードの処理の回数と結びつけて説明できていれば完了です。目安どおりの数字を出すことが目的ではありません。
- 発展の演習4を飛ばすと、プロジェクト全体のテストでは `CsvJoinerTest` が赤のまま残りますが、それで問題ありません。

## 10. まとめ

{% include figure.html src="day1/summary.svg" alt="Day1のまとめ。1：ループの形で見積もる（1重はO(n)、入れ子はO(n²)、半分ずつはO(log n)）。2：隠れたループに注意。contains・indexOf、remove(0)・先頭へのadd、文字列の+= はループの中にあると、外側のループの回数と掛け算になる（O(m × n)）。3：見積もりを測って確かめる。O(n)なら約×2、O(n log n)なら約×2.1、O(n²)なら約×4。倍率だけでは決めない。4：迷ったら件数の上限を確かめ、探すならSetやMapを使い、まず測ってから直す。" caption="図1-6　Day 1 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 2 では、今日「O(1)」「O(n)」と覚えた `ArrayList` の操作が、なぜその計算量になるのかを、`ArrayList` を自分で作りながら確かめます。
