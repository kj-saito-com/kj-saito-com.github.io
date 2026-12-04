---
layout: default
title: "Day 5: 再帰：自分自身を呼び出すメソッド"
---
# Day 5: 再帰：自分自身を呼び出すメソッド

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 再帰は、メソッドが自分自身を呼び出す書き方。「呼び出さずに返す場合（終了条件）」があり、呼び出すたびに問題が小さくなって、いつか終了条件に着くなら止まる
2. 部署・カテゴリ・フォルダのような、何段あるか分からない入れ子のデータは、再帰で素直に書ける。n 件を1回ずつたどるなら O(n)
3. 呼び出しはスタックに積まれるので、止まらない再帰や深すぎる再帰は `StackOverflowError` になる。互いに参照し合うエンティティの `toString` も、止まらない再帰になる
</div>

## この日のゴール

- 再帰のメソッドを読み、終了条件と、問題がどう小さくなるかを指さして説明できる
- 入れ子のデータ（部署やカテゴリ）をたどる処理を、再帰で書ける
- 呼び出しがスタックに積まれるしくみと、`StackOverflowError` になる原因を説明できる
- 同じ計算を何度もする再帰に気づき、結果を覚えておく形に直せる
- 互いに参照し合うエンティティで、`toString` などが止まらなくなる理由と、避け方を説明できる

**準備**：Day 4 までと同じ `algorithms-exercises` プロジェクトを使います。Day 5 の演習は `com.example.algo.day5` パッケージにあります。

## 1. 再帰の基本（終了条件と、呼び出すたびに問題が小さくなること） <span class="sec-core">★重点</span>

**再帰**（さいき）とは、メソッドが、その中で **自分自身を呼び出す** 書き方です。まずは、しくみが分かりやすい「1 から n までの合計」で見てみます。

「1 から 3 までの合計」は、「3」と「**1 から 2 までの合計**」を足したものです。「1 から 2 までの合計」は、同じ問題で、数が1つ小さくなっただけです。そこで、小さいほうの問題を、自分自身を呼び出して解きます。

```java
/** 1 から n までの合計を返す（n は 0 以上。0 なら 0） */
static long sumTo(int n) {
    if (n == 0) {
        return 0;               // 終了条件：これ以上は呼び出さずに返す
    }
    return n + sumTo(n - 1);    // 1つ小さい問題の答えを使って、自分の答えを作る
}
```

{% include figure.html src="day5/sum-chain.svg" alt="sumTo(3) は sumTo(2) を、sumTo(2) は sumTo(1) を、sumTo(1) は sumTo(0) を呼ぶ。呼び出すたびに n が1つ小さくなる。sumTo(0) は終了条件なので、呼び出さずに 0 を返す。そこから、sumTo(1) は 1 + 0 で 1、sumTo(2) は 2 + 1 で 3、sumTo(3) は 3 + 3 で 6 を返しながら戻る。" caption="図5-1　呼び出すたびに n が小さくなり、0 で止まって、答えを返しながら戻る" %}

`return n + sumTo(n - 1);` の足し算は、`sumTo(n - 1)` の答えが **返ってきてから** 行われます。図5-1 のように、まず 0 まで進み、そのあとで、答えを足しながら戻ってきます。

再帰が正しく止まるには、次の2つが **両方とも** 必要です。

| 必要なこと | `sumTo` では |
|---|---|
| **終了条件**：自分を呼び出さずに返す場合がある | `n` が 0 なら、0 を返す |
| **呼び出すたびに、問題が小さくなる**：何度か呼び出せば、必ず終了条件に着く | `n - 1` を渡すので、1つずつ 0 に近づく |

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
再帰のメソッドを読むときや書くときに、呼び出しを最後まで頭の中で追いかける必要はありません。**「小さい問題の答えは、正しく返ってくる」と決めて**、次の2つを考えます。

1. 一番小さい問題の答えは何か（終了条件）
2. 小さい問題の答えが手に入ったら、自分の答えをどう作るか
</div>

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **終了条件を書き忘れる、終了条件に着かない**：止まらずに呼び出し続け、エラーになる（4節「実装の落とし穴：StackOverflowError」）
- **何でも再帰で書く**：1 から n までの合計のような、まっすぐな繰り返しは、`for` 文で書くほうが読みやすく、安全。ここでは、しくみを見るために再帰で書いた。再帰が役に立つのは、次の2節「入れ子のデータを再帰でたどる」のような場合
</div>

## 2. 入れ子のデータを再帰でたどる <span class="sec-core">★重点</span>

業務のデータには、**同じ形のものが入れ子になった** ものがよくあります。

- 部署（部の下に課、課の下に係、…）
- 商品カテゴリ（家電 → パソコン → ノート）
- フォルダ（フォルダの中にフォルダ）、画面のメニュー、コメントへの返信

例として、部署を次のクラスで表します。`record` は、フィールドを並べるだけで作れる小さなクラスです。

```java
// 部署1つ。members は、この部署に直接所属する人数
// children は子の部署。なければ空のリスト（null にはしない）
record Department(String name, int members, List<Department> children) {
}
```

このように、1つのものから枝分かれして下に広がる形を **木**（tree）といいます。一番上（本社）を **根**（root）、下に子がないものを **葉**（leaf）と呼びます。

「本社全体の人数」を求めたいとします。子の部署を見る `for` 文、その子を見る `for` 文、…と重ねていくと、**何段あるかが分からない** ので、何重にすればよいか決められません。

再帰なら、段の数を気にせずに書けます。「ある部署から下の合計」は、「その部署の人数」と「**それぞれの子から下の合計**」を足したものだからです。

```java
/** department と、その下にあるすべての部署の、人数の合計を返す */
static int totalMembers(Department department) {
    int total = department.members();
    for (Department child : department.children()) {
        total += totalMembers(child);    // 子から下の合計を、自分自身で求めて足す
    }
    return total;
}
```

{% include figure.html src="day5/department-tree.svg" alt="本社（1人）の下に開発部（2人）と営業部（8人）があり、開発部の下に開発1課（5人）と開発2課（4人）がある。開発1課は子がないので 5、開発2課は 4 を返す。開発部は 2 + 5 + 4 で 11 を返す。営業部は子がないので 8 を返す。本社は 1 + 11 + 8 で 20 になる。" caption="図5-2　どの部署も「自分から下の合計」を返し、親がそれを足す" %}

1節「再帰の基本」で見た、止まるために必要な2つを、ここでも確かめます。

- **終了条件**：`if` 文がないように見えますが、子がない部署（葉）では `for` 文が1回もまわらないので、自分を呼び出さずに返ります
- **問題が小さくなる**：子に進むたびに、調べる範囲は「その子から下」だけになります

計算量は、**メソッドが呼び出される回数** と、**1回の呼び出しの手間** から見積もります。部署が全部で n 個なら、どの部署でも1回ずつ呼び出されるので n 回です。`for` 文がまわる回数も、全部の部署の分を合わせて n − 1 回（根以外の部署の数）です。したがって、全体で **O(n)** です。

### 深さを渡しながらたどる

画面に、階層を字下げして出したいことがあります。「今、何段目か」は、引数で渡します。

```java
static void print(Department department, int depth) {
    System.out.println("  ".repeat(depth) + department.name());    // depth の数だけ字下げする
    for (Department child : department.children()) {
        print(child, depth + 1);                                   // 子は、1段深い
    }
}
// print(honsha, 0) と呼び出す（honsha は、図5-2 の本社）
```

```
本社
  開発部
    開発1課
    開発2課
  営業部
```

自分の行を **子より先に** 出しているので、親が上、子が下に並びます。開発部の下を全部出し終わってから、営業部に進んでいることも見てください。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **返ってきた答えを使わない**：`total += totalMembers(child);` を `totalMembers(child);` とだけ書くと、子の合計は計算されるが、捨てられる。コンパイルエラーにならないので気づきにくい
- **合計をフィールドに足していく**：`total` をフィールドにして足すと、2回目に呼んだとき、前の合計に足されてしまう。この節の例のように、メソッドの中の変数に足して、`return` で返す
- **階層の段数を決めて、`for` 文を重ねる**：今は3段でも、組織変更やカテゴリの追加で4段になると、4段目が黙って抜け落ちる
</div>

Day 8 の二分探索木も、`TreeMap` やデータベースのインデックスで使われる木も、この節と同じ「終了条件」と「子に進むたびに範囲が小さくなる」で読めます。

## 3. 呼び出しのスタック

メソッドを呼び出すと、Java の実行環境は、「呼び出したメソッドの続きはどこか」「ローカル変数や引数の値はいくつか」を覚えておき、呼び出されたメソッドが終わったら、そこに戻ります。最後に呼び出したものから終わるので、覚えておく場所には、Day 3 で学んだ **スタック**（最後に入れたものから出す）が使われます。これを **呼び出しのスタック**（コールスタック）といいます。

{% include figure.html src="day5/call-stack.svg" alt="sumTo(2) を呼んだときの、呼び出しのスタックの変化。1：sumTo(2) が積まれる。2：その上に sumTo(1) が積まれる。3：さらに sumTo(0) が積まれ、一番高くなる。4：sumTo(0) が 0 を返して取り除かれ、sumTo(1) の続きに戻る。5：sumTo(1) が 1 を返して取り除かれ、sumTo(2) の続きに戻る。n は、呼び出しごとに別々に持っている。" caption="図5-3　呼び出すと積まれ、終わると取り除かれて、1つ前の続きに戻る" %}

再帰だからといって、特別なしくみがあるわけではありません。同じ名前のメソッドでも、**呼び出しごとに別々に** 積まれ、引数やローカル変数も別々です。だから、`sumTo(1)` が終わって `sumTo(2)` に戻ってきたとき、`n` は 2 のままです。

例外が起きたときに出る **スタックトレース** は、この呼び出しのスタックを上から順に書き出したものです。一番上の行が、例外が起きたときに動いていたメソッドです。

このスタックのために使うメモリの量は、**深さ**（同時に積まれる呼び出しの数）で決まります。呼び出しの合計の回数とは違います。

| | 呼び出しの合計 | 一番深いとき |
|---|---|---|
| `sumTo(n)` | n + 1 回 | n + 1 段 |
| `totalMembers`（部署が n 個、階層が h 段） | n 回 | h 段 |

部署が1万個あっても、階層が5段なら、積まれるのは5段までです。一方、`sumTo(10_000)` は約1万段も積みます。次の節で、これが問題になります。

## 4. 実装の落とし穴：StackOverflowError

呼び出しのスタックの大きさには、限りがあります。積みきれなくなると、`StackOverflowError` が起きて、その処理は途中で終わります。何段まで積めるかは、パソコンや設定、メソッドの引数・ローカル変数の数によって変わり、ふつうの設定では数千〜数万段ほどです。原因は、大きく3つあります。

### 原因1：止まらない再帰

終了条件がないか、終了条件に着かない場合です。1節「再帰の基本」の `sumTo` に負の数を渡すと、`n` は -1, -2, -3, … と進んで 0 にならないので、止まりません。

```java
sumTo(-1);    // StackOverflowError
```

負の数を渡せない決まりなら、入り口で調べて `IllegalArgumentException` を投げると、原因がすぐに分かります。

### 原因2：止まるが、深すぎる再帰

`sumTo(100_000)` は、いつかは 0 に着く正しい再帰ですが、10万段を積みきれず、ふつうの設定では `StackOverflowError` になります。**深さが、データの件数と同じだけ増える再帰** は、件数が少ないテストでは動き、本番の件数で初めて落ちます。

- 1件ずつ進むだけの、まっすぐな繰り返しは、`for` 文や `while` 文で書く
- 部署やカテゴリのように、**件数が増えても階層は深くならない** データなら、再帰でかまわない

### 原因3：データが循環している

再帰のコードが正しくても、データのほうが輪になっていると、止まりません。

DB では、入れ子のデータを「自分の ID と、親の ID」の組で持つことがよくあります。

| カテゴリ ID | 親の ID | 名前 |
|---|---|---|
| C1 | C2 | 家電 |
| C2 | C1 | パソコン |

画面や SQL での登録のまちがいで、このように C1 の親が C2、C2 の親が C1 になると、親をたどる処理は C1 → C2 → C1 → … と回り続けます。「親に進めば、いつか一番上に着く」という前提が、データのせいで成り立たなくなったのです。

避けるには、**通った ID を `Set` に入れておき**、もう一度同じ ID に来たら、原因が分かるメッセージを付けて例外を投げます（演習3）。`HashSet` なら、1回の判定は平均 O(1) です。登録するときに、循環する親を選べないようにしておくことも大切です。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`StackOverflowError` を `catch` して続ける**：原因は、止まらない再帰や深すぎる再帰なので、直すのはコードかデータのほう。なお、`StackOverflowError` は `Exception` ではなく `Error` の仲間なので、`catch (Exception e)` では捕まらない
- **スタックの大きさを増やして済ませる**：実行するときの設定（`-Xss`）で大きくできるが、止まらない再帰は、いくら大きくしても落ちる
- **スタックトレースの一番上だけを見る**：止まらない再帰では、同じ何行かが繰り返し並ぶ。**繰り返されているメソッド** を見つけ、その終了条件と、渡している値を調べる
</div>

## 5. 計算時間を測る

再帰の計算量は、2節「入れ子のデータを再帰でたどる」と同じく、**呼び出される回数 × 1回の手間** で見積もります。気をつけるのは、**1回の呼び出しの中で、自分を2回以上呼び出し、しかも同じ計算をやり直している** 場合です。

例に、**フィボナッチ数** を使います。0, 1, 1, 2, 3, 5, 8, … のように、前の2つを足した数が並ぶものです。0番目を 0、1番目を 1 とすると、n 番目は「n−1 番目」と「n−2 番目」の和なので、そのまま再帰で書けます。

```java
/** フィボナッチ数の n 番目を返す（n は 0 以上） */
static long fib(int n) {
    if (n <= 1) {
        return n;                        // 終了条件：0番目は 0、1番目は 1
    }
    return fib(n - 1) + fib(n - 2);
}
```

結果は正しいのですが、呼び出しを図にすると、次のようになります。

{% include figure.html src="day5/fib-calls.svg" alt="fib(5) は fib(4) と fib(3) を呼び、fib(4) は fib(3) と fib(2) を呼ぶ。こうして2つずつに枝分かれし、全部で15回呼び出す。fib(3) は2回、fib(2) は3回、最初から計算し直している。" caption="図5-4　fib(5) を求めるだけで15回。同じ計算を、最初からやり直している" %}

いつもどおり、**先にコードから見積もり** ます。`fib(n)` の呼び出しの回数は、`fib(n - 1)` の回数と `fib(n - 2)` の回数の和に、自分の1回を足したものです。n を1増やすごとに約1.6倍になるので、**n を10増やすと約120倍** のはずです。

このように、n を1増やすたびに何倍かになる増え方を **指数的**（しすうてき）といい、O(2ⁿ) のように書きます（O(2ⁿ) は、n を1増やすたびに2倍。`fib` は約1.6倍なので、それより少しゆるやかです）。O(n²) とは比べものにならない速さで増えます。

n を2倍にするとすぐに終わらなくなるので、`DoublingRunner` は使わず、n を10ずつ増やして、**呼び出しの回数** も数えます。実行した例です（回数は、どのパソコンでも同じです。時間はパソコンによって違います）。

```
== 式のとおりの再帰（slow） ==
n = 10   値 =          55   呼び出し =         177 回   時間 =     0.001 ms
n = 20   値 =       6,765   呼び出し =      21,891 回   時間 =     0.031 ms
n = 30   値 =     832,040   呼び出し =   2,692,537 回   時間 =     3.801 ms
n = 40   値 = 102,334,155   呼び出し = 331,160,281 回   時間 =   470.351 ms
```

n を10増やすごとに、呼び出しの回数は約123倍になっていて、見積もりと合っています。時間も、n が 30 から 40 で約124倍です。この調子なら、n が 50 で約1分、60 で約2時間かかります。

### 一度求めた結果を覚えておく

遅いのは、同じ `fib(3)` や `fib(2)` を、何度も最初から計算しているからです。そこで、**一度求めた結果を `Map` に覚えておき、次からはそれを返します**。これを **メモ化**（memoization）といいます。

1. 自分の問題の答えが、`Map` にあるか調べる。あれば、計算せずに返す
2. なければ計算し、`Map` に入れてから返す

こうすると、どの n も1回しか計算しません。2〜n 番目の n − 1 回の計算が、それぞれ2回ずつ呼び出し、最初の1回を足して、呼び出しは全部で 2n − 1 回です。`HashMap` の `get`・`put` は平均 O(1) なので、全体で **O(n)** です。演習4で直して、確かめます。

業務でも、同じ形は出てきます。たとえば、部品表（製品がどの部品からできているかの表）から原価を求める処理です。1つの共通部品が、多くの製品や部品で使われていると、その原価を何度も計算し直します。部品 ID をキーに、求めた原価を覚えておけば、1回で済みます。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
自分を2回以上呼び出す再帰が、いつも遅いわけではありません。2節の `totalMembers` は、子の数だけ自分を呼び出しますが、**どの部署も1回ずつしか来ない** ので O(n) です。見分けるポイントは、**同じ引数で、何度も呼び出されていないか** です。
</div>

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`computeIfAbsent` の中で再帰する**：メモ化した `fib(n, memo)` の中を `return memo.computeIfAbsent(n, k -> fib(k - 1, memo) + fib(k - 2, memo));` と書くと、n が 3 以上のとき、`HashMap` では `ConcurrentModificationException` になる。n の結果を計算している途中で、再帰した先が、同じ `Map` に別の結果を入れるため。再帰で使うときは、`get` で調べ、計算してから `put` する
- **結果を覚えたまま、元のデータが変わる**：単価が変わったのに、覚えておいた古い原価を返してしまう。覚えておく `Map` は、1回の計算ごとに新しく作るのが安全
</div>

## 6. 再帰をループに書き直す <span class="sec-adv" data-about="自分で用意したスタックで木をたどる書き方。階層がとても深いデータで使う">発展</span>

再帰は、呼び出しのスタックに「あとで戻ってくる場所」を積んでいます。同じことを、**自分で用意した `ArrayDeque`** ですれば、ループで書けます。深さが読めないデータや、とても深くなりうるデータで使う方法です。

```java
/** totalMembers を、ループで書いたもの */
static int totalMembersByLoop(Department root) {
    int total = 0;
    Deque<Department> stack = new ArrayDeque<>();    // これから調べる部署
    stack.push(root);
    while (!stack.isEmpty()) {
        Department department = stack.pop();
        total += department.members();
        for (Department child : department.children()) {
            stack.push(child);                       // 子は、あとで調べる
        }
    }
    return total;
}
```

どの部署も1回ずつ積んで、1回ずつ取り出すので、計算量は再帰と同じ O(n) です。`ArrayDeque` の中身は、メモリが足りるかぎり大きくなるので、階層が10万段あっても `StackOverflowError` にはなりません。ただし、データが循環していると、こちらも止まりません。

合計のように、どの順で足してもよい処理は簡単に書き直せます。一方、「子の結果がそろってから、自分の結果を作る」処理では、どこまで終わったかも自分で覚えておく必要があり、読みにくくなります。階層が浅いと分かっているなら、再帰のままにしておくほうが分かりやすいことが多いです。

なお、この `stack` を、キュー（前から順に取り出す）に変えると、上の段から順に調べるようになります。Day 9 の、グラフの深さ優先探索と幅優先探索につながります。

## トピック：エンティティを入れるときの落とし穴 <span class="sec-core">★重点</span> {#entity-pitfalls}

再帰を自分で書いたつもりがなくても、**止まらない再帰ができてしまう** ことがあります。よくあるのは、**互いに参照し合うエンティティ** の `toString` です。

[Day 1 のトピック「エンティティを入れるときの落とし穴」](day1#entity-pitfalls)の `OrderEntity`（注文1件を表すクラス）に、明細のリストを持たせます。明細からも注文をたどれるように、明細には注文を持たせます。データベースの表とクラスを対応付けるライブラリ（JPA など）を使うと、よくこの形になります。

```java
// 注文1件。明細のリストを持つ（この例に関係するところだけ）
public class OrderEntity {
    private String orderId;
    private List<OrderLineEntity> lines = new ArrayList<>();

    public OrderEntity(String orderId) { this.orderId = orderId; }

    public String getOrderId() { return orderId; }

    public void addLine(OrderLineEntity line) {
        lines.add(line);
        line.setOrder(this);    // 明細からも、この注文をたどれるようにする
    }

    @Override
    public String toString() {
        return "OrderEntity [orderId=" + orderId + ", lines=" + lines + "]";
    }
}
```

```java
// 注文の明細1行。どの注文の明細かも持つ
public class OrderLineEntity {
    private String productCode;
    private OrderEntity order;

    public OrderLineEntity(String productCode) { this.productCode = productCode; }

    public void setOrder(OrderEntity order) { this.order = order; }

    // 悪い例：すべてのフィールドを出す（Eclipse の自動生成で、全部のフィールドを選んだときと同じ形）
    @Override
    public String toString() {
        return "OrderLineEntity [productCode=" + productCode + ", order=" + order + "]";
    }
}
```

```java
OrderEntity order = new OrderEntity("A001");
order.addLine(new OrderLineEntity("P001"));
System.out.println(order);    // StackOverflowError
```

どちらの `toString` にも、自分を呼び出すコードは見当たりません。しかし、文字列に `+ lines` とつなぐと、リストの中の明細の `toString` が呼ばれます。明細の `toString` の `+ order` では、注文の `toString` が呼ばれます。**注文 → 明細 → 注文 → …** と互いに呼び合い、終了条件がないので止まりません。呼び出しを積みきれなくなって、`StackOverflowError` というエラーになります（4節「実装の落とし穴：StackOverflowError」）。

{% include figure.html src="day5/tostring-cycle.svg" alt="上：注文 A001 は明細のリストを持ち、明細 P001 は注文を持つ。注文の toString は明細の toString を呼び、明細の toString は注文の toString を呼ぶので、終わらず StackOverflowError になる。下：明細の toString では、注文の toString を呼ばず、注文番号だけを出す。そこで止まる。" caption="互いに相手の toString を呼ぶと終わらない。片方が ID だけを出せば、そこで止まる" %}

直し方は、**片方で止める** ことです。明細の `toString` では、注文を丸ごと出さず、注文番号だけを出します。

```java
// 良い例：注文は、ID だけを出す（注文の toString は呼ばれない）
@Override
public String toString() {
    String orderId = (order == null) ? null : order.getOrderId();
    return "OrderLineEntity [productCode=" + productCode + ", orderId=" + orderId + "]";
}
```

```java
System.out.println(order);
// OrderEntity [orderId=A001, lines=[OrderLineEntity [productCode=P001, orderId=A001]]]
```

同じことは、`toString` 以外でも起きます。

- **`hashCode`・`equals`**：全部のフィールドを選んで自動生成すると、`hashCode` は注文と明細で互いに呼び合い、`HashSet` に入れただけで止まらなくなる。`equals` も、中身が同じ別のインスタンスどうしを比べると、止まらなくなる。何を同じとみなすかを決め、ID など必要なフィールドだけから書く（[Day 4 のトピック](day4#entity-pitfalls)）
- **JSON への変換**：JSON（画面やほかのシステムとやり取りするときの、文字列の形式）に変換するライブラリも、フィールドを順にたどるので、循環しているとエラーになることが多い。返したい項目だけを持つ、変換用のクラスに詰め替えると避けられる

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`toString` は、ログに出すだけだから安全だと思う**：処理は正しくても、ログを1行足しただけで、`StackOverflowError` で落ちることがある
- **明細のない注文だけでテストする**：リストが空なら、明細の `toString` は呼ばれないので、止まる。明細を1行以上入れて確かめる
- **必要がないのに、両方から参照する**：明細から注文をたどる必要がなければ、明細には注文番号だけを持たせる。循環そのものがなくなる
</div>

<div class="callout" markdown="1">
**もっと知りたい人へ**：「同じ注文とは何か（ID で比べるか、すべてのフィールドで比べるか）」や、「互いに参照し合っているオブジェクトは、いつメモリから消えるのか」といった話は、別の教材「[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)」の [Day 2](https://kj-saito-com.github.io/object_memory/day2)（同じ注文とは何か）と [Day 8](https://kj-saito-com.github.io/object_memory/day8)（いつメモリから消えるのか）で扱います。
</div>

## 7. 他の言語では

再帰の考え方は、どの言語でも同じです。深すぎるときのエラーと、循環したデータの扱いが違います。

| | Java | JavaScript | Python |
|---|---|---|---|
| 深すぎるときのエラー | `StackOverflowError` | `RangeError`（Chrome・Node.js） | `RecursionError` |
| 積める深さの目安 | 数千〜数万段 | 約1万段 | 1,000段ほど（はじめの設定） |
| 結果を覚えておく | `HashMap` に入れる | `Map` に入れる | `dict` に入れる。または `@functools.cache` を付ける（3.9 から） |
| 循環したデータを JSON にする | ライブラリによる | `JSON.stringify` が `TypeError` | `json.dumps` が `ValueError` |

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- Python は、はじめの設定では1,000段ほどで `RecursionError` になります。Java で動いた深さの再帰が、Python では動かないことがあります。深くなるなら、ループで書きます
- Python で `def fib(n, memo={}):` と書くと、`{}` は最初に1つ作られるだけで、呼び出すたびに同じものが使われます。前の結果が残り続けるので、`memo=None` にして、中で新しく作ります
- JavaScript の `Map` は、`map.get(n)` がなければ `undefined` を返します。`if (map.get(n))` と書くと、覚えてある答えが 0 のときも「ない」とみなされるので、`map.has(n)` で調べます
</div>

## 8. 演習

演習は4つです。演習2が<span class="sec-core">★重点</span>（短縮して実施するときもやる）です。答えや計測の結果は、記録ファイル `notes/day5.md` に書きます。

### 演習1：止まるか、何回呼び出されるかを読み取る

**1-1**：次の (a)〜(c) の再帰は、どれも止まらないことがあります。`notes/day5.md` に、**止まらない理由**（終了条件がない、問題が小さくならない、終了条件を通り過ぎる、のどれか）と、**直し方** を書きます。

```java
// (a)  countDown(3) と呼び出す。3, 2, 1 と表示して終わりたい
static void countDown(int n) {
    System.out.println(n);
    countDown(n - 1);
}

// (b)  sumByTwo(5) と呼び出す。5 + 3 + 1 を求めたい（sumByTwo(4) なら 4 + 2）
static int sumByTwo(int n) {
    if (n == 0) {
        return 0;
    }
    return n + sumByTwo(n - 2);
}

// (c)  sumAll(3) と呼び出す。3 + 2 + 1 を求めたい
static int sumAll(int n) {
    if (n == 0) {
        return 0;
    }
    int rest = sumAll(n);
    return n + rest;
}
```

**1-2**：次の (d)〜(h) の計算量を、O 記法で答えてください。`notes/day5.md` に、**計算量と、その理由**（何回呼び出されるか、1回の手間はいくつか）を書きます。

```java
// (d)  n は 0 以上
static int count(int n) {
    if (n == 0) {
        return 0;
    }
    return 1 + count(n - 1);
}

// (e)  n は 1 以上
static int halve(int n) {
    if (n == 1) {
        return 0;
    }
    return 1 + halve(n / 2);    // int の割り算なので、小数点以下は切り捨て
}

// (f)  2節の totalMembers。root から下に、部署が全部で n 個ある（循環はしていない）
totalMembers(root);

// (g)  n は 0 以上
static int branch(int n) {
    if (n == 0) {
        return 1;
    }
    return branch(n - 1) + branch(n - 1);
}

// (h)  list は ArrayList<Integer>（最初は n 件）。subList(1, size) は、先頭を除いた残りの範囲
static int sumList(List<Integer> list) {
    if (list.isEmpty()) {
        return 0;
    }
    List<Integer> rest = new ArrayList<>(list.subList(1, list.size()));
    return list.get(0) + sumList(rest);
}
```

### 演習2：商品カテゴリをたどる <span class="sec-core">★重点</span>

入れ子になった商品カテゴリの、商品の数の合計と、画面に出す一覧を作ります。

- **ファイル**：`src/main/java/com/example/algo/day5/CategoryTree.java`
- **書き換える場所**：`totalItems` の `// TODO: 演習2-1` と、`addLines` の `// TODO: 演習2-2`
- **テスト**：`src/test/java/com/example/algo/day5/CategoryTreeTest.java`

カテゴリを表す `Category` は、できあがっています。子がないカテゴリでは、`children()` は空のリストです（`null` にはなりません）。階層は100段以内で、商品の数の合計は `int` に収まるものとします。

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day5.md` に書きます。
   - `totalItems` の終了条件は何ですか。`if` 文を書かなくても止まるのはなぜですか
   - 家電（直接入っている商品は1個）の下に、パソコン（2個）とテレビ（5個）があり、パソコンの下に、ノート（30個）とデスクトップ（10個）があります。`totalItems` をパソコンで呼び出すと、いくつが返りますか。家電ではいくつですか。それぞれ、足し算の式で書いてください
2. `CategoryTreeTest` を実行します。`2-1：子がなければ、自分の商品の数だけを返す` 以外の8件が赤になることを確かめます。
3. 演習2-1：`totalItems` を書きます。もう一度 `CategoryTreeTest` を実行し、名前が `2-1` で始まる5件が緑になれば完成です。
4. 演習2-2：`addLines` を書きます。画面に出す順（親のすぐ下に、その子）に、`lines` の最後に足していきます。1段深くなるごとに、名前の前に **半角の空白を2つ** 足します。
5. もう一度 `CategoryTreeTest` を実行し、9件すべて緑になれば完成です。

### 演習3：循環したカテゴリで止まらない処理を直す

画面の上に出る「家電 > パソコン > ノート」のような、一番上からの道のり（**パンくず** といいます）を作る処理です。DB の表と同じく、カテゴリは「自分の ID と、親の ID」を持っています。ふつうのデータでは正しく動きますが、親子が循環していると止まりません。親をたどる段数は、循環している場合も含めて、同じカテゴリに戻るまで100段以内とします（再帰で積みきれる深さです）。

- **ファイル**：`src/main/java/com/example/algo/day5/Breadcrumb.java`
- **書き換える場所**：`addNames` と、`path` の中で `addNames` を呼び出している行（`// TODO: 演習3`）
- **テスト**：`src/test/java/com/example/algo/day5/BreadcrumbTest.java`

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day5.md` に書きます。
   - `addNames` は、自分の名前を足す前に、親で自分自身を呼び出しています。この順番を逆にすると、結果はどう変わりますか
   - 循環を見つけるのに、「**最初に渡された ID** に戻ってきたら例外」とするだけでは足りません。どんなデータのときに見つけられませんか
2. `BreadcrumbTest` を実行します。9件のうち、`自分が自分の親になっていたら…`、`2つのカテゴリが、互いに相手の親になっていたら…`、`たどった先の親どうしが循環しているときも…` の3件が赤になることを確かめます。失敗の内容に、`StackOverflowError` と出ていることも見てください。
3. 通ったカテゴリの ID を `Set` に覚えておき、もう一度同じ ID に来たら、`IllegalStateException` を投げるように直します。条件は次のとおりです。
   - 同じかどうかは **ID** で判定する（名前は、別のカテゴリと同じことがある）
   - `Set` は、`path` を呼び出すたびに新しく作る
   - 例外のメッセージには、どのカテゴリかが分かるように、**もう一度来た ID** を入れる
4. もう一度 `BreadcrumbTest` を実行し、9件すべて緑になれば完成です。

### 演習4：同じ計算を繰り返す再帰を直す

5節「計算時間を測る」の `fib` を、結果を覚えておく形に直し、呼び出しの回数を比べます。

- **ファイル**：`src/main/java/com/example/algo/day5/Fibonacci.java`
- **書き換える場所**：`fibFast` メソッドの `// TODO: 演習4` の部分
- **テスト**：`src/test/java/com/example/algo/day5/FibonacciTest.java`
- **計測**：`src/main/java/com/example/algo/day5/Exercise4Main.java`（このファイルは変更しない）

`slow` は式のとおりの再帰、`fast` はこれから直すほうです。`slow` は時間がかかりすぎるので45番目まで、`fast` は `long` に入る92番目まで求められます。どちらも、メソッドの1行目の `calls++` で、呼び出された回数を数えています。

**手順**

1. 書き換える前に、`slow` と、直したあとの `fast` それぞれについて、n を 30 から 40 に増やすと呼び出しの回数が約何倍になるはずかを、`notes/day5.md` の「予想」に書きます。
2. `FibonacciTest` を実行します。4件のうち、`fast(30) の呼び出しは、60回までに収まる（同じ計算を繰り返さない）` だけが赤になることを確かめます。
3. `fibFast` を、一度求めた結果を `memo` に覚えておく形に直します。1行目の `calls++` は、そのまま残します。
4. もう一度 `FibonacciTest` を実行し、4件すべて緑になることを確かめます。
5. `Exercise4Main` を実行して、`notes/day5.md` の「実測」に、呼び出しの回数と時間、予想と実測を比べた考察を書きます。

## 9. Day 5 の完了チェック

Day 5 は通常 Day です。全部をやるときは、次の4つがそろえば完了です。演習2・3は JUnit で、演習1は講師が `notes/day5.md` を読んで、演習4は JUnit と講師の両方で確認します。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1（講師が確認）：(a)〜(c) の **止まらない理由と直し方**、(d)〜(h) の **計算量と、その理由** が `notes/day5.md` に書いてある
- ★ 演習2（JUnit で確認）：**`CategoryTreeTest` が9件すべて緑** になった。実装前の2つの問いにも答えてある
- 演習3（JUnit で確認）：**`BreadcrumbTest` が9件すべて緑** になった。実装前の2つの問いにも答えてある
- 演習4（JUnit と講師が確認）：**`FibonacciTest` が4件すべて緑** になり、**コードからの予想・実測の結果・両者を比べた考察** が `notes/day5.md` に書いてある
</div>

- **短縮して実施するときは、「この日の要点」と、★の付いた1節「再帰の基本」・2節「入れ子のデータを再帰でたどる」・トピック「エンティティを入れるときの落とし穴」を読み、演習2をやります。** JUnit で確かめる完了条件は、`CategoryTreeTest` が全件通ることです。
- 演習4の時間は、短すぎてばらつくことがあります。呼び出しの回数を中心に説明できていれば完了です。

## 10. まとめ

{% include figure.html src="day5/summary.svg" alt="Day5のまとめ。1：再帰の基本。終了条件があり、呼び出すたびに問題が小さくなる。小さい問題の答えを使って、自分の答えを作る。2：使いどころ。部署やカテゴリのような入れ子のデータ。n 件を1回ずつたどるなら O(n)。まっすぐな繰り返しは、ループで書く。3：落とし穴。止まらない再帰、深すぎる再帰、循環したデータは StackOverflowError になる。互いを指すエンティティの toString も同じ。4：同じ計算の繰り返し。同じ計算を何度もやり直す再帰は、呼び出しが爆発的に増える。結果を Map に覚えておけば、fib は O(n)。" caption="図5-5　Day 5 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 6 では、データの中から目的のものを探す「線形探索」と、並んだデータを半分ずつ絞っていく「二分探索」を学びます。
