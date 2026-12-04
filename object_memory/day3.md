---
layout: default
title: "Day 3: 変わるのか：可変と不変"
---
# Day 3: 変わるのか：可変と不変

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 「変わらない」は、**矢印を付け替えられないこと** と、**矢印の先を変えられないこと** に分けて考える
2. クラスが持つリストは、**受け取るときに複製して持ち、返すときは変更できないリストにする**。そうすれば、外から足し引きされない
3. リストを持つときは、**入れ物（リスト）** と **中身（明細など）** のそれぞれについて、どこから変えられるかを確かめる
</div>

## この日のゴール

- 可変と不変の違いを、矢印の図で説明できる
- `final`・`List.copyOf`・`Collections.unmodifiableList` が、それぞれ何を止めるかを説明できる
- クラスが持っているリストを、外から足し引きされないように書ける
- 変更できないリストや `record` でも、何が変わりうるかを説明できる

**準備**：Day 3 の演習は `com.example.objmem.day3` パッケージにあります。「矢印の先を変える」と「矢印を付け替える」の違いは、[Day 1](day1) の4節「仕組み：変数は何を持っているか」で説明しています。

## 1. どこもおかしく見えないコード

注文を表す `Order` です。明細のリストは `private` で、`final` も付いています。明細を足すときは、`addItem` を使います。

```java
public class Order {

    private final String orderId;
    private final List<OrderItem> items;

    public Order(String orderId, List<OrderItem> items) {
        this.orderId = orderId;
        this.items = items;
    }

    public void addItem(OrderItem item) {
        items.add(item);
    }

    public List<OrderItem> getItems() {
        return items;
    }
    // getOrderId は省略
}
```

注文の確認画面では、明細の最後に「送料」の行を足して表示します。

```java
public class ConfirmView {

    public List<OrderItem> rows(Order order) {
        List<OrderItem> rows = order.getItems();
        rows.add(new OrderItem("送料", 1));
        return rows;
    }
}
```

明細が2件の注文を作り、確認画面を2回表示します。お客さまが、確認画面から前の画面に戻り、もう一度確認画面を開いたときにあたります。

```java
List<OrderItem> items = new ArrayList<>();
items.add(new OrderItem("ノート", 2));
items.add(new OrderItem("ペン", 1));
Order order = new Order("A001", items);
System.out.println("注文の明細：" + order.getItems().size() + "件");

ConfirmView view = new ConfirmView();
System.out.println("確認画面（1回目）：" + view.rows(order));
System.out.println("確認画面（2回目）：" + view.rows(order));

System.out.println("注文の明細：" + order.getItems().size() + "件");
```

明細は、`ノート×2` のように「商品名×数量」の形で表示されます。

**動かす前に**、記録ファイル `notes/day3.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を1行ずつ書いてください。

1. 最後の行の「注文の明細」は、何件だと思いますか
2. `items` には `private` と `final` が付いています。`addItem` を呼ばなくても、明細が増えることはあると思いますか

## 2. 動かす

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。結果を `notes/day3.md` の「演習1：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
注文の明細：2件
確認画面（1回目）：[ノート×2, ペン×1, 送料×1]
確認画面（2回目）：[ノート×2, ペン×1, 送料×1, 送料×1]
注文の明細：4件
```

1回目の表示は、正しく見えます。ところが、2回目には **送料が2行** になり、注文の明細も **4件に増えています**。このまま登録すると、送料が商品として注文に入ってしまいます。

`main` でも `ConfirmView` でも、`addItem` は呼んでいません。

</details>

## 3. 矢印の図で見る

なぜその結果になったのかを、図で確かめます。

<details markdown="1">
<summary>実行結果を確かめたら開く：図3-1と、その説明</summary>

{% include figure.html src="day3/leak.svg" alt="注文 A001 の final のフィールド items と、確認画面の変数 rows が、同じ1つのリストを指している。確認画面が rows に足した送料の行が、注文の明細にも入っている。final が止めるのは、items の矢印を付け替えることだけで、矢印の先のリストに足し引きすることは止めない。" caption="図3-1　getItems が返したのは、注文が持っているリストそのもの" %}

- `getItems` は、`items` が持っている **矢印** を返しています。リストは複製されません
- `rows` と `items` は、同じ1つのリストを指しています。`rows.add(…)` は、注文が持っているリストに足しています
- `private` は、`items` という **名前** を外から使えなくするだけです。矢印を渡してしまえば、外からも同じリストに届きます

Day 1 では、メソッドに **渡した** リストが書き換えられました。今度は、メソッドから **受け取った** リストを書き換えています。矢印が渡る向きが違うだけで、起きていることは同じです。

予想と違っていたところを、`notes/day3.md` に書いておきましょう。

</details>

## 4. 仕組み：変わるもの、変わらないもの

### 可変と不変

作ったあとで中身を変えられることを **可変**（mutable）、変えられないことを **不変**（immutable）といいます。

| | 例 | 中身を変えるには |
|---|---|---|
| **可変** | `ArrayList`・`HashMap`・`setQuantity` がある `OrderItem` | `add` や `setQuantity` で、実体そのものを変える |
| **不変** | `String`・`Integer`・`LocalDate` | 変えられない。`toUpperCase()` や `plusDays(1)` は、元の実体を変えずに、**結果を戻り値で返す** |

不変のものは、同じ実体をあちこちから指していても、困りません。誰も変えられないからです。困るのは、**可変のものを、知らないうちに共有しているとき** です。

### final が止めるのは、付け替えだけ

```java
final List<String> names = new ArrayList<>();
names = new ArrayList<>();   // コンパイルエラー：矢印の付け替えはできない
names.clear();               // できる：矢印の先のリストは変えられる
```

`final` は、変数の矢印を付け替えられないようにします。矢印の先の実体が可変なら、中身は変えられます。「`final` が付いているから変わらない」と言えるのは、`int` などの値か、矢印の先が不変のときだけです。

### 変更できないリスト

Java には、足し引きしようとすると例外（`UnsupportedOperationException`）になるリストがあります。

| 作り方 | できるもの | 元のリストに、あとで足すと |
|---|---|---|
| `List.of("ノート", "ペン")` | 並べた要素を入れた、変更できないリスト | （元のリストはない） |
| `List.copyOf(base)` | `base` の要素を入れた、変更できないリスト | 変わらない |
| `stream().toList()` | 流れてきた要素を入れた、変更できないリスト | 変わらない |
| `Collections.unmodifiableList(base)` | `base` を **のぞくための、変更できない窓口** | **増えて見える** |

最後の1つだけ、性質が違います。

{% include figure.html src="day3/view-and-copy.svg" alt="上：Collections.unmodifiableList(base) が返す view は、元のリストをのぞく窓口。view からは足し引きできないが、base にペンを足すと、view から見ても増えている。下：List.copyOf(base) が返す copy は、その時点の要素を入れた、変更できない別のリスト。base に足しても、copy は1件のまま。" caption="図3-2　unmodifiableList は元のリストの見え方、copyOf は別のリスト" %}

`unmodifiableList` は、要素を別のリストに入れ直しません。受け取った側からは変えられませんが、元のリストが変われば、見えるものも変わります。

`List.copyOf(base)` は、`base` が足し引きできるリストなら、図3-2 のように別のリストを作ります。`base` がすでに `List.of` などで作った変更できないリストなら、複製せずに同じリストを返すことがあります。どちらも変えられないので、共有していても困りません。

`List.of` と `List.copyOf` は、要素に `null` があると `NullPointerException` になります。

### Map の中のリストも、1つの実体

`Map<String, List<String>>` のように、値がリストの `Map` でも、`get` で返ってくるのは矢印です。

```java
Map<String, List<String>> productsByOrder = new HashMap<>();
productsByOrder.put("A001", new ArrayList<>(List.of("ノート")));

List<String> products = productsByOrder.get("A001");
products.add("ペン");
System.out.println(productsByOrder);   // {A001=[ノート, ペン]}
```

`put` し直さなくても、`Map` の側から見て増えています。わざと使うこともある書き方ですが、`get` したリストを加工して画面に出すつもりなら、1節の `ConfirmView` と同じ問題になります。

## 5. 直す：外から変えられないようにする

### 入口と出口で、矢印を切る

リストを持つクラスには、外と矢印がつながる場所が2つあります。**受け取るとき**（コンストラクタや setter）と、**返すとき**（getter）です。演習1とは別の例で見てみましょう。会議の参加者を持つ `Meeting` です。

```java
// 悪い例：受け取ったリストをそのまま持ち、そのまま返している
public class Meeting {

    private final List<String> members;

    public Meeting(List<String> members) {
        this.members = members;
    }

    public List<String> getMembers() {
        return members;
    }
}
```

```java
// 良い例：受け取るときも返すときも、外とは別のリストにする
public class Meeting {

    private final List<String> members;

    public Meeting(List<String> members) {
        this.members = new ArrayList<>(members);   // 自分専用のリストに入れ直す
    }

    public void join(String member) {
        members.add(member);                       // 足し引きするのは、このクラスのメソッドからだけ
    }

    public List<String> getMembers() {
        return List.copyOf(members);               // 変更できない、別のリストを返す
    }
}
```

- **受け取るとき** に複製しないと、渡した側があとでリストに足したときに、会議の参加者も増えます
- **返すとき** に `List.copyOf` を使うと、受け取った側が `add` した **その場で例外** になります。知らないうちに変わるよりも、まちがいにすぐ気づけます

このように、外と矢印を共有しないように複製することを、**防御的コピー** といいます。

### 作ったあとで変えないなら、最初から変更できないリストで持つ

参加者を途中で足さないなら、`join` も `ArrayList` も要りません。コンストラクタで `List.copyOf` に入れれば、返すときはそのまま返せます。`record` なら、次のように書けます。

```java
public record Meeting(String title, List<String> members) {

    public Meeting {
        members = List.copyOf(members);   // 受け取った値を、フィールドに入る前に置き換える
    }
}
```

`public Meeting { … }` は、`record` だけで使える、引数の並びを省いたコンストラクタです。ここで引数の変数に代入した値が、フィールドに入ります。

`record` には setter がなく、フィールドは `final` です。ただし、**`List.copyOf` を書かなければ、受け取ったリストをそのまま持ちます**。`record` にしただけでは、リストは守られません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **getter で `new ArrayList<>(members)` を返せば十分だと思う**：外からは変えられなくなりますが、受け取った側の `add` は成功します。「参加者を足したつもりなのに、足されていない」というまちがいに気づけません。足し引きさせたくないなら、`List.copyOf` で返します
- **getter だけを直して、コンストラクタを直し忘れる**：受け取ったリストをそのまま持っていると、渡した側とつながったままです
- **不変のものの「変えるメソッド」の戻り値を捨てる**：`name.trim();` と書いただけでは、`name` は変わりません。`name = name.trim();` と、戻り値を受け取ります
</div>

## 6. 変更できないリストの、中の明細は変わるか <span class="sec-core">★重点</span>

この節は、Day 4 で「どこまで深く複製するか」を決めるときの前提になります。

### コードを読んで、予想する

`List.copyOf(original)` は、`original` の要素を入れた、**変更できないリスト** を作ります。足し引きしようとすると、例外（`UnsupportedOperationException`）になります。

```java
List<OrderItem> original = new ArrayList<>();
original.add(new OrderItem("ノート", 2));
original.add(new OrderItem("ペン", 1));

List<OrderItem> copied = List.copyOf(original);
// ここで copied.add(…) をすると、例外になる（Exercise2Main では、それも確かめている）

copied.get(0).setQuantity(5);
System.out.println("copied：" + copied);
System.out.println("original：" + original);
```

`OrderItem` は、商品名と数量を持つ、注文の明細1行です。`setQuantity` で数量を変えられます。

**動かす前に**、`notes/day3.md` の「演習2：予想」に、次の予想と理由を書いてください。

- `copied` と `original` のノートの数量は、それぞれいくつと表示されると思いますか（例外になると思ったら、そう書く）

### 動かす

予想を書いたら、`Exercise2Main` を実行します。結果を `notes/day3.md` の「演習2：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
copied には足せない
copied：[ノート×5, ペン×1]
original：[ノート×5, ペン×1]
```

`copied` には足せないのに、**中の明細の数量は変えられました**。しかも、`original` から見ても `5` になっています。

</details>

### 図で見る

なぜその結果になったのかを、図で確かめます。

<details markdown="1">
<summary>実行結果を確かめたら開く：図3-3と、その説明</summary>

{% include figure.html src="day3/shallow.svg" alt="変数 original は元のリストを、変数 copied は List.copyOf で作った変更できないリストを指している。2つのリストは別の実体だが、欄から出る矢印は、どちらも同じ明細（ノートとペン）を指している。copied から取り出したノートの数量を 2 から 5 に変えると、明細は1つずつしかないので、original から見ても 5 になっている。" caption="図3-3　入れ物は別でも、中の明細は同じ実体" %}

リストの欄に入っているのは、明細そのものではなく、明細を指す矢印です（図3-1 と図3-2 では、この矢印を省いて、欄の中に中身を書いていました）。`List.copyOf` が複製するのは **矢印の並び** で、明細は複製しません。

| やること | `copied` でできるか | 何が変わるか |
|---|---|---|
| `copied.add(…)`・`copied.remove(0)` | できない（例外） | 矢印の並び（入れ物） |
| `copied.get(0).setQuantity(5)` | **できる** | 矢印の先の明細（中身） |

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
**「変わらない」と言えるのは、入れ物が変更できず、中身も不変のときです。** `List.copyOf(…)` に入れた `String` は変わりません。可変の `OrderItem` を入れたときは、入れ物は変わらなくても、中身は変わります。`final` も `record` も同じで、守るのは自分が持っている矢印までです。矢印の先が可変なら、変えられます。
</div>

</details>

### 確認の問い

`notes/day3.md` の「演習2：確認の問い」に、答えと理由を書いてください。**図3-3 のような矢印を思い浮かべて**、どの実体が変わるのかを書きます。

1. `Order` の `getItems()` が、`return List.copyOf(items);` と書いてあるとします。`order.getItems().get(0).setQuantity(5)` を実行すると、注文が持っている明細の数量はどうなりますか
2. `record Cart(String memberId, List<OrderItem> items)` のコンストラクタで、`items = List.copyOf(items);` としました。このカートを作ったあとで、変えられるものと、変えられないものは何ですか

## 7. フレームワークでは

使ったことがないものは、「そういう場面がある」と知っておけば十分です。

| 場面 | 何が起きるか | 気をつけること |
|---|---|---|
| Spring MVC（画面からの要求を受け取るフレームワーク）の、入力フォームを受け取るクラス | 空のオブジェクトを作り、setter で値を入れていく作りがよく使われる。可変になる | フォームをそのまま、ほかの処理に渡し続けない。必要な値を取り出して、業務のクラスに入れ直す |
| Spring Boot（Spring のアプリを簡単に作るための仕組み）の設定値を、`record` で受け取る | setter がないので、起動したあとに設定値の矢印が付け替わることはない | リストを持つなら、コンストラクタで `List.copyOf` に入れておく |
| MyBatis（SQL の結果をオブジェクトにするフレームワーク）で、注文と明細をまとめて読み込む | すでにリストが入っていれば、getter で取り出したリストに、明細を足していく | getter が `List.copyOf` を返すクラスを、そのまま読み込み先にすると、足すところで例外になることがある。読み込み用のクラスと、業務のクラスを分ける |

フレームワークが値を入れるクラスは、可変にせざるを得ないことがあります。**可変のまま使う範囲を狭くする** のが、現実的な直し方です。

## 8. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 変数の付け替えを止める | `final` | `const` | なし（`Final` と書いても、実行するときには止まらない） |
| 変更できないリストを作る | `List.copyOf(a)` | `Object.freeze([...a])` | `tuple(a)` |
| 変更できないクラスを作る | `record` | `Object.freeze(obj)` | `@dataclass(frozen=True)` |
| 中身まで変わらないか | 中身が不変のときだけ | 中身が不変のときだけ | 中身が不変のときだけ |

最後の行は、どの言語でも同じです。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `const` は、Java の `final` と同じで、付け替えを止めるだけです。`const items = []` でも、`items.push(x)` はできます
- JavaScript の `Object.freeze` は、1段目だけを変更できなくします。`Object.freeze([{ quantity: 2 }])` の中のオブジェクトの `quantity` は、変えられます
- Python の `def add(item, items=[])` の `[]` は、関数を **定義したときに1回だけ** 作られます。`items` を渡さずに呼ぶと、前の呼び出しで足したものが残っています。`items=None` としておき、関数の中で `[]` を作ります
</div>

## 9. 演習

演習は3つです。演習2は<span class="sec-core">★重点</span>で、短縮して実施するときも必ずやります。予想や答えは、記録ファイル `notes/day3.md` に書きます。

### 演習1：注文の明細を、外から変えられないようにする

1節「どこもおかしく見えないコード」の `Order` と `ConfirmView` を直します。

- **ファイル**：`src/main/java/com/example/objmem/day3/Order.java` と `ConfirmView.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day3/OrderTest.java` と `ConfirmViewTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day3.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day3.md` に書きます。
   - `getItems` を `return new ArrayList<>(items);` と直すと、注文の明細は増えなくなりますか。受け取った側が `add` したとき、まちがいに気づけますか
   - `getItems` を `return Collections.unmodifiableList(items);` と直したとします。`getItems` でリストを受け取ったあとに `addItem` を呼ぶと、受け取っていたリストはどうなりますか
3. `OrderTest` を実行します。5件のうち4件が赤になることを確かめます。
4. `Order` のコンストラクタと `getItems` を直します。条件は次のとおりです。
   - 注文を作ったあとで、渡した側がリストに足し引きしても、注文の明細は変わらない
   - `getItems` で受け取ったリストに、足し引きや入れ替え（`add`・`remove`・`set`）をしようとすると、例外（`UnsupportedOperationException`）になる
   - `getItems` で受け取ったリストは、あとで `addItem` しても変わらない
   - `addItem` では、これまでどおり明細を足せる。変更できないリストを渡して作った注文でも、足せる
   - コンストラクタに渡されるリストと、`addItem` に渡される明細は、`null` ではないものとする。リストに `null` の要素も入っていない
5. もう一度 `OrderTest` を実行し、5件すべて緑になることを確かめます。
6. `ConfirmView` はまだ直さずに、`Exercise1Main` を実行します。例外が出るので、`at com.example.objmem.day3` で始まる行のうち **一番上の行** を見て、どのクラスの何行目で起きたかを `notes/day3.md` に書きます。
7. `ConfirmView` の `rows` を、注文の明細とは別のリストに送料を足すように直します。
8. `ConfirmViewTest` を実行し、2件すべて緑になれば完成です。`Exercise1Main` をもう一度実行し、2回とも送料が1行で、最後の「注文の明細」が2件になることも確かめます。

### 演習2：入れ物と中身を区別する <span class="sec-core">★重点</span>

6節「変更できないリストの、中の明細は変わるか」の、予想・実行結果・確認の問いを、`notes/day3.md` に書きます。書き換えるコードはありません。演習1をやっていなくても、できます。

1. 「コードを読んで、予想する」の予想と理由を書きます。
2. `Exercise2Main` を実行して、結果を書きます。予想と違っていたら、図3-3 を見て理由を書きます。
3. 「確認の問い」の2つに答えます。

### 演習3：変わるかどうかを読む

次の (a)〜(e) で何が表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day3.md` に、**予想と、その理由** を書きます。

```java
// (a)
final List<String> names = new ArrayList<>();
names.add("ノート");
names.add("ペン");
System.out.println(names.size() + "件");

// (b)
List<String> base = new ArrayList<>(List.of("ノート", "ペン", "定規"));
List<String> view = Collections.unmodifiableList(base);
List<String> copy = List.copyOf(base);
base.clear();
System.out.println("view は " + view.size() + "件、copy は " + copy.size() + "件");

// (c) record Cart(String memberId, List<String> products) { }
List<String> products = new ArrayList<>(List.of("ノート"));
Cart cart = new Cart("M001", products);
products.add("ペン");
System.out.println(cart.products().size() + "件");

// (d)
LocalDate date = LocalDate.of(2026, 4, 1);
date.plusDays(1);
System.out.println(date);

// (e)
Map<String, List<String>> productsByOrder = new HashMap<>();
productsByOrder.put("A001", new ArrayList<>(List.of("ノート")));
List<String> found = new ArrayList<>(productsByOrder.get("A001"));
found.add("ペン");
productsByOrder.get("A001").add("定規");
productsByOrder.getOrDefault("A002", new ArrayList<>()).add("消しゴム");
System.out.println(productsByOrder);
```

(e) の `getOrDefault(キー, 代わりの値)` は、キーがあればその値を、なければ「代わりの値」を返すメソッドです。

**手順**

1. (a)〜(e) の予想と理由を、`notes/day3.md` の表に書きます。
2. `Exercise3Main` を実行して、結果を表に書きます。
3. 予想と違っていたものがあれば、理由を図で確かめて、記録ファイルに書きます。

<div class="callout" markdown="1">
**演習を終えたら（参考図書）**：『良いコード/悪いコードで学ぶ設計入門』（仙塲大也、技術評論社。改訂新版）の 4.2「可変がもたらす意図せぬ影響」と 4.3「不変と可変の取り扱い方針」を読むと、可変のものを使い回して起きる問題を、別の例で復習できます。
</div>

## 10. Day 3 の完了チェック

Day 3 は通常 Day です。次の3つがそろえば完了です。短縮して実施するときは、「この日の要点」と、6節「変更できないリストの、中の明細は変わるか」を読み、★の項目だけで完了です。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1：**`OrderTest` が5件、`ConfirmViewTest` が2件、すべて緑** になった（JUnit で確認）。動かす前の予想と理由・実行結果・予想と違っていた理由、実装する前の2つの問いの答え、例外が起きた場所も書いてある（講師が確認。予想は外れていてよい）
- ★ 演習2（講師が確認）：**予想と理由・実行結果** と、**確認の問い2つの答えと理由** が書いてある（予想は外れていてよい）
- 演習3（講師が確認）：(a)〜(e) の **予想と理由・実行結果** が書いてある（予想は外れていてよい）
</div>

## 11. まとめ

{% include figure.html src="day3/summary.svg" alt="Day3のまとめ。1：final は、矢印の付け替えを止めるだけ。矢印の先のリストには足せる。2：変更できないリストは、足し引きすると例外になる。copyOf は別のリスト、unmodifiableList は元のリストの見え方。3：外から変えられないようにするには、受け取ったリストは複製して持ち、List.copyOf で返す。明細を足し引きできるのは、addItem などからだけになる。4：落とし穴。入れ物を変えられなくても、中の明細は変えられる。record も同じ。明細の複製は Day4。" caption="図3-4　Day 3 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 4 では、中身まで含めて別のものにしたいときの「複製」を考えます。6節で見た明細の数量を、もう一度使います。
