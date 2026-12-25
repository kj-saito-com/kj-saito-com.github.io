---
layout: default
title: "Day 2: 配列と連結リスト：ArrayList を自分で作る"
---
# Day 2: 配列と連結リスト：ArrayList を自分で作る

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 配列は同じ大きさの箱が隙間なく並ぶので、i 番目は計算1回で読める（O(1)）。途中に足す・消すと、後ろを全部ずらす（O(n)）
2. `ArrayList` は、いっぱいになると約1.5倍の配列を作ってコピーする。たまに遅いが、ならすと末尾への追加は O(1)
3. `LinkedList` は先頭・末尾の出し入れが O(1) だが、i 番目へは近いほうの端からたどる（O(n)）。ほとんどの場面では `ArrayList` を選ぶ
</div>

## この日のゴール

- 配列で `get(i)` が O(1)、途中への追加・削除が O(n) になる理由を、図で説明できる
- Java の参照（ポインタ）が何を指しているかを説明でき、参照でノードをつなぐ連結リストのしくみが分かる
- `ArrayList` が容量を約1.5倍ずつ増やす理由と、「ならすと O(1)」の意味を説明できる
- `ArrayList` の `add(index, x)`・`remove(index)` を自分で実装できる
- 番号で回しながら `remove` するコードを、結果と速さの両面から確かめ、直せる
- `ArrayList` と `LinkedList` の違いを説明し、場面に合わせて選べる
- `List` の中のエンティティを書き換える・取り除くときの落とし穴を説明できる

**準備**：Day 1 の演習で使った `algorithms-exercises` プロジェクトを使います。Day 2 の演習は `com.example.algo.day2` パッケージにあります。演習4では、Day 1 で使った `DoublingRunner`（`com.example.algo.day1` パッケージ）をそのまま使います。

## 1. 配列のしくみ <span class="sec-core">★重点</span>

**配列** は、同じ大きさの箱が、メモリの上に **隙間なく並んだもの** です。`int` の配列なら、1つの箱は4バイトです。

{% include figure.html src="day2/array-memory.svg" alt="配列は、同じ大きさの箱がメモリの上に隙間なく並んでいる。先頭の番地が1000で、1つの箱が4バイトなら、3番目の箱は 1000 + 3 × 4 = 1012 番地にある。どの番号でも1回の計算で場所が分かるので、get(i) は O(1)。" caption="図2-1　配列は、i 番目の場所を計算で求められる" %}

先頭の場所（番地）と箱の大きさが分かっていれば、i 番目の場所は「先頭 ＋ i × 箱の大きさ」の **計算1回** で分かります。0番目でも100万番目でも同じ手間なので、`a[i]` や `ArrayList.get(i)` は **O(1)** です。

`String` や `Order` のようなオブジェクトの配列では、箱に入っているのはオブジェクトそのものではなく、オブジェクトの置き場所を指す **参照** です。参照の大きさはどれも同じなので、同じ計算で i 番目を求められます。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
配列の速さは「**隙間なく並んでいる**」ことから来ています。この性質のおかげで番号で読むのが速く、同じ性質のせいで、途中に足したり消したりするのが遅くなります（2節「途中に足す・消すと、後ろがずれる」）。
</div>

## 2. 途中に足す・消すと、後ろがずれる <span class="sec-core">★重点</span>

隙間なく並んでいるので、途中に1つ足すには、後ろの要素を全部1つずつずらして場所をあける必要があります。消すときは、空いた場所を詰めるために、後ろを全部1つずつ前にずらします。

{% include figure.html src="day2/insert-shift.svg" alt="上：a, b, d, e の配列の2番目に c を足すには、d と e を1つずつ後ろにずらして場所をあける。下：先頭の a を取り除くと、残りの b から e までを全部1つずつ前にずらす。どちらも、ずらす要素の数は最大 n 個なので O(n)。" caption="図2-2　途中に足すと後ろが全部ずれる。先頭を消すと残りが全部ずれる" %}

ずらす要素の数は、足す・消す場所より後ろにある要素の数です。一番遅いのは先頭に足す・先頭を消す場合で、n 個全部をずらすので **O(n)** です。末尾に足す・末尾を消す場合は、ずらすものがないので速くなります。

Day 1 で「ループの中の `remove(0)` に注意」と書いたのは、このためです。1回が O(n) なので、n 回くり返すと O(n²) になります。

### 番号で回しながら取り除く

業務でよく見る書き方に、次のようなものがあります。注文の一覧から、キャンセルされた注文を取り除く処理です。

```java
for (int i = 0; i < rows.size(); i++) {
    if (rows.get(i).cancelled()) {
        rows.remove(i);
    }
}
```

`rows` は `ArrayList` で、A, ×1, ×2, B の順に4件の注文が入っているとします。×1 と ×2 が、キャンセルされた注文です。ループが終わったとき、`rows` には何が残っているでしょうか。`i` が 0 のときから1周ずつ追って、予想してから開いてください（記録ファイルに書く必要はありません）。

<details markdown="1">
<summary>予想したら開く：ループが終わったときの rows と、その理由</summary>

残るのは **A, ×2, B** です。キャンセルされた ×2 が、取り除かれずに残ります。

`remove(i)` をすると、後ろの要素が1つ前に詰まってきます。ところが、次のループでは `i` が1つ進むので、詰まってきた要素を一度も見ずに飛ばしてしまいます。

{% include figure.html src="day2/skip-bug.svg" alt="A, ×1, ×2, B のリストを、i を0から増やしながら見て、キャンセル（×）なら remove(i) する。i=1 で ×1 を取り除くと、×2 が添字1の位置に詰まってくる。次は i=2 を見るので、×2 は一度も見られずに残る。" caption="図2-3　取り除くと後ろが詰まってくるので、次の要素を飛ばしてしまう" %}

キャンセルが1つずつ離れているテストデータでは、正しく動いているように見えます。**キャンセルが2つ続いたときだけ** まちがうので、気づきにくいバグです。

</details>

このコードには、結果とは別に、**遅い** という問題もあります。`ArrayList` の `remove(i)` は、1回ごとに後ろの要素を全部ずらすので O(n) です。取り除く件数が n に比例すれば、全体で O(n²) になります。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **番号で回しながら `remove(i)` する**：上の予想で確かめたことに加えて、O(n²) になる。条件に合う要素をまとめて取り除くなら `removeIf` を使う（`ArrayList` の `removeIf` は、残す要素を前に詰めながら1回だけ走査するので O(n)）
- **拡張 for 文の中で `list.remove(x)` する**：多くの場合 `ConcurrentModificationException`（回している最中にリストが変わったという例外）になる。たまたま例外にならない場合もあるが、正しく取り除けたとは限らない
</div>

## 3. ArrayList は「伸びる配列」 <span class="sec-core">★重点</span>

配列は、作るときに長さを決めると、あとから伸ばせません。`ArrayList` は、中に配列を1つ持ち、**長さに余裕を持たせて** 使っています。

- **size**：入っている要素の数（`list.size()` で返る値）
- **容量（capacity）**：中の配列の長さ。size 以上ある

末尾に足すときは、空いている場所に入れるだけです。ずらすものはないので O(1) です。では、容量がいっぱいのときはどうするのでしょうか。

{% include figure.html src="day2/arraylist-grow.svg" alt="容量4の配列に a, b, c, d が入っていっぱいのとき、e を足すと、容量6の新しい配列を作り、a から d をコピーしてから e を入れる。古い配列は使われなくなる。size は入っている数、capacity は配列の長さ。" caption="図2-4　いっぱいになったら、約1.5倍の新しい配列を作って全部コピーする" %}

`ArrayList` は、**今の容量の約1.5倍の新しい配列を作り、中身を全部コピー** してから足します。コピーには、入っている要素の数だけ時間がかかります。つまり、いっぱいになったときの1回だけは O(n) です。

### 「ならすと O(1)」とは

たまに O(n) のコピーが起きるなら、末尾への追加は O(n) なのでしょうか。ここで効いてくるのが「**約1.5倍ずつ**」増やすことです。

1.5倍ずつ増やすと、容量がいっぱいになる間隔は、だんだん長くなります。10件、15件、22件、33件…と、コピーが起きるたびに次のコピーまでの余裕が増えていくので、コピーはたまにしか起きません。足した件数が n のとき、それまでのコピーの合計は **n の約3倍以内** に収まります。1件あたりにならすと、コピーは数回ぶんで、件数に関係なく一定です。これを「**ならすと O(1)**」（ならし計算量）といいます。

もし容量を「10個ずつ」増やしていたら、どうなるでしょうか。10件ごとに全部をコピーするので、コピーの合計は 10 + 20 + 30 + … と増え、**n² / 20 くらい** になります。これは O(n²) です。

{% include figure.html src="day2/grow-cost.svg" alt="横軸が足した件数（0〜1000件）、縦軸がそれまでのコピーの合計回数。容量を10個ずつ増やすと、コピーの合計は件数の2乗に比例して増え、1000件で約5万回になる。約1.5倍ずつ増やすと、件数にほぼ比例し、1000件でも約2千5百回で済む。" caption="図2-5　容量を「10個ずつ」増やすと O(n²)、「約1.5倍ずつ」なら ならして O(1)" %}

1,000件で、約5万回と約2,500回の差です。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
`ArrayList` の末尾への追加が「ならすと O(1)」になるのは、1回のコピーが O(n) で、容量を **一定の倍率（約1.5倍）** で増やすので、コピーの間隔も件数に比例して広がっていくからです。一定の個数ずつ増やす作りでは、ならしても O(n) です。同じしくみは `StringBuilder`（Day 1 の演習4）や `HashMap`（Day 4）でも使われています。
</div>

件数があらかじめ分かっているときは、`new ArrayList<>(10_000)` のように最初の容量を指定すると、途中のコピーをなくせます。

## 4. 連結リスト（LinkedList） <span class="sec-core">★重点</span>

### その前に：参照（ポインタ）

`LinkedList` のしくみを理解するには、Java の **参照** を知っておく必要があります。

`Order a = new Order(…);` と書くと、`Order` のオブジェクトはメモリのどこかに作られます。変数 `a` に入るのは、オブジェクトそのものではなく、**そのオブジェクトの置き場所を指すもの（参照）** です。`Order b = a;` と書いても、オブジェクトは増えません。参照がコピーされて、`a` と `b` が **同じ1つのオブジェクトを指す** ようになります。どこも指さない参照は `null` です。

{% include figure.html src="day2/reference.svg" alt="Order a = new Order(…) と書くと、オブジェクトはメモリのどこかに作られ、変数 a にはその置き場所を指す参照が入る。Order b = a と書くと、参照がコピーされ、a と b は同じ1つのオブジェクトを指す。オブジェクトは増えない。" caption="図2-6　変数に入っているのは、オブジェクトの置き場所（参照）" %}

C 言語などでは、置き場所を指すものを **ポインタ** と呼びます。Java の参照は、ポインタから「番地を足し引きする」などの危ない操作をなくしたもので、考え方は同じです。参照はクラスのフィールドにも入れられるので、「オブジェクトからオブジェクトへ矢印をつなぐ」ことができます。この考え方は、このあとの `LinkedList` のほか、Day 4 のハッシュや Day 8 の木でも使います。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`b = a` でオブジェクトがコピーされると思う**：`b` の中身を書き換えると、`a` から見ても変わっている（同じオブジェクトだから）。2節「途中に足す・消すと、後ろがずれる」のコードのように「渡されたリストそのものを書き換える」メソッドでは、呼び出し元の変数が指しているリストが変わる
- **`==` で中身を比べる**：オブジェクトの `==` は「同じオブジェクトを指しているか」を比べる。中身が同じかを比べるなら `equals`（Day 4 で詳しく扱う）
</div>

### 連結リストのしくみ

**連結リスト** は、配列とは逆の考え方のデータ構造です。要素を1つずつ別の箱（**ノード**）に入れ、各ノードに「次のノードはどこか」を指す参照（矢印）を持たせて、つないでいきます。ノードは、メモリの上でばらばらの場所にあってかまいません。リストの側は、先頭のノード（`first`）と要素の数（`size`）を覚えておきます。

```java
// 連結リストの基本の形（説明のための例）
class Node<E> {
    E item;         // このノードの値
    Node<E> next;   // 次のノード。最後のノードなら null
}
// リストは、先頭のノード first と、要素の数 size を覚えておく
```

{% include figure.html src="day2/linked-basic.svg" alt="上：連結リストは、値と「次の要素への矢印」を持つ箱（ノード）を、矢印でつないだもの。先頭のノードを first で覚えておく。先頭に x を足すときは、新しいノードを作って矢印をつなぎ替えるだけなので O(1)。下：添字3（先頭から4つ目）の c を読むには、先頭から矢印を3回たどる。添字 i まで i 回たどるので O(n)。" caption="図2-7　連結リストのしくみ：先頭に足すのは O(1)、i 番目を読むのは O(n)" %}

- **先頭に足す・先頭を消す**：矢印をつなぎ替えるだけで、ほかの要素は動かしません。**O(1)** です。配列（図2-2）とは逆です。
- **i 番目を読む**：場所を計算で求められないので、先頭から矢印を i 回たどります。**O(n)** です。これも配列（図2-1）とは逆です。

### LinkedList の操作と計算量

Java の `LinkedList` は、この形に、「末尾のノード」と「前のノード」への参照も足したものです。だから、先頭だけでなく、末尾の出し入れも O(1) です。i 番目を読むときは、近いほうの端からたどりますが、真ん中あたりは件数に比例して遠くなるので、最悪 O(n) のままです（くわしい中身は、6節「もう少し詳しく」）。

| 操作 | `ArrayList` | `LinkedList` |
|---|---|---|
| i 番目を読む（`get(i)`） | **O(1)** | O(n) |
| 末尾に足す（`add(x)`） | ならして O(1) | O(1) |
| 先頭に足す・先頭を消す | O(n) | **O(1)** |
| 途中に足す・消す（番号を指定） | O(n)（ずらす） | O(n)（たどる） |
| 全件を順に読む（拡張 for 文） | O(n) | O(n) |

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
表を見ると、`LinkedList` が速いのは「先頭の出し入れ」だけです。途中に足す・消すのも、場所までたどるのに O(n) かかるので、`ArrayList` と変わりません。業務のコードでは、**ほとんどの場面で `ArrayList` を選びます**。先頭と末尾の両方から出し入れしたいとき（キューやスタック）は、`LinkedList` ではなく `ArrayDeque` を使います（Day 3）。
</div>

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`LinkedList` を `for (int i…)` と `get(i)` で回す**：`get(i)` のたびに近いほうの端からたどり直すので、全体で O(n²)。拡張 for 文で回す（Day 1 の演習4と同じ）
- **「途中に足すなら `LinkedList`」と思い込む**：足す場所までたどるのに O(n) かかるので、番号を指定して足すなら速くならない
</div>

## 5. 計算時間を測る <span class="sec-core">★重点</span>

「`get(i)` で全件を読む」処理を、`ArrayList` と `LinkedList` で比べます。Day 1 と同じく、**先にコードから見積もり**、そのあとで測って確かめます。

```java
static long sumByIndex(List<Integer> list) {
    long sum = 0;
    for (int i = 0; i < list.size(); i++) {
        sum += list.get(i);
    }
    return sum;
}
```

`ArrayList` なら、`get(i)` は O(1) なので、全体は n 回 × O(1) ＝ **O(n)**。件数を2倍にすると、時間は約2倍のはずです。

`ArrayList` で測った例です（時間はパソコンによって違います）。`ArrayList` は速いので、件数を多くしています。

```
== ArrayList を get(i) で全件読む ==
n =   250,000   時間 =      0.41 ms   前の件数との比 =
n =   500,000   時間 =      0.67 ms   前の件数との比 = ×1.7
n = 1,000,000   時間 =      1.42 ms   前の件数との比 = ×2.1
n = 2,000,000   時間 =      3.16 ms   前の件数との比 = ×2.2
n = 4,000,000   時間 =      7.75 ms   前の件数との比 = ×2.5
比の中央値 = ×2.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

見積もった O(n)（約 ×2）と合っています。`LinkedList` は、演習4で自分で見積もって、測ります。

## 6. もう少し詳しく <span class="sec-adv">発展</span>

### LinkedList の中身（基本の形に、2つを足したもの）

4節「連結リスト（LinkedList）」の図2-7 の基本の形には、末尾の扱いに弱点があります。

- **末尾に足すには、先頭から全部たどる**：最後のノードがどれかを覚えていないので、`next` が `null` のノードまで、毎回たどることになります（O(n)）。
- **末尾を消すには、1つ前を探してたどる**：末尾を消したら、1つ前のノードを新しい末尾にします。矢印は「次」向きしかないので、1つ前を知るには先頭からたどるしかありません（O(n)）。

Java の `LinkedList` は、この2つの弱点をなくすために、基本の形に次の2つを足しています。

1. **`last`**：リストの側で、先頭（`first`）に加えて **末尾のノード** も覚えておく → 末尾にたどらずに行ける
2. **`prev`**：各ノードに、「次」に加えて **前のノードへの参照** も持たせる → 末尾の1つ前が `last.prev` ですぐ分かる

`java.util.LinkedList` の中身を、説明のために簡単にすると、次のようになります。図2-7 のコードと比べると、`last` と `prev` が増えています（`size` は基本の形と同じく、要素の数を数え直さずに返すための記録です）。

```java
// java.util.LinkedList の中身を、説明のために簡単にしたもの
public class LinkedList<E> {
    Node<E> first;   // 先頭のノード
    Node<E> last;    // 末尾のノード（足したもの 1）
    int size;        // 要素の数

    static class Node<E> {
        E item;         // このノードの値
        Node<E> next;   // 次のノード。末尾のノードなら null
        Node<E> prev;   // 前のノード。先頭のノードなら null（足したもの 2）
    }
}
```

本物の `LinkedList` でも、フィールドの名前と形はこのとおりです。ただし、`Node` は `private` で、`first`・`last` も `java.util` パッケージの中からしか使えないので、自分のコードから直接さわることはできません。ふだんは `addFirst`・`get` などのメソッドを通して使います。

{% include figure.html src="day2/linkedlist-structure.svg" alt="LinkedList は、先頭のノードを指す first、末尾のノードを指す last、要素の数 size を持つ。各ノードは、値 item と、次のノードを指す next、前のノードを指す prev を持つ。先頭のノードの prev と、末尾のノードの next は null。first と last があるので、両端へはたどらずに行ける。prev があるので、末尾の1つ前もすぐ分かる。" caption="図2-8　LinkedList の中身：図2-7 に last と prev を足したもの" %}

このように、前後どちらにも矢印を持つ連結リストを **双方向の連結リスト** といいます。

{% include figure.html src="day2/linked-list.svg" alt="上：addFirst(x) は、新しいノード x を作り、x の next を a に、a の prev を x に、first を x に付け替えるだけなので O(1)。ほかのノードは動かさない。下：get(1) は、場所を計算で求められないので、端からたどる。LinkedList は、番号が件数の半分（切り捨て）より小さければ first から、そうでなければ last からたどる。x, a, b の3件で添字1（先頭から2つ目）の a なら、last が指す b から prev を1回たどる。近いほうの端から最大 n/2 回たどるので O(n)。" caption="図2-9　LinkedList：先頭に足すのは O(1)、i 番目を読むのは近い端からたどるので O(n)" %}

- **先頭・末尾に足す・消す**（`addFirst`・`addLast`・`removeFirst`・`removeLast`、末尾への `add`）：`first`・`last` から直接行けて、参照を付け替えるだけです。ほかのノードは動かしません。**O(1)** です。
- **i 番目を読む**（`get(i)`）：場所を計算で求められないので、端から1つずつたどります。`LinkedList` は、i が件数の半分（切り捨て）より小さければ `first` から `next` を、そうでなければ `last` から `prev` をたどります（図2-9 の `get(1)` は、3件の半分の 1 より小さくないので、`last` から `prev` を1回）。近いほうの端からでも最大 n/2 回たどるので **O(n)** です。

### LinkedList は、思ったより速くない

`LinkedList` の先頭への追加は O(1) ですが、実際に測ると、`ArrayList` の末尾への追加より遅いことがよくあります。理由は2つあります。

- **ノードごとに余分なメモリを使う**：値のほかに、前後の参照と、ノードというオブジェクトそのものの分のメモリが要ります。`ArrayList` は参照を1つ並べるだけです。
- **メモリの読み込みが遅くなる**：CPU は、メモリの近い場所をまとめて読み込んで（キャッシュ）速くしています。配列は隙間なく並んでいるのでまとめて読めますが、連結リストのノードはばらばらの場所にあるので、たどるたびに遠くのメモリを読むことになります。

計算量は「回数の増え方」の目安です。同じ O(1) や O(n) でも、1回の重さはデータ構造によって違います。迷ったら、Day 1 の方法で測って確かめます。

### 長さを変えられないリスト

`List.of(…)` で作ったリストは、要素を足すことも消すこともできません（呼ぶと `UnsupportedOperationException`）。`Arrays.asList(…)` で作ったリストは、要素の書き換えはできますが、長さは変えられません。中身が配列そのものだからです。取り除く処理を書くときは、渡されるリストが変更できるものかも確かめます。

## トピック：エンティティを入れるときの落とし穴 <span class="sec-core">★重点</span> {#entity-pitfalls}

[Day 1 のトピック「エンティティを入れるときの落とし穴」](day1#entity-pitfalls)の `OrderEntity`（注文1件を表すクラス。`equals` は書いていない）を `List` に入れると、`String` や `Integer` のときには気づきにくい問題が2つあります。

### 取り出して書き換えると、リストの中も変わる

`List` に入っているのは、注文そのものではなく、注文を指す **参照** です（1節「配列のしくみ」・4節「連結リスト（LinkedList）」）。`get(i)` で返ってくるのも参照のコピーで、注文は複製されません。取り出した注文を書き換えると、リストの中の注文も変わります。

```java
List<OrderEntity> orders = new ArrayList<>();
orders.add(new OrderEntity("A001", "M-00001", 1000));

// 悪い例：100円引きの金額を表示したいだけなのに、注文を書き換えている
OrderEntity order = orders.get(0);
order.setAmount(order.getAmount() - 100);
System.out.println(order.getAmount());           // 900

System.out.println(orders.get(0).getAmount());   // 900（リストの中の注文も変わっている）
```

このあとで `orders` の金額を合計すると、割引後の金額で計算されてしまいます。計算した値を使いたいだけなら、エンティティを書き換えず、別の変数に入れます。

```java
// 良い例：計算した値は別の変数に入れる（悪い例の続きではなく、最初から書いた場合）
List<OrderEntity> orders = new ArrayList<>();
orders.add(new OrderEntity("A001", "M-00001", 1000));

int discounted = orders.get(0).getAmount() - 100;
System.out.println(discounted);                  // 900
System.out.println(orders.get(0).getAmount());   // 1000（リストの中の注文は変わらない）
```

同じ注文を別の入れ物にも入れているときは、そちらから見ても変わります。「アルゴリズムとデータ構造とは」の[「List と Map は、同じ注文を指す別々の入れ物」の図](basics#shared-refs)を見てください（`Map` は Day 4 で学ぶので、ここでは「2つの入れ物の矢印が、同じ注文を指している」ことが分かれば十分です）。`new ArrayList<>(orders)` で別のリストを作っても、中の注文は同じものです。

### remove(Object) も equals で探す

`List` の `remove` には、番号を渡す `remove(int index)` と、取り除きたい要素を渡す `remove(Object o)` があります。`remove(Object o)` は、先頭から `equals` で比べ、最初に見つかった1件を取り除きます。そのため、Day 1 の `contains` と同じ問題が起きます。

```java
// orders には、上の良い例の注文 A001 が1件入っている
// target は、同じ注文番号の別のインスタンス（DB から取り直したものなど）
OrderEntity target = new OrderEntity("A001", "M-00001", 1000);

boolean removed = orders.remove(target);
System.out.println(removed);          // false（見つからなかった）
System.out.println(orders.size());    // 1（取り除かれていない）
```

見つからなくても例外は出ず、`false` が返るだけです。ID で取り除くなら、条件に ID の比較を書いた `removeIf` を使います。`remove(Object o)` が取り除くのは最初の1件だけですが、`removeIf` は **条件に合うものをすべて** 取り除きます。注文番号は重ならない前提なので、ここで取り除かれるのは1件です。

```java
// 注文番号が同じ注文を取り除く。取り除けたので true が返る
boolean removedById = orders.removeIf(o -> o.getOrderId().equals(target.getOrderId()));
```

`ArrayList` では、`remove(Object o)` も `removeIf` も1回 O(n) です。取り除きたい注文が何件もあるときは、ループの中で1件ずつ呼ばず、取り除く ID を `Set<String>` に入れておき、`removeIf` を1回だけ呼びます。

```java
// cancelledIds は、取り除く注文番号を入れた HashSet<String>
orders.removeIf(o -> cancelledIds.contains(o.getOrderId()));
```

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`get(i)` で取り出したものを、自分専用のコピーだと思って書き換える**：リストの中の注文も、同じ注文を指しているほかの入れ物から見た注文も変わる
- **`remove(Object)` の戻り値を見ない**：`equals` を書いていないエンティティでは、同じ ID でも取り除けないことがあり、例外も出ないので気づけない
</div>

<div class="callout" markdown="1">
**もっと知りたい人へ**：参照のしくみや、エンティティを複製する方法の詳しい話は、別の教材「[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)」の [Day 1](https://kj-saito-com.github.io/object_memory/day1)（参照のしくみ）と [Day 4](https://kj-saito-com.github.io/object_memory/day4)（複製する方法）で扱います。
</div>

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 伸びる配列 | `ArrayList` | `Array` | `list` |
| 末尾に足す（ならして O(1)） | `add(x)` | `push(x)` | `append(x)` |
| 先頭に足す・消す（O(n)） | `add(0, x)`・`remove(0)` | `unshift(x)`・`shift()` | `insert(0, x)`・`pop(0)` |
| 条件に合う要素をまとめて取り除く（O(n)） | `removeIf(…)` | `array.filter(…)`（新しい配列を作る） | `[x for x in a if …]`（新しいリストを作る） |
| 連結リスト | `LinkedList` | 標準にはない | 標準にはない（両端の出し入れは `collections.deque`） |

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript で `for (let i = 0; i < a.length; i++)` の中で `a.splice(i, 1)` すると、Java と同じく詰まってきた要素を飛ばし、O(n²) になります。`filter` を使います
- Python で `for x in a:` の中で `a.remove(x)` すると、同じように要素を飛ばします。内包表記で新しいリストを作ります
</div>

## 8. 演習

演習は4つで、すべて<span class="sec-core">★重点</span>です。演習1と演習3には<span class="sec-adv">発展</span>の追加問題があります。答えや計測の結果は、記録ファイル `notes/day2.md` に書きます。

### 演習1：計算量を見積もる <span class="sec-core">★重点</span>

次の (a)〜(g) の計算量を、O 記法で答えてください。`n` はリストの件数、または `for` でまわす回数です。コードは実行せず、読んで答えます。`notes/day2.md` に、**計算量と、その理由** を書きます。(g) は発展です。

```java
// (a)  list は ArrayList<String>（n 件入っている）
String middle = list.get(list.size() / 2);

// (b)  list は LinkedList<String>（n 件入っている）
String middle = list.get(list.size() / 2);

// (c)  list は空の ArrayList<Integer>
for (int i = 0; i < n; i++) {
    list.add(0, i);
}

// (d)  list は空の LinkedList<Integer>
for (int i = 0; i < n; i++) {
    list.addFirst(i);
}

// (e)  list は LinkedList<String>（n 件入っている）
for (String s : list) {
    System.out.println(s);
}

// (f)  list は空の ArrayList<Integer>
for (int i = 0; i < n; i++) {
    list.add(i);
}

// (g)  list は LinkedList<String>（n 件入っている）。発展
for (int i = 0; i < list.size(); i++) {
    System.out.println(list.get(i));
}
```

### 演習2：ArrayList を自分で作る <span class="sec-core">★重点</span>

`ArrayList` と同じしくみのクラス `MyArrayList` を完成させます。

- **ファイル**：`src/main/java/com/example/algo/day2/MyArrayList.java`
- **書き換える場所**：`// TODO: 演習2-1`（`add(int index, E element)` と `remove(int index)`）と、`// TODO: 演習2-2`（`grow` の容量の増やし方）
- **テスト**：`src/test/java/com/example/algo/day2/MyArrayListTest.java`

`size`・`get`・末尾への `add` は、できあがっています。

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day2.md` に書きます。
   - `add(int index, E element)` で要素を後ろにずらすとき、どちらの端からずらしますか。逆の端からずらすと、何が起きますか
   - 容量を「10個ずつ」増やすと、100万件を末尾に足し終えるまでに、要素のコピーは合計でおよそ何回起きますか。「約1.5倍ずつ」ならどうですか
2. `MyArrayListTest` を実行します。`add(index, x)` と `remove(index)` のテストと、容量の増え方のテスト（`容量は 10 → 15 → 22 → 33 と、約1.5倍ずつ増える`）、`末尾に100万件足しても1秒以内に終わる` が赤になることを確かめます。
3. 演習2-1：`add(int index, E element)` と `remove(int index)` を書きます。手順は `TODO` のコメントに書いてあります。
4. 演習2-2：`grow` の容量の増やし方を、「10個ずつ」から「今の容量の約1.5倍」に直します。`java.util.ArrayList` と同じく、「今の容量 ＋ 今の容量の半分（切り捨て）」にします。
5. もう一度 `MyArrayListTest` を実行し、11件すべて緑になれば完成です。容量が 10 → 15 → 22 → 33 と増えることも、テストで確かめています。

**ヒント**：要素をずらすところは、図2-2 を見ながら、紙に配列を書いて1つずつ動かしてみると分かりやすくなります。

### 演習3：壊れた削除ループを直す <span class="sec-core">★重点</span>

2節「途中に足す・消すと、後ろがずれる」の、番号で回しながら取り除くコードを直します。

- **ファイル**：`src/main/java/com/example/algo/day2/OrderCleaner.java`
- **書き換える場所**：`removeCancelled` メソッドの `// TODO: 演習3` の部分
- **テスト**：`src/test/java/com/example/algo/day2/OrderCleanerTest.java`

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day2.md` に書きます。
   - 今の `removeCancelled` の `rows.remove(i);` のすぐあとに、`i--;` を足したとします。2節「途中に足す・消すと、後ろがずれる」の2つの問題（結果がまちがう・遅い）のうち、どちらが直り、どちらが残りますか。それはなぜですか
   - 今の `removeCancelled` は、60万行（半分がキャンセル）の `ArrayList` だと遅くなります。1件取り除くたびに何が起きるからですか。全体の計算量はいくつですか
2. `OrderCleanerTest` を実行します。`キャンセルされた注文が続いていても、すべて取り除く` などが赤になることを確かめます。
3. `removeCancelled` を直します。条件は次のとおりです。
   - キャンセルされた注文が続いていても、すべて取り除く
   - 新しいリストは作らず、渡された `rows` そのものを書き換える。残す行の順番は変えない
   - 60万行（半分がキャンセル）の `ArrayList` でも1秒以内に終わる
4. もう一度 `OrderCleanerTest` を実行し、6件すべて緑になれば完成です。

`removeIf` を使ってかまいません。**発展**：`removeIf` を使わずに、1回の走査で残す行を前に詰めていく書き方でも書いてみてください（ヒント：「次に残す行を書き込む位置」を表す変数を1つ持ちます）。

### 演習4：ArrayList と LinkedList を測る <span class="sec-core">★重点</span>

5節「計算時間を測る」の測り方で、`LinkedList` も測ります。

- **ファイル**：`src/main/java/com/example/algo/day2/Exercise4Main.java`
- **書き換える場所**：`main` メソッドの `// TODO: 演習4` の部分

**手順**

1. 実行する前に、`ArrayList` と `LinkedList` それぞれについて、「`get(i)` で全件読む」処理の計算量をコードから見積もり、件数を2倍にしたら時間が約何倍になるはずかを、`notes/day2.md` の「予想」に書きます。
2. `// TODO: 演習4` の場所に、`LinkedList` を測るコードを書きます。上にある `ArrayList` の書き方をまねし、件数は 2,000件から始めて5段階（32,000件まで）にします。
3. 実行して、`notes/day2.md` の「実測」に次のことを書きます。
   - `ArrayList` と `LinkedList` の比の中央値と、最後の段の件数と時間
   - 同じくらいの時間がかかるのは、それぞれ何件のときか
   - 予想と実測を比べた考察：合っていたか。ずれていたら、コードの処理の回数と結びつけて、何が原因だと考えるか

## 9. Day 2 の完了チェック

次の★の4つがそろえば、Day 2 は完了です。演習2・3は JUnit で、演習1・4は講師が `notes/day2.md` を読んで確認します。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- ★ 演習1（講師が確認）：(a)〜(f) の **計算量と、その理由** が `notes/day2.md` に書いてある
- ★ 演習2（JUnit で確認）：**`MyArrayListTest` が11件すべて緑** になった。実装前の2つの問いにも答えてある
- ★ 演習3（JUnit で確認）：**`OrderCleanerTest` が6件すべて緑** になった。実装前の2つの問いにも答えてある
- ★ 演習4（講師が確認）：**コードからの予想・実測の結果・両者を比べた考察** が `notes/day2.md` に書いてある
- 発展：演習1の (g) に答えた。演習3を `removeIf` を使わずにも書いた
</div>

- **演習4は、倍率が目安（×2 や ×4）からずれても完了にできます。** 測った結果をそのまま記録し、ずれも含めて、コードの処理の回数と結びつけて説明できていれば完了です。

## 10. まとめ

{% include figure.html src="day2/summary.svg" alt="Day2のまとめ。1：配列（ArrayList）は、番号で読むのがO(1)、末尾に足すのがならしてO(1)、途中に足す・消すのがO(n)。2：連結リスト（LinkedList）は、先頭・末尾に足す・消すのがO(1)、番号で読むのがO(n)、全件を順に読むのがO(n)。3：落とし穴。番号で回してremoveすると飛ばし、O(n²)。容量を一定数ずつ増やすとO(n²)。LinkedListをget(i)で回すとO(n²)。removeIf、約1.5倍、拡張forで直す。4：迷ったら、ほとんどはArrayList。両端の出し入れはArrayDeque（Day3）。件数が分かっていれば容量を指定する。" caption="図2-10　Day 2 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 3 では、両端から出し入れする「スタック」と「キュー」を学び、`ArrayDeque` が配列を使ってどうやって両端の出し入れを O(1) にしているのかを見ます。
