---
layout: default
title: "Day 3: スタック・キュー・両端キュー - 解答例"
---
# Day 3: スタック・キュー・両端キュー - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：計算量を見積もる

| | 答え | 理由 |
|---|---|---|
| (a) | O(n) | `ArrayDeque` の `push` は、空きがあれば O(1)、配列を大きくする1回は O(n)、ならして O(1)。`pop` は O(1)。それぞれ n 回 |
| (b) | O(n²) | `add` は ならして O(1) だが、`ArrayList` の `remove(0)` は残りを全部前にずらすので O(n)。それを n 回 |
| (c) | O(n) | `ArrayDeque` の `offer` は `tail` を進めるだけ（配列を大きくするときも含め、ならして O(1)）、`poll` は `head` を進めるだけで O(1)。それぞれ n 回 |
| (d) | O(n) | `ArrayList` でも、末尾の出し入れはずらすものがない。`add` は ならして O(1)、`remove(size() - 1)` は O(1)。それぞれ n 回 |
| (e) | O(n) | `LinkedList` の `offer`・`poll` は、参照のつなぎ替えだけで O(1)。それぞれ n 回 |

**解説**

- (b) と (d) は、同じ `ArrayList` でも、取り出す端によって O(n²) と O(n) に分かれます。`ArrayList` をスタックとして末尾だけで使うのは速く、キューとして先頭から取り出すのは遅い、ということです。
- (c) と (e) はどちらも O(n) ですが、実際には `ArrayDeque` のほうが速いことが多いです（`LinkedList` はノードごとにメモリを使うため。Day 2 の発展）。

## 演習2：印刷の待ち行列を速くする

### 実装する前の問い

1. **`next()` のたびに、`ArrayList` の `remove(0)` が残りの要素を全部1つずつ前にずらすからです。** 1回の取り出しが O(n) で、n 件全部を取り出すと (n−1) + (n−2) + … + 1 回ずらすので、**O(n²)** です。50万件なら、約1,250億回のずらしになります。
2. **`ArrayDeque` は、先頭から取り出しても要素を動かさず、先頭の位置（`head`）を1つ進めるだけだからです。** 中の配列は輪のように使われていて、取り出した場所は空きになり、あとで後ろに足すときに使われます。1回の取り出しが O(1) なので、全部取り出しても O(n) です。

### `PrintQueue.java` のフィールド

<!-- code-check: solutions/src/main/java/com/example/algo/day3/PrintQueue.java -->
```java
    // キューは ArrayDeque で作る。先頭から取り出しても、残りの要素をずらさない（O(1)）
    private final Queue<String> jobs = new ArrayDeque<>();
```

### `PrintQueue.java` の `submit`・`next`・`size`

<!-- code-check: solutions/src/main/java/com/example/algo/day3/PrintQueue.java -->
```java
    public void submit(String job) {
        Objects.requireNonNull(job, "印刷の依頼に null は渡せません");
        jobs.offer(job);
    }
```

<!-- code-check: solutions/src/main/java/com/example/algo/day3/PrintQueue.java -->
```java
    public String next() {
        // poll は、空なら null を返す（remove は例外を投げる）
        return jobs.poll();
    }
```

`size` は `jobs.size()` のままです。ファイルの先頭の `import` も、`java.util.ArrayList`・`java.util.List` を `java.util.ArrayDeque`・`java.util.Queue` に変えます（`java.util.Objects` はそのまま）。

**解説**

- フィールドの型を `Queue<String>` にしたのは、「キューとして使う」ことをコードで示すためです。`Queue` には `offer`・`poll`・`peek` など、キューの操作だけがあるので、うっかり `get(i)` や途中への追加をすることがありません。
- 雛形の `next()` にあった「空なら `null`」の `if` 文は要らなくなりました。`poll()` が、空なら `null` を返すからです。`remove()` を使うと、空のときに例外（`NoSuchElementException`）になります。
- `submit` の1行目の `Objects.requireNonNull` は、`null` の依頼を受け付けないための決まりです。`next()` が `null` を「列が空」の合図に使うので、`null` を受け付けると区別できなくなります。`ArrayDeque` も `null` を入れられない（`offer(null)` は `NullPointerException`）ので、決まりとも合っています。

## 演習3：括弧の対応を調べる

### 実装する前の問い

1. **まだ閉じられていない開き括弧のうち、一番最後に出てきたものです。** 「`( [ ] )`」で `]` が来たとき、相手は直前の `[` です。外側の `(` は、内側の `[ ]` が閉じたあとで `)` の相手になります。「一番最後に入れたものから取り出す」のはスタックの操作そのものなので、開き括弧をスタックに積んでおけば、閉じ括弧が来たときに一番上と比べるだけで済みます。

### `BracketChecker.java` の `isBalanced`

<!-- code-check: solutions/src/main/java/com/example/algo/day3/BracketChecker.java -->
```java
    public boolean isBalanced(String text) {
        Deque<Character> stack = new ArrayDeque<>();
        for (char c : text.toCharArray()) {
            if (c == '(' || c == '[' || c == '{') {
                // 開き括弧は、あとで対になる閉じ括弧が来るまで積んでおく
                stack.push(c);
            } else if (c == ')' || c == ']' || c == '}') {
                // 閉じ括弧の相手は、「一番最後に積んだ開き括弧」でなければならない
                if (stack.isEmpty()) {
                    return false;
                }
                char open = stack.pop();
                if (!matches(open, c)) {
                    return false;
                }
            }
        }
        // 開き括弧が残っていれば、閉じられていない
        return stack.isEmpty();
    }
```

<!-- code-check: solutions/src/main/java/com/example/algo/day3/BracketChecker.java -->
```java
    private boolean matches(char open, char close) {
        return (open == '(' && close == ')')
                || (open == '[' && close == ']')
                || (open == '{' && close == '}');
    }
```

**解説**

- まちがいの見つけ方は3通りです。テストの名前と対応しています。
  - 閉じ括弧が来たのにスタックが空（`)(`、`())`）→ 相手のいない閉じ括弧
  - 取り出した開き括弧と種類が違う（`([)]`）→ 閉じる順番がまちがい
  - 最後にスタックが空でない（`(()`）→ 閉じられていない開き括弧
- 文字列を1回だけ読み、1文字ごとの処理は O(1) なので、全体で O(n) です。
- スタックの中身は `char` ですが、`Deque` には基本型を入れられないので `Character` を使っています（自動で変換されます）。

## 演習4：キューとして測る

### `Exercise4Main.java`

<!-- code-check: solutions/src/main/java/com/example/algo/day3/Exercise4Main.java -->
```java
        // ArrayDeque（poll で取り出す）：250,000件から 4,000,000件まで、5段階で測る
        DoublingRunner.runFresh("ArrayDeque の poll で全件取り出す", 250_000, 5, n -> {
            Queue<Integer> queue = new ArrayDeque<>(numbers(n));
            return () -> drainArrayDeque(queue);
        });
```

### 実行結果の例

時間はパソコンによって違います。比の傾向を見てください。

<!-- code-check: skip 実行結果 -->
```
== ArrayList の remove(0) で全件取り出す ==
n =    20,000   時間 =      9.94 ms   前の件数との比 =
n =    40,000   時間 =     53.71 ms   前の件数との比 = ×5.4
n =    80,000   時間 =    227.93 ms   前の件数との比 = ×4.2
n =   160,000   時間 =    955.65 ms   前の件数との比 = ×4.2
比の中央値 = ×4.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）

== ArrayDeque の poll で全件取り出す ==
n =   250,000   時間 =      0.42 ms   前の件数との比 =
n =   500,000   時間 =      1.02 ms   前の件数との比 = ×2.4
n = 1,000,000   時間 =      2.38 ms   前の件数との比 = ×2.3
n = 2,000,000   時間 =      4.59 ms   前の件数との比 = ×1.9
n = 4,000,000   時間 =      9.71 ms   前の件数との比 = ×2.1
比の中央値 = ×2.3（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**

- 予想：`ArrayList` は、`remove(0)` が1回 O(n) で n 回なので O(n²)、約 ×4。`ArrayDeque` は、`poll` が1回 O(1) で n 回なので O(n)、約 ×2。
- 実測：`ArrayList` の比の中央値は約 ×4.2、`ArrayDeque` は約 ×2.3 で、どちらも予想と合っています。
- `ArrayList` の16万件（約 960 ms）より、`ArrayDeque` の400万件（約 10 ms）のほうが、件数が25倍なのに約100倍速く終わっています。
- 考察の例：`ArrayList` の最初の段が ×5 を超えているのは、件数が少ないうちは配列が CPU のキャッシュに収まり、1回のずらしが特に速かったためと考えられます。件数が増えると、比は見積もりの ×4 に近づいています。

**解説**

- `run` ではなく `runFresh` を使うのは、全部取り出すとキューが空になり、同じキューで2回目を測れないからです。`runFresh` は測るたびに `n -> { … }` を呼んでキューを作り直し、作り直す時間は測りません。もし取り出す処理の中で `new ArrayDeque<>(…)` を作ると、作る時間（これも O(n)）が混ざり、取り出すだけの時間が分からなくなります。
