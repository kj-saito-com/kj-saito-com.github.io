---
layout: default
title: "Day 1: 変数は何を持っているか：値と参照"
---
# Day 1: 変数は何を持っているか：値と参照

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. `int` の変数は値そのものを、`Order` や `List` の変数は **参照**（実体を指す矢印）を持っている
2. 変数が何を持っているかが分かると、代入や引数で何が渡されるかを、矢印の図に描ける
3. 「矢印の先を変える」と「矢印を付け替える」を区別すると、変更がどこまで見えるかを予想できる
</div>

## この日のゴール

- 変数・参照・実体の関係を、矢印の図に描ける
- 「矢印の先を変える」と「矢印を付け替える」の違いを説明できる
- `null` が何を表すか、なぜ `NullPointerException` が起きるかを説明できる
- 変更がどこまで見えるかを予想し、思わぬところまで変わらないように直せる

**準備**：[演習の準備](setup)を済ませ、Eclipse に `object-memory-exercises` を取り込んでおきます。Day 1 の演習は `com.example.objmem.day1` パッケージにあります。図の色や矢印の意味は「[図の読み方](guide#legend)」にあります。

## 1. どこもおかしく見えないコード <span class="sec-core">★重点</span>

注文の一覧から、割引対象の注文（5,000円以上）だけを抜き出すメソッドです。

```java
public List<Order> selectTargets(List<Order> orders) {
    orders.removeIf(order -> order.getAmount() < DISCOUNT_MIN_AMOUNT);
    return orders;
}
```

`removeIf` は、条件に合う要素をリストからまとめて取り除くメソッドです。`DISCOUNT_MIN_AMOUNT` は `5000` なので、5,000円に届かない注文を取り除き、残った注文を返しています。

呼び出す側は、次のようになっています。注文は4件あり、金額は 3,000円・8,000円・12,000円・1,500円です。

```java
List<Order> orders = new ArrayList<>();
orders.add(new Order("A001", 3000));
orders.add(new Order("A002", 8000));
orders.add(new Order("A003", 12000));
orders.add(new Order("A004", 1500));

DiscountSelector selector = new DiscountSelector();
List<Order> targets = selector.selectTargets(orders);

System.out.println("割引対象：" + targets.size() + "件");
System.out.println("注文一覧：" + orders.size() + "件");
System.out.println("注文一覧の合計：" + total(orders) + "円");   // total は、金額を合計するメソッド
```

**動かす前に**、記録ファイル `notes/day1.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を1行ずつ書いてください。

1. `selectTargets` を呼び出したあと、`main` の `orders`（注文一覧）は何件だと思いますか
2. `main` の `orders` と、`selectTargets` の `orders` は、同じリストを指していると思いますか

## 2. 動かす <span class="sec-core">★重点</span>

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。結果を `notes/day1.md` の「演習1：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
受け付けた注文：4件
割引対象：2件
注文一覧：2件
注文一覧の合計：20000円
```

割引対象の2件は、正しい結果です。ところが、**注文一覧まで2件に減っています**。合計も、4件分の 24,500円ではなく 20,000円です。

`main` には、`orders` から注文を取り除く行はありません。それなのに減っています。

</details>

## 3. 矢印の図で見る <span class="sec-core">★重点</span>

なぜその結果になったのかを、図で確かめます。

<details markdown="1">
<summary>実行結果を確かめたら開く：図1-1と、その説明</summary>

{% include figure.html src="day1/shared-list.svg" alt="上（removeIf の前）：main の変数 orders と、selectTargets の引数 orders が、同じ1つのリストを指している。リストには4つの欄があり、注文 A001・A002・A003・A004 を指している。下（removeIf の後）：リストの欄が A002 と A003 の2つに減った。リストは1つしかないので、main の orders からたどっても2件になっている。" caption="図1-1　2つの orders は、同じ1つのリストを指している" %}

- `main` の `orders` と `selectTargets` の `orders` は、**別々の変数** です
- けれども、2つの変数から出ている矢印は、**同じ1つのリスト** を指しています
- `removeIf` は、矢印の先のリストを書き換えます。リストは1つしかないので、`main` から見ても2件になります

メソッドに渡したとき、リストは複製されていませんでした。渡されたのは **矢印** だけです。

図1-1の①から②への変化と、そのあとの `return`・`targets` への代入を、1手ずつ追ってみましょう。

{% include shared-list-trace.html %}

予想と違っていたところを、`notes/day1.md` に書いておきましょう。予想が当たった人は、「同じリストを指しているから」という理由まで合っていたかを確かめてください。

</details>

## 4. 仕組み：変数は何を持っているか <span class="sec-core">★重点</span>

### 値と参照

Java の変数が持っているものは、型によって2種類に分かれます。

| 変数の型 | 変数が持っているもの | 例 |
|---|---|---|
| **基本型**（プリミティブ型。`int`・`long`・`double`・`boolean` など8種類） | **値** そのもの | `int amount` には `3000` が入る |
| **参照型**（クラス・インタフェース・配列など、基本型以外のすべて） | **参照**（実体がどこにあるかを指すもの） | `Order order` には、注文を指す矢印が入る |

**実体** は、`new` などで作られた、オブジェクトそのものです。この教材では、参照を **矢印** で描きます。

入門書では、変数を「値を入れる箱」と習うことがよくあります。`int` ならそのとおりですが、`Order` や `List` では、箱に入っているのは実体ではなく、実体を指す矢印です。

### 代入は、変数の中身をコピーする

`b = a` と書くと、`a` が持っているものが `b` にコピーされます。見た目は同じ `=` でも、コピーされるものが違います。

{% include figure.html src="day1/value-and-ref.svg" alt="上：int a = 3000; int b = a; と書くと、b には 3000 という値がコピーされる。b を 3500 にしても a は 3000 のまま。下：Order a に注文 A001 を入れて Order b = a; と書くと、b には参照（矢印）がコピーされる。注文の実体は1つのままで、a と b は同じ注文を指す。b.setAmount(3500) をすると、a からたどっても 3,500円になっている。" caption="図1-2　int は値が、Order は矢印がコピーされる" %}

```java
int a = 3000;
int b = a;          // 3000 という値がコピーされる
b = 3500;
System.out.println(a);               // 3000

Order x = new Order("A001", 3000);
Order y = x;        // 矢印がコピーされる。注文は増えない
y.setAmount(3500);
System.out.println(x.getAmount());   // 3500
```

### 引数で渡すのも、コピー

メソッドの引数も、代入と同じです。呼び出すと、渡した変数の中身が、引数の変数に **コピー** されます。参照型なら、コピーされるのは矢印です。これを「**参照の値を渡す**」（値渡し）といいます。

矢印がコピーなので、メソッドの中で何をするかによって、呼び出し元から見える結果が変わります。

{% include figure.html src="day1/pass-reference.svg" alt="上：メソッドの中で order.setAmount(0) をすると、矢印の先の注文が変わる。呼び出し元の order も同じ注文を指しているので、0円に見える。下：メソッドの中で order = new Order(…) をすると、メソッドの中の order の矢印だけが、新しい注文 B001 に付け替わる。呼び出し元の order は、元の注文 A001 を指したまま。" caption="図1-3　矢印の先を変えると届き、矢印を付け替えても届かない" %}

| やること | コードの形 | 呼び出し元から見えるか |
|---|---|---|
| **矢印の先を変える** | `order.setAmount(0)`・`orders.add(…)`・`orders.removeIf(…)` | **見える**（同じ実体を指しているため） |
| **矢印を付け替える** | `order = new Order(…)`・`orders = new ArrayList<>()` | 見えない（付け替わるのは、メソッドの中の変数だけ） |

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
コードを読むときは、次の2つを区別します。

- **`変数名.メソッド(…)`** は、矢印の先の実体に働きかける
- **`変数名 = …`**（メソッドの中で宣言した変数や引数への代入）は、その変数の矢印を付け替える。実体は変わらない

気をつけることが2つあります。

- `変数名.メソッド(…)` が、いつも実体を変えるわけではありません。`getAmount()` や `size()` は読むだけです。**実体を変えるメソッドかどうか** を、メソッドごとに確かめます
- **フィールドへの代入は、実体を変えます。** フィールドは実体の中にあるためです。`setAmount` の中の `this.amount = amount;` は、`=` を使っていますが、注文そのものの金額を変えています
</div>

### null は、どこも指していない

参照型の変数には、`null` を入れられます。`null` は、**どの実体も指していない**（矢印がない）ことを表します。

{% include figure.html src="day1/null-ref.svg" alt="変数 order は注文 A001 を指しているので、order.getAmount() は 3000 を返す。変数 found には null が入っていて、どの注文も指していない。found.getAmount() は、矢印の先の注文に金額を聞く操作なので、矢印がないと NullPointerException になる。" caption="図1-4　null には矢印がない" %}

`found.getAmount()` は「矢印の先の注文に、金額を聞く」という意味です。矢印がなければ聞く相手がいないので、`NullPointerException` が起きます。例外のメッセージを読むと、何が `null` だったかが分かります。たとえば、次のように表示されます。

```
Cannot invoke "com.example.objmem.day1.Order.getAmount()" because "found" is null
```

コンパイルの設定によっては、`found` の部分が `<local1>` のような表示になることもあります。そのときは、例外が起きた行番号から変数を探します。

`null` と、**空のリスト** は別のものです。空のリストには矢印の先にリストの実体があるので、`size()` を呼べば `0` が返ります。

```java
List<Order> empty = new ArrayList<>();
System.out.println(empty.size());     // 0

List<Order> nothing = null;
System.out.println(nothing.size());   // NullPointerException
```

そのため、一覧を返すメソッドでは、0件のときに `null` ではなく **空のリスト** を返すのがふつうです。呼び出す側が、毎回 `null` かどうかを確かめずに済みます。

<div class="callout" markdown="1">
**もっと知りたい人へ**：メソッドの中で宣言した変数（ローカル変数）は、メソッドの呼び出しごとに用意される **スタック** という場所に、`new` で作った実体は **ヒープ** という場所に置かれる、と説明されます。矢印の図では、左側の変数がスタック、右側の実体がヒープにあたります。メモリのしくみを1つ下の層から知りたい人は、『プログラムはなぜ動くのか 第3版』（矢沢久雄、日経BP）を読んでみてください。
</div>

## 5. 直す：受け取ったリストを変えない <span class="sec-core">★重点</span>

### 何がいけなかったのか

`selectTargets` という名前からは、「選ぶ」ことは分かっても、「渡したリストから取り除く」ことは分かりません。呼び出す側は、注文一覧がそのまま残っていると思って、続きの処理を書きます。

業務のコードでは、一覧を渡す場所と、件数がおかしいと気づく場所が、別のクラスや別の画面になることもあります。**原因と結果が離れている** ので、なかなか見つかりません。

### 新しいリストを作って返す

直し方は、**新しいリストを作り、必要なものだけを入れて返す** ことです。演習1とは別の例で見てみましょう。会員名の一覧から、空の名前を除いた一覧を作ります。

```java
// 悪い例：渡された names から取り除いている
static List<String> withoutBlank(List<String> names) {
    names.removeIf(name -> name.isBlank());
    return names;
}
```

```java
// 良い例：新しいリストを作り、残すものだけを入れる。names は変えない
static List<String> withoutBlank(List<String> names) {
    List<String> result = new ArrayList<>();
    for (String name : names) {
        if (!name.isBlank()) {
            result.add(name);
        }
    }
    return result;
}
```

`selectTargets` も同じように直すと、図は次のように変わります。

{% include figure.html src="day1/new-list.svg" alt="main の orders は、元のリスト（4件）を指したまま。main の targets は、新しいリスト（2件）を指す。新しいリストの2つの欄は、元のリストと同じ注文 A002 と A003 を指している。リストは2つになったが、注文の実体は4つのままで、複製されていない。" caption="図1-5　新しいリストを作っても、注文は増えない" %}

リストは2つに分かれたので、片方に足し引きしても、もう片方は変わりません。一方、**注文そのものは複製されていません**。2つのリストは、同じ注文 A002 と A003 を指しています。割引対象を抜き出すだけなら、これで十分です。注文まで複製する必要があるのはどんなときかは、Day 4 で扱います。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **別の変数に入れれば、複製したことになると思う**：`List<Order> copy = orders;` は、矢印のコピーです。リストは1つのままなので、`copy.removeIf(…)` をすると `orders` から見ても減っています
- **並べ替えは「変更」ではないと思う**：`orders.sort(…)` は、渡されたリストの順番を書き換えます。呼び出し元の一覧も、並び順が変わります
- **メソッドの中で、引数に新しいリストを代入して結果を返したつもりになる**：`orders = new ArrayList<>(…);` は、メソッドの中の矢印を付け替えるだけです。呼び出し元に届けるには、`return` で返します
</div>

### 書き換えるメソッドを作るとき

受け取ったリストを書き換えること自体が、いつもまちがいというわけではありません。「この一覧からキャンセル分を取り除く」のように、書き換えることが目的のメソッドもあります。そのときは、**書き換えることが呼び出す側に伝わる** ようにします。

- 名前を `removeCancelled` のように、変えることが分かるものにする
- 戻り値を `void` にして、「渡したリストが変わる」ことをはっきりさせる
- Javadoc に「渡された `orders` を書き換える」と書く

どちらにするか決まっていなければ、まず「受け取ったものは変えず、新しいリストを返す」を選びます。

## 6. フレームワークでは

参照の話は、フレームワークを使っても変わりません。フレームワークの中でも、渡されるのは矢印です。Spring を使ったことがない人は、「そういう場面がある」と知っておけば十分です。

| 場面 | 何が渡されるか | 気をつけること |
|---|---|---|
| Controller（画面からの要求を受け取るクラス）から Service（業務の処理をするクラス）に、一覧を渡す | リストの参照。Spring が複製することはない | Service の中で `removeIf` や `sort` をすると、Controller が持っている一覧も変わる |
| `model.addAttribute("orders", orders)` で、画面に一覧を渡す | リストの参照 | 渡した **あとで** `orders` に足し引きすると、画面に出る内容も変わる |
| MyBatis（SQL の結果をオブジェクトにするフレームワーク）で、同じトランザクション（ひとまとまりの DB 処理）の中で、同じ検索を2回する | 既定の設定では、1回目の結果がキャッシュ（取っておいた結果）に残り、2回目も **同じリストの参照** が返ることがある | 1回目のリストを書き換えると、2回目の結果も変わって見える。MyBatis の公式ドキュメントも、返ってきたオブジェクトを書き換えないように勧めている |

3つ目は、「DB から取り直したのに、件数が減っている」という、原因が分かりにくい不具合になります。「受け取ったリストは変えない」を習慣にしていれば、避けられます。

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 値をそのまま持つもの | 基本型（`int` など） | プリミティブ（数値・文字列・真偽値など） | なし（数値も含めて、すべてオブジェクトへの参照。数値や文字列は中身を変えられないので、値のように扱える） |
| 引数で渡るもの | 変数の中身のコピー | 変数の中身のコピー | 参照のコピー |
| どこも指していない | `null` | `null`（値がまだないことを表す `undefined` もある） | `None` |
| 渡されたリストから取り除く（元が変わる） | `removeIf(…)` | `splice(…)` | `remove(x)`・`del a[i]` |
| 条件に合うものだけの、新しいリストを作る | 新しい `ArrayList` に入れる | `filter(…)` | `[x for x in a if …]` |
| 並べ替える（元が変わる） | `list.sort(…)` | `sort(…)` | `a.sort()` |
| 並べ替えた、新しいリストを作る | 複製してから `sort` | `toSorted(…)` | `sorted(a)` |

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `sort()` は、並べ替えた配列を **返しますが、元の配列も並べ替えます**。`const sorted = orders.sort(…)` と書くと、新しい配列ができたように見えて、`sorted` と `orders` は同じ配列を指しています
- Python のリストでは、`a += [x]` と `a = a + [x]` の動きが違います。`+=` は矢印の先のリストに足すので、同じリストを指すほかの変数からも見えます。`a = a + [x]` は新しいリストを作り、`a` の矢印を付け替えます
</div>

## 8. 演習

演習は2つです。演習1は<span class="sec-core">★重点</span>で、短縮して実施するときも必ずやります。予想や答えは、記録ファイル `notes/day1.md` に書きます。

### 演習1：割引対象を抜き出すメソッドを直す <span class="sec-core">★重点</span>

1節「どこもおかしく見えないコード」の `selectTargets` を直します。

- **ファイル**：`src/main/java/com/example/objmem/day1/DiscountSelector.java`
- **書き換える場所**：`selectTargets` メソッドの `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day1/DiscountSelectorTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day1.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day1.md` に書きます。
   - `List<Order> targets = orders;` と別の変数に入れてから、`targets.removeIf(…)` をしても直りません。なぜですか
   - 新しいリストを作って返すように直したとします。`main` の `orders` と `targets` は、それぞれどのリストを指し、そのリストはどの注文を指しますか。`変数 → リスト → 注文` の形で、矢印を書いてください。そのうえで、`targets` から注文を1件取り出し、`setAmount` で金額を変えると、`orders` からたどった金額はどうなるかを、矢印を使って説明してください
3. `DiscountSelectorTest` を実行します。4件のうち、`割引対象（5,000円以上）の注文だけを、元の順番で返す` は最初から緑で、残りの3件が赤になることを確かめます。戻り値だけを見ていると、この問題には気づけません。
4. `selectTargets` を直します。条件は次のとおりです。
   - 渡された `orders` は変えない（件数も、中身も、順番も）
   - あとで `orders` に足し引きしても、返したリストは変わらない（逆も同じ）
   - リストに入れる注文は、元と同じ注文にする（注文は複製しない）
5. もう一度 `DiscountSelectorTest` を実行し、4件すべて緑になれば完成です。
6. `Exercise1Main` をもう一度実行し、注文一覧が4件、合計が 24,500円になることを確かめます。

**発展**：別の書き方でも書いてみてください（ヒント：リストを複製してから `removeIf` する方法と、`stream` を使う方法があります）。

### 演習2：コードを読んで、矢印を追う

次の (a)〜(e) で何が表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day1.md` に、**予想と、その理由**（どの変数が、何を指しているか）を書きます。紙に矢印の図を描きながら考えてください。

```java
// (a)
static void addFee(int amount) {
    amount = amount + 500;
}

int amount = 3000;
addFee(amount);
System.out.println(amount);

// (b)
static void addFeeToOrder(Order order) {
    order.setAmount(order.getAmount() + 500);
}

Order order = new Order("A001", 3000);
addFeeToOrder(order);
System.out.println(order.getAmount());

// (c)
static void replace(Order order) {
    order = new Order("B001", 9000);
}

Order order = new Order("A001", 3000);
replace(order);
System.out.println(order.getOrderId());

// (d)
List<Order> x = new ArrayList<>();
x.add(new Order("A001", 3000));
List<Order> y = x;
y.add(new Order("A002", 8000));
y = new ArrayList<>();
System.out.println("x は " + x.size() + "件、y は " + y.size() + "件");

// (e)
Order first = new Order("A001", 3000);
Order second = first;
first = null;
System.out.println(second.getAmount());   // (e-1)
System.out.println(first.getAmount());    // (e-2)
```

**手順**

1. (a)〜(e) の予想と理由を、`notes/day1.md` の表に書きます。(e) は2行あるので、(e-1) と (e-2) に分けて書きます。例外が起きると思ったら、例外の名前を書きます。
2. (d) は、最後の行まで実行したときの矢印の図も描きます。紙に描いて講師に見せるか、記録ファイルに「変数 → 実体」の形で書きます。
3. `Exercise2Main` を実行して、結果を表に書きます。書けたら、下の「実行したあとに開く」を開きます。
4. 予想と違っていたものがあれば、理由を図で確かめて、記録ファイルに書きます。

<details markdown="1">
<summary>実行したあとに開く：結果の見方</summary>

最後の (e-2) で `NullPointerException` が出て、プログラムが途中で終わったように見えるのは、**正しい動き** です。(a) から (e-1) までの5行が、その前に表示されていることを確かめてください。
</details>

## 9. Day 1 の完了チェック

次の項目がそろえば、Day 1 は完了です。短縮して実施するときは、★の項目だけで完了です。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- ★ 演習1（講師が確認）：**動かす前の予想と理由・実行結果・予想と違っていた理由** が `notes/day1.md` に書いてある（予想は外れていてよい）
- ★ 演習1（講師が確認）：**実装する前の2つの問い** に答えてある。2つ目は、`orders` と `targets` からの矢印を書き、それを使って理由を説明してある
- ★ 演習1（JUnit で確認）：**`DiscountSelectorTest` が4件すべて緑** になった
- 演習2（講師が確認）：(a)〜(e) の **予想と理由・実行結果** と、(d) の矢印の図が書いてある（予想は外れていてよい）
- 発展：演習1を、別の書き方でも書いた
</div>

## 10. まとめ

{% include figure.html src="day1/summary.svg" alt="Day1のまとめ。1：変数が持っているもの。int などは値そのもの、Order や List は参照（矢印）、null はどこも指していない。2：代入と引数は、変数の中身をコピーする。参照なら矢印のコピーで、実体は増えない。3：落とし穴。受け取ったリストを removeIf や sort すると、呼び出し元のリストも変わる。別の変数に入れても複製ではない。4：直し方。新しいリストを作って返し、渡されたリストは変えない。中の注文は共有したまま（Day4）。" caption="図1-6　Day 1 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 2 では、「同じ」とは何かを考えます。矢印の先が同じことと、中身が同じことは、別の話です。
