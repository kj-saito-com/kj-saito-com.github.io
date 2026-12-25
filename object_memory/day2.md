---
layout: default
title: "Day 2: 同じとは何か：== と equals"
---
# Day 2: 同じとは何か：== と equals

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 「同じ」には、**同じ実体を指す**・**中身が同じ**・**同じものを表す**（同じ番号の注文など）の3つがある
2. `==` は、矢印の先が同じ実体かを比べる。`equals` が何を比べるかは、クラスごとに決まっている
3. 注文番号のような **値** は中身で比べ、注文のように番号で見分けるもの（**エンティティ**）は番号で比べる
</div>

## この日のゴール

- `==` と `equals` がそれぞれ何を比べているかを、矢印の図で説明できる
- 値を表すクラスを `record` で作り、`equals` で比べられる
- エンティティの `equals` と `hashCode` を、番号で比べるように書ける
- 番号がまだない新規のエンティティを、どう比べるかを説明できる

**準備**：Day 2 の演習は `com.example.objmem.day2` パッケージにあります。「参照」と「矢印」の意味は [Day 1](day1) の4節「仕組み：変数は何を持っているか」で説明しています。

## 1. どこもおかしく見えないコード

注文の一覧から、番号で注文を探すメソッドです。

```java
public Order findById(List<Order> orders, OrderId orderId) {
    for (Order order : orders) {
        if (order.getOrderId() == orderId) {
            return order;
        }
    }
    return null;
}
```

`OrderId` は、注文番号を表すクラスです。`A001` のような文字列を1つ持っています。番号を `String` のまま使わずにクラスにしておくと、会員番号などを間違えて渡したときに、コンパイルエラーで気づけます。

```java
public class OrderId {

    private final String value;

    public OrderId(String value) {
        this.value = value;
    }

    public String value() {
        return value;
    }
    // toString は省略
}
```

呼び出す側は、次のようになっています。

```java
List<Order> orders = List.of(
        new Order(new OrderId("A001"), List.of(new OrderItem("ノート", 2))),
        new Order(new OrderId("A002"), List.of(new OrderItem("ペン", 1))));
OrderFinder finder = new OrderFinder();

// 一覧の2件目から取り出した番号で探す
OrderId fromList = orders.get(1).getOrderId();
System.out.println("一覧から取り出した番号：" + finder.findById(orders, fromList));

// 画面で入力された番号で探す
OrderId fromScreen = new OrderId("A002");
System.out.println("画面で入力した番号：" + finder.findById(orders, fromScreen));
```

注文は、`A002[ペン×1]` のように「番号[明細]」の形で表示されます。見つからなければ `null` と表示されます。

**動かす前に**、記録ファイル `notes/day2.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を1行ずつ書いてください。

1. 「一覧から取り出した番号」と「画面で入力した番号」で、それぞれ何が表示されると思いますか
2. `fromList` と `fromScreen` は、同じ実体を指していると思いますか

## 2. 動かす

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。結果を `notes/day2.md` の「演習1：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
一覧から取り出した番号：A002[ペン×1]
画面で入力した番号：null
```

どちらも `A002` を探しているのに、**画面で入力した番号では見つかりません**。何度実行しても、同じ結果になります。

</details>

## 3. 矢印の図で見る

なぜその結果になったのかを、図で確かめます。

<details markdown="1">
<summary>実行結果を確かめたら開く：図2-1と、その説明</summary>

{% include figure.html src="day2/id-refs.svg" alt="一覧の2件目の注文は、番号を表す OrderId の実体を指している。変数 fromList は、その同じ OrderId を指している。変数 fromScreen は、画面の入力から new で新しく作った、別の OrderId を指している。2つの OrderId の中身は、どちらも A002。注文の番号 == fromList は、矢印の先が同じ実体なので true。注文の番号 == fromScreen は、中身が同じでも矢印の先は別の実体なので false。" caption="図2-1　中身が同じ OrderId が、2つある" %}

- `fromList` は、注文が持っている番号の矢印をコピーしたものです。**同じ実体** を指しています
- `fromScreen` は、`new OrderId("A002")` で新しく作った **別の実体** を指しています。中身は同じ `A002` です
- `==` は、2つの矢印の先が同じ実体かどうかを比べます。**中身は見ません**

業務のアプリでは、一覧の注文は DB から読み、探す番号は画面から受け取ります。別々の場所で作るので、ふつうは別の実体になります。一覧から取り出した番号だけで試していると、この問題には気づけません。

予想と違っていたところを、`notes/day2.md` に書いておきましょう。予想が当たった人は、「別の実体だから」という理由まで合っていたかを確かめてください。

</details>

## 4. 仕組み：== と equals は、何を比べるか

### == は、変数の中身を比べる

Day 1 で見たとおり、`int` などの基本型の変数は値を、参照型の変数は矢印を持っています。`==` は、**変数が持っているもの** どうしを比べます。

| 比べるもの | `==` が `true` になるとき |
|---|---|
| 基本型どうし（`int` など） | 値が同じ |
| 参照型どうし（`OrderId`・`String`・`List` など） | 矢印の先が、同じ実体（または、どちらも `null`） |
| 基本型と、それをオブジェクトにした型（`int` と `Integer` など） | 値が同じ（`Integer` から `int` の値を取り出して比べる。`Integer` が `null` なら `NullPointerException`） |

### equals は、クラスごとに比べ方が決まっている

`equals` は、「同じかどうか」を答えるメソッドです。どのクラスにもありますが、**何を比べるかは、クラスを作った人が決めます**。

| クラス | `equals` が比べるもの |
|---|---|
| 1節の `OrderId` のように、`equals` を自分でも親クラスでも書いていないクラス | `==` と同じ（同じ実体かどうか） |
| `String`・`Integer`・`LocalDate` など | 中身 |
| `ArrayList`・`List.of` などのリスト | 要素を先頭から順番に、`equals` で |
| `record` | すべてのフィールド（クラスが持っている値） |

1行目に気をつけてください。`equals` を書いていなくても、`equals` を呼ぶことはできます。親クラス（`extends` で引き継いだクラス）にも書かれていなければ、すべてのクラスのもとになる `Object` クラスの `equals` が使われます。それは **同じ実体かどうか** を比べます。

### equals を書いたら、hashCode も書く

`hashCode` は、中身から計算した整数を返すメソッドです。`HashMap` や `HashSet` が、入れる場所を決めるために使います。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
**`equals` で `true` になる2つは、`hashCode` も同じ値にします。** `equals` を自分で書くときは、`hashCode` も必ず書き、`equals` で比べるフィールドだけから計算します。守らないと、`HashSet` や `HashMap` に入れたものが、見つからなくなることがあります。
</div>

### まちがった比べ方でも、期待どおりに見えることがある

`==` で中身を比べるのは、まちがいです。ところが、`String` と `Integer` では、まちがったまま動いているように見えることがあります。

```java
String a = "A001";
String b = "A001";
String prefix = "A";
String c = prefix + "001";            // 実行中に文字列をつなぐ

System.out.println(a == b);           // true
System.out.println(a == c);           // false
System.out.println(a.equals(c));      // true
```

{% include figure.html src="day2/string-refs.svg" alt="コードに A001 と直接書いた変数 a と b は、同じ1つの文字列を指している。実行中に文字列をつないで作った変数 c は、中身が同じ A001 でも、別の文字列を指している。a == b は true、a == c は false、a.equals(c) は true になる。" caption="図2-2　String を == で比べると、作り方で結果が変わる" %}

コードに直接書いた同じ文字列（文字列リテラル）は、1つの実体を使い回します。そのため、テストで `"A001"` と書いて試すと、`==` でも `true` になります。一方、画面や DB から受け取った文字列は、ふつうは実行中に作られた別の実体です。中身が同じでも、`==` で `true` になるとは限りません。**文字列の中身が同じかどうかは、`==` では分かりません。**

`Integer`（`int` をオブジェクトとして扱うクラス）にも、似たことがあります。

```java
Integer x = 127;
Integer y = 127;
System.out.println(x == y);           // true

Integer p = 128;
Integer q = 128;
System.out.println(p == q);           // ふつうは false（どちらになるかは、決まっていない）
System.out.println(p.equals(q));      // true
```

`Integer x = 127;` のように書くと、`int` の値から `Integer` の実体が用意されます。このとき、**コードに直接書いた -128〜127 の数は、同じ値なら同じ実体を使い回す** と、Java の決まり（言語仕様）にあります。`Integer.valueOf(number)` で作るときも、この範囲なら使い回します。範囲の外では、使い回すかどうかは決まっていません。つまり、件数や番号が小さいうちは正しく動き、128 以上になってから、おかしくなることがあります。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **テストで `true` になったから、`==` でよいと思う**：テストでは、短い文字列を直接書いたり、小さい番号を使ったりします。ちょうど、まちがった比べ方でも `true` になる条件です
- **`==` を全部 `equals` に変えようとする**：`int` などの基本型には `equals` がなく、`==` で比べます。`null` かどうかも `order == null` と比べます。`enum`（決まった種類を並べた型）も、種類ごとに実体が1つだけなので、`==` で比べてかまいません
- **`null` かもしれない変数の `equals` を呼ぶ**：`a` が `null` なら、`a.equals(b)` は `NullPointerException` になります。どちらも `null` かもしれないときは、`Objects.equals(a, b)` を使います（両方が `null` なら `true`）
</div>

## 5. 直す：値は、中身で比べる

### 値を表すクラスは、record で作る

注文番号・郵便番号・金額のように、**中身が同じなら同じとみなしてよいもの** を **値** といいます。値を表すクラスは、`record` で作ると簡単です。

`record` は、持っている値を並べて書くだけで作れるクラスです（Java 16 から）。演習1とは別の例で見てみましょう。郵便番号を表すクラスです。

```java
// 悪い例：equals を書いていないので、中身が同じでも、別の実体なら false になる
public class PostalCode {

    private final String value;

    public PostalCode(String value) {
        this.value = value;
    }

    public String value() {
        return value;
    }
}
```

```java
// 良い例：record なら、中身を比べる equals と hashCode が自動で作られる
public record PostalCode(String value) {
}
```

1行で、次のものがすべて作られます。

- 値を受け取るコンストラクタ：`new PostalCode("100-0001")`
- 値を取り出すメソッド：`code.value()`（`getValue()` ではなく、並べて書いた名前がそのまま使われます）
- すべてのフィールドを比べる `equals` と、それに合わせた `hashCode`
- 中身を表示する `toString`

```java
PostalCode a = new PostalCode("100-0001");
PostalCode b = new PostalCode("100-0001");
System.out.println(a.equals(b));   // true
System.out.println(a == b);        // false
```

最後の行に注目してください。**`record` にしても、`==` の意味は変わりません。** `new` を2回すれば実体は2つなので、`==` は `false` です。`record` が用意するのは、`equals` の中身です。

## 6. もう1つのコード：編集した注文を一覧に反映する

### コードを読んで、予想する

画面に出している注文の一覧 `OrderBoard` に、注文を反映するメソッドです。同じ注文があれば入れ替え、なければ最後に足します。

```java
public void put(Order order) {
    int index = orders.indexOf(order);   // equals で同じと判定される、最初の位置。なければ -1
    if (index >= 0) {
        orders.set(index, order);
    } else {
        orders.add(order);
    }
}
```

`Order` の `equals` は、番号と明細の両方を比べています。`Objects.equals` を使っているので、番号が `null` でも例外になりません。

```java
@Override
public boolean equals(Object o) {
    return o instanceof Order other
            && Objects.equals(orderId, other.orderId)
            && items.equals(other.items);
}
```

`o instanceof Order other` は、「`o` が `Order` なら `true` になり、そのあとは `other` という名前の `Order` として使える」という書き方です（Java 16 から）。`o` が `null` やほかのクラスなら `false` になります。明細の `OrderItem` は `record` なので、商品名と数量が同じなら、`equals` で同じになります。

この一覧を、次のように使います。

```java
// DB から読んだ注文を、一覧に出す
OrderBoard board = new OrderBoard();
board.put(new Order(new OrderId("A001"), List.of(new OrderItem("ノート", 2))));
board.put(new Order(new OrderId("A002"), List.of(new OrderItem("ペン", 1))));
System.out.println("編集の前：" + board.size() + "件");

// 画面で、A002 のペンを3本に変えた
board.put(new Order(new OrderId("A002"), List.of(new OrderItem("ペン", 3))));
System.out.println("編集のあと：" + board.size() + "件");
System.out.println(board);

// 別の一覧に、新規の注文を2件足す。2人の会員が、たまたま同じ商品を注文した
OrderBoard newOrders = new OrderBoard();
newOrders.put(new Order(null, List.of(new OrderItem("消しゴム", 1))));
newOrders.put(new Order(null, List.of(new OrderItem("消しゴム", 1))));
System.out.println("新規の注文：" + newOrders.size() + "件");
```

注文番号は、DB に登録したときに付きます。新規の注文には **まだ番号がない** ので、`null` を渡しています。

**動かす前に**、`notes/day2.md` の「演習2：予想」に、次の2つの予想と、そう考えた理由を1行ずつ書いてください。

1. 「編集のあと」は何件だと思いますか
2. 「新規の注文」は何件だと思いますか

### 動かす

予想を書いたら、`Exercise2Main` を実行します。演習1を直す前でも、直したあとでも、結果は同じです。結果を `notes/day2.md` の「演習2：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
編集の前：2件
編集のあと：3件
[A001[ノート×2], A002[ペン×1], A002[ペン×3]]
新規の注文：1件
```

おかしなことが、2つ起きています。

- 編集しただけなのに、**`A002` が2件に増えました**
- 2人から注文を受けたのに、**1件にまとめられました**。1人分の注文が、なくなっています

</details>

### 図で見る

なぜその結果になったのかを、図で確かめます。

<details markdown="1">
<summary>実行結果を確かめたら開く：図2-3と、その説明</summary>

{% include figure.html src="day2/order-states.svg" alt="上：DB から読んだ注文は、番号 A002、明細はペン×1。画面で編集した注文は、番号 A002、明細はペン×3。番号が同じなので、明細は違っても、表しているのは同じ注文で、編集前と編集後にあたる。下：1人目と2人目の新規の注文は、どちらも番号がまだなく、明細は消しゴム×1。たまたま内容が同じだけの、別の注文なので、1件にまとめてはいけない。" caption="図2-3　番号が同じなら同じ注文。番号がなければ、内容が同じでも別の注文" %}

- `A002` の2つの注文は、実体も明細も違います。それでも、業務の言葉で言えば **同じ注文の、編集前と編集後** です
- 新規の2つの注文は、番号がまだなく、たまたま内容が同じです。別の会員から受けた、**別の注文** です

`put` のコードは、まちがっていません。`indexOf` に「同じ注文」を判定させているのに、`Order` の `equals` が「中身がすべて同じか」を答えていたことが原因です。

予想と違っていたところを、`notes/day2.md` に書いておきましょう。予想が当たった人は、理由も合っていたかを確かめてください。

</details>

### 直し方を、別の例で見る

演習2とは別の例で見てみましょう。会員を表す `Member` です。会員番号は、必ず入っているものとします。

```java
public class Member {

    private final String memberId;   // 会員番号。null にはならない
    private String name;

    public Member(String memberId, String name) {
        this.memberId = memberId;
        this.name = name;
    }

    @Override
    public boolean equals(Object o) {
        return o instanceof Member other && memberId.equals(other.memberId);
    }

    @Override
    public int hashCode() {
        return memberId.hashCode();
    }
}
```

名前が変わっても、会員番号が同じなら同じ会員です。`hashCode` も、`equals` で比べる会員番号だけから計算しています。

会員や注文のように、中身が変わっても同じものとして追いかけたいものを **エンティティ** といいます。エンティティが同じかどうかは、中身ではなく、**見分けるための番号（ID）** で決めます。5節「直す：値は、中身で比べる」の値と比べると、次のようになります。

| | 値 | エンティティ |
|---|---|---|
| 例 | 注文番号・郵便番号・明細の1行 | 注文・会員・商品 |
| 同じとみなすとき | 中身がすべて同じ | 番号が同じ |
| 作り方 | `record` | クラスに、番号で比べる `equals` と `hashCode` を書く |

### 番号がまだないとき

新規の注文のように、番号がまだ `null` のものもあるなら、もう1つ決めることがあります。番号がなければ、見分ける手がかりがありません。そのため、次のように決めます。

- 番号がない注文は、**自分自身（同じ実体）とだけ同じ** とする
- 番号がない注文どうしは、内容が同じでも、別の注文とする

「番号が両方とも `null` だから同じ」としてはいけません。この決まりを、演習2でコードにします。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **「変更されたか」を、エンティティの `equals` で調べる**：番号で比べる `equals` は、明細を変えても `true` のままです。変更されたかを知りたいときは、`saved.getItems().equals(edited.getItems())` のように、知りたいものを直接比べます
- **エンティティを `record` で作り、自動の `equals` をそのまま使う**：`record` の `equals` はすべてのフィールドを比べるので、この節の悪い例と同じことが起きます
- **番号が付く前のエンティティを、`HashSet` に入れたり、`HashMap` のキーにしたりする**：同じ実体にあとから番号を入れる作りでは、番号が付いたときに `hashCode` も変わり、入れたものが見つからなくなることがあります。番号が付いてから入れます
</div>

<div class="callout" markdown="1">
**もっと知りたい人へ**：`HashMap` が `equals` と `hashCode` をどう使うかは、「アルゴリズムとデータ構造」の [Day 4](https://kj-saito-com.github.io/algorithms_data_structures/day4) で、`HashMap` を自分で作りながら学べます。
</div>

## 7. フレームワークでは

フレームワークは、DB の行や画面の入力から、オブジェクトを作ります。同じ注文を表す別々の実体が、あちこちにできます。使ったことがないものは、「そういう場面がある」と知っておけば十分です。

| 場面 | 何が起きるか | 気をつけること |
|---|---|---|
| MyBatis（SQL の結果をオブジェクトにするフレームワーク）で、同じ注文を別々の処理で検索する | 検索するたびに、別の実体ができる（同じトランザクションの中では、既定の設定で、同じ実体が返ることもある） | `==` で比べない。結果が、検索のしかたで変わってしまう |
| Spring MVC（画面からの要求を受け取るフレームワーク）で、入力フォームの内容を受け取る | ふつうは、要求のたびに新しいオブジェクトに入る。DB から読んだ注文とは、別の実体になる | どの注文への編集かは、番号で突き合わせる |
| Lombok（getter などを自動で作るライブラリ）の `@Data` を、エンティティに付ける | すべてのフィールドを比べる `equals` と `hashCode` が作られる（`static` などのフィールドは除く） | 6節「もう1つのコード：編集した注文を一覧に反映する」の悪い例と同じになる。番号で比べたいときは、`equals` と `hashCode` を自分で書く |

3つ目は、コードに `equals` が見えないので、気づきにくい原因です。エンティティの `indexOf`・`contains`・`remove` がおかしいときは、`equals` を誰が作っているかを確かめます。

## 8. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 同じ実体かを比べる | `a == b` | `a === b`（オブジェクトどうし） | `a is b` |
| 文字列の中身を比べる | `a.equals(b)` | `a === b`（文字列は値なので、中身を比べる） | `a == b` |
| オブジェクトの中身を比べる | `a.equals(b)`（`record` など、`equals` があるクラス） | 標準の演算子はない。番号や項目を取り出して比べる | `a == b`（`__eq__` があるクラス） |
| 中身で比べるクラスを作る | `record` | なし | `@dataclass` を付ける |
| 番号で比べるクラスを作る | `equals` と `hashCode` を書く | `a.id === b.id` のように比べる（番号がまだないものは、`a === b` で同じ実体かを比べる） | `__eq__` と `__hash__` を書く |

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript にも `==` がありますが、Java の `==` とは違います。**型が違うと、変換してから比べる** ので、`1 == "1"` も `0 == ""` も `true` になります。`===` は変換せず、型が違えば `false` です。ふだんは `===` を使います。オブジェクトどうしなら、`==` も `===` も同じ実体かを比べるので、`==` に変えても中身は比べられません
- JavaScript では、`[1, 2] === [1, 2]` も `{ id: 1 } === { id: 1 }` も `false` です。`orders.includes(order)` や `orders.indexOf(order)` も同じ実体を探すので、番号で探すなら `orders.find(o => o.id === id)` と書きます
- Python の `==` と `is` は、Java とは役割が違います。Python の `==` は Java の `equals` に、`is` は Java の `==` にあたります。広く使われている Python（CPython）では、小さい整数を使い回すので、`is` で数を比べても `True` に見えることがあります。`is` は、`x is None` のように使います
</div>

## 9. 演習

演習は3つです。予想や答えは、記録ファイル `notes/day2.md` に書きます。演習2は、演習1で直した `OrderId` を使うので、順番にやってください。

### 演習1：番号で注文を探すメソッドを直す

1節「どこもおかしく見えないコード」の `findById` と `OrderId` を直します。一覧の注文には、どれも番号が付いていて、探す番号も `null` ではないものとします。

- **ファイル**：`src/main/java/com/example/objmem/day2/OrderId.java` と `OrderFinder.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day2/OrderFinderTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day2.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day2.md` に書きます。
   - `OrderId` は今のクラスのままで、`findById` の `==` だけを `equals` に変えると、画面で入力した番号で見つかりますか。なぜですか
   - 反対に、`OrderId` だけを `record` に変えて、`findById` は `==` のままにすると、見つかりますか。なぜですか
3. `OrderFinderTest` を実行します。4件のうち2件が赤になることを確かめます。
4. `OrderId` を `record` に書き換えます。今のフィールド・コンストラクタ・`value()`・`toString()` は、`record` が用意するので消します。
5. `findById` を、番号の中身で比べるように直します。
6. もう一度 `OrderFinderTest` を実行し、4件すべて緑になれば完成です。
7. `Exercise1Main` をもう一度実行し、どちらの番号でも `A002` の注文が表示されることを確かめます。

### 演習2：同じ注文かどうかを、番号で決める

6節「もう1つのコード：編集した注文を一覧に反映する」の `Order` の `equals` と `hashCode` を直します。

- **ファイル**：`src/main/java/com/example/objmem/day2/Order.java`
- **書き換える場所**：`equals` メソッドの `// TODO: 演習2` の部分と、その下の `hashCode` メソッド
- **テスト**：`src/test/java/com/example/objmem/day2/OrderTest.java`

**手順**

1. まだなら、6節「もう1つのコード：編集した注文を一覧に反映する」の予想と実行結果を、`notes/day2.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day2.md` に書きます。
   - 番号が同じで、明細が違う2つの `Order` は、「同じ注文」と「別の注文」のどちらだと考えますか。なぜですか
   - `equals` を `return o instanceof Order other && Objects.equals(orderId, other.orderId);` と直すと、新規の注文の一覧は何件になりますか。なぜですか
3. `OrderTest` を実行します。演習1を終えていれば、6件のうち4件が赤になります。
4. `equals` と `hashCode` を直します。条件は次のとおりです。
   - 注文番号が同じなら、明細が違っても同じ注文
   - 注文番号が違えば、明細が同じでも別の注文
   - 番号がまだない注文は、自分自身とだけ同じ
   - `equals` で同じになる2つは、`hashCode` も同じ値になる
5. もう一度 `OrderTest` を実行し、6件すべて緑になれば完成です。
6. `Exercise2Main` をもう一度実行し、「編集のあと」も「新規の注文」も2件になることを確かめます。

**ヒント**：「自分自身かどうか」は、`this == o` で調べられます。ここでは、同じ実体かどうかを知りたいので、`==` が正しい比べ方です。`hashCode` は、番号が `null` のときにも例外にならないようにします（`Objects.hashCode(x)` は、`x` が `null` なら `0` を返します）。

### 演習3：何を比べているかを読む

次の (a)〜(f) で、`true` と `false` のどちらが表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day2.md` に、**予想と、その理由**（何と何を比べているか）を書きます。

```java
int number = 1;
String typed = "A00" + number;
String saved = "A001";
System.out.println(typed == saved);        // (a)
System.out.println(typed.equals(saved));   // (b)

Integer x = 100;
Integer y = 100;
System.out.println(x == y);                // (c)

OrderId p = new OrderId("A001");
OrderId q = new OrderId("A001");
OrderId r = p;
System.out.println(p == q);                // (d)
System.out.println(p == r);                // (e)

Long memberNo = 1L;
System.out.println(memberNo.equals(1));    // (f)
```

**手順**

1. (a)〜(f) の予想と理由を、`notes/day2.md` の表に書きます。
2. `Exercise3Main` を実行して、結果を表に書きます。
3. 予想と違っていたものがあれば、理由を考えて記録ファイルに書きます。分からなければ、解答例を見てから書いてかまいません。
4. (a)〜(f) のうち、`true` になったけれど **業務のコードでは使わないほうがよい比べ方** を1つ選び、理由を書きます。

## 10. Day 2 の完了チェック

Day 2 は通常 Day です。次の3つがそろえば完了です。短縮して実施するときは、「この日の要点」を読めば、次の Day に進んでかまいません。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1：**`OrderFinderTest` が4件すべて緑** になった（JUnit で確認）。動かす前の予想と理由・実行結果・予想と違っていた理由と、実装する前の2つの問いの答えも書いてある（講師が確認。予想は外れていてよい）
- 演習2：**`OrderTest` が6件すべて緑** になった（JUnit で確認）。予想と理由・実行結果・予想と違っていた理由と、実装する前の2つの問いの答えも書いてある（講師が確認。予想は外れていてよい）
- 演習3（講師が確認）：(a)〜(f) の **予想と理由・実行結果** と、使わないほうがよい比べ方とその理由が書いてある（予想は外れていてよい）
</div>

## 11. まとめ

{% include figure.html src="day2/summary.svg" alt="Day2のまとめ。1：同じ実体か。== で比べる。矢印の先が同じなら true。null と enum は == でよい。2：中身が同じか（値）。equals で比べる。注文番号などは record にする。String と Integer も equals。3：同じものを表すか（エンティティ）。equals を書き、番号で比べる。明細が違っても同じ注文。番号がなければ、自分とだけ同じ。4：落とし穴。String と Integer は、== でも true になることがある。equals と hashCode は、両方書く。" caption="図2-4　Day 2 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 3 では、「変わるのか」を考えます。変えられないように作ったつもりの注文が、外から変えられてしまうことがあります。
