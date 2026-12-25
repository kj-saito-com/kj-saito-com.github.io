---
layout: default
title: "Day 3: スタック・キュー・両端キュー"
---
# Day 3: スタック・キュー・両端キュー

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. スタックは「最後に入れたものから出す」（LIFO）、キューは「最初に入れたものから出す」（FIFO）。どちらも端の出し入れだけを使う
2. Java では、スタックにもキューにも `ArrayDeque` を使う。配列を輪のように使うので、両端から取り出すのは O(1)、足すのはならして O(1)
3. `ArrayList` の `remove(0)` でキューを作ると、1回 O(n)・全部で O(n²) になる。キューは `ArrayDeque` で作る
</div>

## この日のゴール

- スタックとキューの違い（LIFO と FIFO）を説明し、業務のどんな場面で使うかを挙げられる
- `ArrayList` の `remove(0)` でキューを作ると遅い理由を、Day 2 の図と結びつけて説明できる
- `ArrayDeque` が両端の出し入れを O(1) にしているしくみ（配列を輪のように使う）を説明できる
- スタックを使って、括弧の対応を調べる処理を書ける
- 書き換えるエンティティをスタックに積むとき、複製が必要な理由を説明できる

**準備**：Day 2 までと同じ `algorithms-exercises` プロジェクトを使います。Day 3 の演習は `com.example.algo.day3` パッケージにあります。演習4では、Day 1 で使った `DoublingRunner` を使います。

## 1. スタック：最後に入れたものから出す

**スタック** は、皿を積み重ねるように、要素を上に積んでいき、取り出すときも一番上から取るデータ構造です。最後に入れたものが最初に出てくるので、**LIFO**（Last In, First Out）といいます。

{% include figure.html src="day3/stack.svg" alt="スタックは、皿を積み重ねるように要素を上に積み、取り出すときも一番上から取る。A, B, C の順に push すると、pop では C, B, A の順に出てくる。出し入れはいつも一番上（片方の端）だけ。push はならして O(1)（配列を大きくするときがあるため）、pop は O(1)。" caption="図3-1　スタック：push で上に積み、pop で上から取る" %}

| 操作 | 意味 | Java（`Deque`） |
|---|---|---|
| push | 一番上に積む（ならして O(1)） | `push(x)` |
| pop | 一番上を取り出す | `pop()`（空なら例外） |
| peek | 一番上を見る（取り出さない） | `peek()`（空なら `null`） |

業務では、次のような「直前のものから順に戻る」処理で使います。

- **元に戻す（Undo）**：操作をするたびに積み、元に戻すときは最後の操作から取り出す
- **画面の「戻る」**：開いた画面を積み、戻るときは直前の画面から取り出す
- **括弧の対応のチェック**：開き括弧を積み、閉じ括弧が来たら一番上と比べる（6節「スタックで括弧の対応を調べる」・演習3）
- **メソッドの呼び出し**：Java の実行環境も、呼び出したメソッドを積んで、終わったら1つ前に戻ります（呼び出しのスタック。Day 5 の再帰で扱います）

## 2. キュー：最初に入れたものから出す

**キュー** は、レジの行列のように、後ろに並び、前から順に出ていくデータ構造です。最初に入れたものが最初に出てくるので、**FIFO**（First In, First Out）といいます。

{% include figure.html src="day3/queue.svg" alt="キューは、レジの行列のように、後ろに並び、前から順に出ていく。A, B, C の順に offer すると、poll では A, B, C の順に出てくる。前から出して後ろに入れるので、両方の端を使う。" caption="図3-2　キュー：offer で後ろに並び、poll で前から出る" %}

| 操作 | 意味 | Java（`Queue`） |
|---|---|---|
| offer | 後ろに並べる（ならして O(1)） | `offer(x)` |
| poll | 前から取り出す | `poll()`（空なら `null`） |
| peek | 前を見る（取り出さない） | `peek()`（空なら `null`） |

業務では、「受け付けた順に処理する」場面で使います。印刷の待ち行列、メール送信の待ち行列、受け付けたバッチ処理（1日分の注文の集計のように、たくさんのデータをまとめて処理すること）の実行待ちなどです。Day 9 のグラフの探索（幅優先探索）でも使います。

スタックとキューの違いは、**取り出す端** だけです。スタックは入れた端から取り出し、キューは反対の端から取り出します。

## 3. キューは ArrayDeque で作る <span class="sec-core">★重点</span>

### ArrayList でキューを作ると遅い

キューを、使い慣れた `ArrayList` で作ってみます。後ろに並べるのは `add(x)`、前から取り出すのは `remove(0)` です。

```java
List<String> queue = new ArrayList<>();
queue.add("A");                    // 後ろに並べる
String first = queue.remove(0);    // 前から取り出す
```

結果は正しいのですが、Day 2 で学んだとおり、`ArrayList` の `remove(0)` は、残りの要素を全部1つずつ前にずらします。1回が O(n) なので、n 件を全部取り出すと O(n²) です。

{% include figure.html src="day3/queue-cost.svg" alt="上：ArrayList の remove(0) で先頭の A を取り出すと、残りの B から E を全部1つずつ前にずらす（O(n)）。下：ArrayDeque の poll() は、要素を動かさず、先頭を指す位置 head を1つ進めるだけ（O(1)）。" caption="図3-3　先頭を取り出すとき：ArrayList は全部ずらす、ArrayDeque は先頭の位置を進めるだけ" %}

`ArrayDeque` の `poll()` は、要素を動かしません。「先頭はどこか」を表す位置（`head`）を1つ進めるだけなので、O(1) です。

### ArrayDeque は配列を輪のように使う

先頭の位置を進めていくと、配列の前のほうに空きができていきます。後ろに足していって配列の端まで来たら、どうするのでしょうか。`ArrayDeque` は、**配列の端と端がつながった輪** として使います。添字7の次は添字0に戻り、前のほうの空きを使います（このしくみを **リングバッファ** といいます）。

{% include figure.html src="day3/ring-buffer.svg" alt="長さ8の配列に、添字5から順に A, B, C, D, E が入っている。添字7の次は添字0に戻るので、D は添字0、E は添字1に入る。head は先頭（添字5）、tail は次に入れる場所（添字2）を指す。後ろに足すときは tail に入れて tail を進め、前から出すときは head から取って head を進める。端まで来たら0に戻る。配列がいっぱいになったら、大きい配列を作って並べ直す。" caption="図3-4　ArrayDeque は配列を輪のように使い、head と tail を進めていく" %}

- **後ろに足す**：`tail`（次に入れる場所）に入れて、`tail` を1つ進める。端まで来たら0に戻る
- **前から出す**：`head`（先頭）から取って、`head` を1つ進める。端まで来たら0に戻る
- **前に足す・後ろから出す**：`head` を1つ戻して入れる、`tail` を1つ戻して取る（5節「両端キュー（Deque）」）

どれも要素を動かさないので、取り出すのは O(1) です。足すのも、配列に空きがあれば O(1) です。配列がいっぱいのときだけは、Day 2 の `ArrayList` と同じく、大きい配列（小さいうちは約2倍、大きくなると約1.5倍）を作って全部並べ直すので、その1回は O(n) かかります。一定の倍率で大きくするので、並べ直しはたまにしか起きず、足すのは **ならして O(1)** です。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
Java でキューを作るときは、**`Queue<E> queue = new ArrayDeque<>();`** と書きます。スタックを作るときも、**`Deque<E> stack = new ArrayDeque<>();`** です。`ArrayDeque` の Javadoc にも、スタックとして使うなら `Stack` より、キューとして使うなら `LinkedList` より速いだろう、と書かれています。

キューなら、`offer(x)` で列の最後に並べ、`poll()` で先頭から取り出します（空なら `null`）。スタックなら、`push(x)` で積み、`pop()` で取り出します。
</div>

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`ArrayList` の `remove(0)` でキューを作る**：1回 O(n)、全部で O(n²)。件数が少ないうちは気づかない
- **`Stack` クラスを使う**：古いクラスで、`Vector`（`ArrayList` の古い版）を元にしているので、スタックと関係のない「途中への追加」などもできてしまう。Javadoc でも `Deque` を使うよう勧めている
- **`ArrayDeque` に `null` を入れる**：`ArrayDeque` は `null` を入れられない（`NullPointerException`）。`poll()` が「空なら `null`」を返すので、`null` を要素として使うと区別できなくなるため
- **`LinkedList` をキューにする**：計算量は O(1) で同じだが、Day 2 の発展で学んだとおり、ノードごとにメモリを使い、`ArrayDeque` より遅いことが多い
</div>

## 4. 計算時間を測る

キューとして使ったときの `ArrayList`（`remove(0)`）と `ArrayDeque`（`poll`）を比べます。n 件が並んだキューから、先頭から全部取り出す時間を測ります。いつもどおり、**先にコードから見積もり** ます。

全部取り出すとキューは空になるので、同じキューでもう一度測ることはできません。そこで、Day 1 の `DoublingRunner` に足した `runFresh` を使います。`runFresh` は、1回測るたびにキューを作り直し、**作り直す時間は測りません**。取り出す時間だけを比べられます。

```java
DoublingRunner.runFresh("ArrayList の remove(0) で全件取り出す", 20_000, 4, n -> {
    List<Integer> queue = new ArrayList<>(numbers(n));   // n 件のキューを作る（時間に入らない）
    return () -> drainArrayList(queue);                  // 全部取り出す時間だけを測る
});
```

`ArrayList` は、`remove(0)` が1回 O(n)、それを n 回なので、全体で **O(n²)**。件数を2倍にすると約4倍のはずです。

`ArrayList` で測った例です（時間はパソコンによって違います）。

```
== ArrayList の remove(0) で全件取り出す ==
n =    20,000   時間 =      9.94 ms   前の件数との比 =
n =    40,000   時間 =     53.71 ms   前の件数との比 = ×5.4
n =    80,000   時間 =    227.93 ms   前の件数との比 = ×4.2
n =   160,000   時間 =    955.65 ms   前の件数との比 = ×4.2
比の中央値 = ×4.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

見積もった O(n²)（約 ×4）と合っています。最初の段が ×5 を超えているのは、件数が少ないうちは配列が CPU のキャッシュに収まって特に速く、件数が増えて収まらなくなると1回のずらしが重くなるためと考えられます。`ArrayDeque` は、演習4で自分で見積もって、測ります。

## 5. 両端キュー（Deque） <span class="sec-adv" data-about="前からも後ろからも出し入れするメソッドと、「最近使った10件」のような使いどころ">発展</span>

`ArrayDeque` の `Deque` は、**両端キュー**（double-ended queue）の略です。前からも後ろからも、出し入れができます。スタックもキューも、両端キューの使い方の一部です。

| 操作 | 前の端 | 後ろの端 |
|---|---|---|
| 足す | `addFirst(x)`・`offerFirst(x)` | `addLast(x)`・`offerLast(x)` |
| 取り出す | `pollFirst()`・`removeFirst()` | `pollLast()`・`removeLast()` |
| 見る | `peekFirst()` | `peekLast()` |

- スタックの `push`・`pop`・`peek` は、`addFirst`・`removeFirst`・`peekFirst` と同じです（前の端を「上」として使う）
- キューの `offer`・`poll`・`peek` は、`offerLast`・`pollFirst`・`peekFirst` と同じです
- `add…`・`remove…` は、うまくいかないとき（空など）に例外を投げます。`offer…`・`poll…`・`peek…` は、`false` や `null` を返します

業務での両端キューの例は、「最近使ったものを、新しい順に最大10件だけ覚えておく」（使ったら前に足し、10件を超えたら後ろから捨てる）などです。

なお、`PriorityQueue` は名前に Queue と付いていますが、FIFO ではありません。「優先度の高いものから出す」キューで、Day 8 で中のしくみ（ヒープ）を学びます。

## 6. スタックで括弧の対応を調べる

スタックの典型的な使い方を1つ見ておきます。「`(a[b]c)`」のような文字列の括弧が、正しく対応しているかを調べる処理です。

閉じ括弧が来たとき、その相手になるのは、**まだ閉じられていない開き括弧のうち、一番最後に出てきたもの** です。「一番最後に入れたもの」を取り出すのは、スタックの得意な操作です。

{% include figure.html src="day3/brackets.svg" alt="「( [ ] )」を左から読む。( を積む、[ を積む。] が来たら一番上の [ と対になるので取り出す。) が来たら一番上の ( と対になるので取り出す。最後にスタックが空なら正しい。「( [ ) ]」では、) が来たとき一番上は [ なので、対にならず false。" caption="図3-5　開き括弧を積み、閉じ括弧が来たら一番上と比べる" %}

1. 開き括弧 `(` `[` `{` が来たら、スタックに積む
2. 閉じ括弧 `)` `]` `}` が来たら、スタックの一番上を取り出し、対になっているか比べる（スタックが空なら、相手がいないのでまちがい）
3. 最後まで読んだら、スタックが空かを調べる（開き括弧が残っていれば、閉じられていないのでまちがい）

1文字を見るたびに O(1) なので、長さ n の文字列で O(n) です。エディタが対応する括弧を探す処理や、HTML・JSON のタグや括弧の形を調べる処理も、同じ考え方です。

## トピック：エンティティを入れるときの落とし穴 <span class="sec-core">★重点</span> {#entity-pitfalls}

スタック（最後に入れたものから取り出す入れ物）の使い道の1つに、「元に戻す（Undo）」があります。書き換える前の状態を積んでおき、元に戻すときに、一番上から取り出します。

このとき、**書き換えている途中のエンティティをそのまま積むと、履歴まで変わってしまいます。** [Day 1 のトピック「エンティティを入れるときの落とし穴」](day1#entity-pitfalls)の `OrderEntity`（注文1件を表すクラス）で見てみます。

```java
// 悪い例：書き換える注文を、そのまま積んでいる
Deque<OrderEntity> history = new ArrayDeque<>();
OrderEntity order = new OrderEntity("A001", "M-00001", 1000);

history.push(order);       // 書き換える前の状態を残したつもり
order.setAmount(900);      // 金額を書き換える

order = history.pop();                    // 元に戻したい
System.out.println(order.getAmount());    // 900（1000 に戻らない）
```

スタックに積まれるのは、注文そのものではなく、注文を指す **参照** です（Day 2 の4節「連結リスト（LinkedList）」）。`history` の中の参照と変数 `order` は、同じ1つの注文を指しているので、`order` を書き換えると、履歴から見ても変わっています。

{% include figure.html src="day3/undo-copy.svg" alt="上：そのまま積むと、スタックの中の参照と変数 order が、同じ1つの注文を指す。order の金額を 900 に書き換えると、履歴から見ても 900 になり、1000 に戻せない。下：複製を積むと、スタックの中の参照は複製した注文を指し、変数 order は元の注文を指す。order の金額を 900 に書き換えても、履歴の複製は 1000 のまま残る。" caption="そのまま積むと履歴も変わる。複製を積めば、書き換える前の状態が残る" %}

直し方は、**積むときに複製する** ことです。同じ値を持つ新しい注文を作り、そちらを積みます。

```java
// 良い例：その時点の値を写した、新しい注文を積む（悪い例の続きではなく、最初から書いた場合）
Deque<OrderEntity> history = new ArrayDeque<>();
OrderEntity order = new OrderEntity("A001", "M-00001", 1000);

history.push(new OrderEntity(order.getOrderId(), order.getMemberId(), order.getAmount()));
order.setAmount(900);      // 金額を書き換える

order = history.pop();                    // 元に戻す（order が、積んでおいた複製を指すようになる）
System.out.println(order.getAmount());    // 1000（書き換える前の金額に戻った）
```

ここで戻るのは、変数 `order` が指す注文です。書き換えた注文を `List` などにも入れているときは、そちらは 900 の注文を指したままなので、入れ直すか、値を書き戻します。

キューでも同じです。処理待ちの列に入れたエンティティを、取り出される前に書き換えると、書き換えた後の値で処理されます。「入れた時点の値」で処理したいなら、入れるときに複製します。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`push` すれば、その時点の状態が保存されると思う**：積まれるのは参照だけ。状態を残すには、複製して積む
- **`OrderEntity copy = order;` で複製したつもりになる**：参照がコピーされるだけで、注文は1つのまま。`new` で新しい注文を作る
</div>

<div class="callout" markdown="1">
**もっと知りたい人へ**：上の書き方で足りるのは、フィールドが `String` や `int` のように、あとから中身が変わらない値だけだからです。エンティティの中に `List` や別のエンティティがあるときの複製は、別の教材「[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)」の [Day 4](https://kj-saito-com.github.io/object_memory/day4) で扱います。
</div>

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| スタック（O(1)） | `ArrayDeque` の `push`・`pop` | `Array` の `push`・`pop` | `list` の `append`・`pop()` |
| キュー（O(1)） | `ArrayDeque` の `offer`・`poll` | 標準にはない（読む位置を変数で進めるなど） | `collections.deque` の `append`・`popleft` |
| キューのつもりで先頭から取り出す（O(n)） | `ArrayList` の `remove(0)` | `Array` の `shift()` | `list` の `pop(0)` |

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `shift()` と Python の `pop(0)` は、Java の `remove(0)` と同じく、残りを全部前にずらすので O(n) です（Day 1 の「他の言語では」で見たとおり）。キューとしてたくさん使うなら、Python は `collections.deque` を、JavaScript は「次に読む位置」を変数で持つ書き方などを使います
- スタックとして末尾で出し入れする（`push`・`pop`、`append`・`pop()`）のは、どちらの言語でも O(1) です
</div>

## 8. 演習

演習は4つです。演習2が<span class="sec-core">★重点</span>（短縮して実施するときもやる）です。答えや計測の結果は、記録ファイル `notes/day3.md` に書きます。

### 演習1：計算量を見積もる

次の (a)〜(e) の計算量を、O 記法で答えてください。`n` は `for` でまわす回数です。`notes/day3.md` に、**計算量と、その理由** を書きます。

```java
// (a)  stack は空の ArrayDeque<Integer>
for (int i = 0; i < n; i++) {
    stack.push(i);
}
while (!stack.isEmpty()) {
    stack.pop();
}

// (b)  queue は空の ArrayList<Integer>
for (int i = 0; i < n; i++) {
    queue.add(i);
}
while (!queue.isEmpty()) {
    queue.remove(0);
}

// (c)  queue は空の ArrayDeque<Integer>
for (int i = 0; i < n; i++) {
    queue.offer(i);
}
while (!queue.isEmpty()) {
    queue.poll();
}

// (d)  stack は空の ArrayList<Integer>。末尾をスタックの「上」として使う
for (int i = 0; i < n; i++) {
    stack.add(i);
}
while (!stack.isEmpty()) {
    stack.remove(stack.size() - 1);
}

// (e)  queue は空の LinkedList<Integer>
for (int i = 0; i < n; i++) {
    queue.offer(i);
}
while (!queue.isEmpty()) {
    queue.poll();
}
```

### 演習2：印刷の待ち行列を速くする <span class="sec-core">★重点</span>

- **ファイル**：`src/main/java/com/example/algo/day3/PrintQueue.java`
- **書き換える場所**：`// TODO: 演習2` のフィールドと、`submit`・`next`・`size` の中身
- **テスト**：`src/test/java/com/example/algo/day3/PrintQueueTest.java`

`PrintQueue` は、印刷の依頼を受け付けた順に取り出す待ち行列（キュー）です。今は中で `ArrayList` を使い、`remove(0)` で取り出しています。

テストでは、50万件の依頼を入れて、全部取り出します。これは、ふだんの印刷待ちの件数ではなく、件数が多いときの処理の速さを調べる **負荷テスト**（わざと大きな負荷をかけて確かめるテスト）用の件数です。測るのは、プログラムが依頼を列に入れて取り出す時間です。実際の印刷はしないので、プリンターが紙に印刷する速さとは関係ありません。

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day3.md` に書きます。
   - 今の `PrintQueue` は、負荷テスト用の50万件を受け付けてから全部取り出すと遅くなります。`next()` を1回呼ぶたびに何が起きるからですか。全部取り出すときの計算量はいくつですか
   - `ArrayDeque` に変えると、なぜ速くなりますか。先頭から取り出すとき、中の配列では何が起きますか
2. `PrintQueueTest` を実行します。`50万件を受け付けてから全部取り出しても、1秒以内に終わる` だけが赤になることを確かめます。
3. フィールドを `ArrayDeque` に変え、`submit`・`next`・`size` を直します。条件は次のとおりです。
   - `next()` は、列が空なら `null` を返す（`ArrayDeque` の `poll()` と同じ決まり）
   - **印刷の依頼に `null` は渡せない**。`submit(null)` は `NullPointerException` を投げる。`next()` の `null` を「列が空」の合図に使うためで、`ArrayDeque` も `null` を入れられない。雛形の `submit` の1行目（`Objects.requireNonNull`）は、そのまま残す
4. もう一度 `PrintQueueTest` を実行し、6件すべて緑になれば完成です。50万件のテストでは、1秒以内に終わることに加えて、受け付けた50万件をすべて取り出せたことも確かめています。

### 演習3：括弧の対応を調べる

6節「スタックで括弧の対応を調べる」の手順で、括弧の対応を調べる処理を書きます。

- **ファイル**：`src/main/java/com/example/algo/day3/BracketChecker.java`
- **書き換える場所**：`isBalanced` メソッドの `// TODO: 演習3` の部分
- **テスト**：`src/test/java/com/example/algo/day3/BracketCheckerTest.java`

**手順**

1. **書き換える前に**、次の問いの答えを `notes/day3.md` に書きます。
   - 閉じ括弧が来たとき、その相手になる開き括弧は、それまでに出てきた開き括弧のうちどれですか。なぜスタックを使うとよいのですか
2. `isBalanced` を書きます。手順は `TODO` のコメントに書いてあります。スタックには `Deque<Character>`（`ArrayDeque`）を使います（雛形で用意してあります）。
3. `BracketCheckerTest` を実行し、5件すべて緑になれば完成です。

### 演習4：キューとして測る

4節「計算時間を測る」の測り方で、`ArrayDeque` も測ります。

- **ファイル**：`src/main/java/com/example/algo/day3/Exercise4Main.java`
- **書き換える場所**：`main` メソッドの `// TODO: 演習4` の部分

**手順**

1. 実行する前に、`ArrayList`（`remove(0)`）と `ArrayDeque`（`poll`）それぞれについて、n 件を全部取り出す処理の計算量をコードから見積もり、件数を2倍にしたら時間が約何倍になるはずかを、`notes/day3.md` の「予想」に書きます。
2. `// TODO: 演習4` の場所に、`ArrayDeque` を測るコードを書きます。上の `ArrayList` の書き方をまねして `runFresh` を使い、件数は 250,000件から始めて5段階（4,000,000件まで）にします。
3. 実行して、`notes/day3.md` の「実測」に、比の中央値と、最後の段の件数と時間、予想と実測を比べた考察を書きます。

## 9. Day 3 の完了チェック

Day 3 は通常 Day です。全部をやるときは、次の発展以外の4つがそろえば完了です。演習2・3は JUnit で、演習1・4は講師が `notes/day3.md` を読んで確認します。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1（講師が確認）：(a)〜(e) の **計算量と、その理由** が `notes/day3.md` に書いてある
- ★ 演習2（JUnit で確認）：**`PrintQueueTest` が6件すべて緑** になった。実装前の2つの問いにも答えてある
- 演習3（JUnit で確認）：**`BracketCheckerTest` が5件すべて緑** になった。実装前の問いにも答えてある
- 演習4（講師が確認）：**コードからの予想・実測の結果・両者を比べた考察** が `notes/day3.md` に書いてある
</div>

- **短縮して実施するときは、「この日の要点」と、★の付いた3節「キューは ArrayDeque で作る」とトピック「エンティティを入れるときの落とし穴」を読み、演習2をやります。** JUnit で確かめる完了条件は、`PrintQueueTest` が全件通ることです。
- 演習4は、倍率が目安（×2 や ×4）からずれても、測った結果を記録し、コードの処理の回数と結びつけて説明できていれば完了です。

## 10. まとめ

{% include figure.html src="day3/summary.svg" alt="Day3のまとめ。1：スタックは最後に入れたものから出す（LIFO）。push はならして O(1)、pop と peek は O(1)。括弧のチェック、元に戻す（Undo）などに使う。2：キューは最初に入れたものから出す（FIFO）。offer はならして O(1)、poll と peek は O(1)。順番待ちの処理などに使う。3：落とし穴。ArrayList の remove(0) でキューを作ると1回 O(n)、全部で O(n²)。Stack クラスは使わない。ArrayDeque に替える。4：Java では、スタックもキューも ArrayDeque。配列を輪のように使うので、両端から取り出すのは O(1)、足すのはならして O(1)。null は入れられない。" caption="図3-6　Day 3 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

次の Day 4 では、データが増えても、「含まれているか」を調べる平均の手間がほぼ一定のハッシュ（`HashMap`・`HashSet`）のしくみを、`HashMap` を自分で作りながら学びます。
