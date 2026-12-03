---
layout: default
title: "Day 5: 再帰：自分自身を呼び出すメソッド - 解答例"
---
# Day 5: 再帰：自分自身を呼び出すメソッド - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：止まるか、何回呼び出されるかを読み取る

### 1-1：止まらない理由と直し方

| | 止まらない理由 | 直し方 |
|---|---|---|
| (a) | **終了条件がない**。3, 2, 1 のあとも、0, -1, -2, … と呼び出し続ける | 先頭に `if (n <= 0) { return; }` を足す |
| (b) | **終了条件を通り過ぎる**。5 → 3 → 1 → -1 → … と進み、0 にならない（4 から始めれば 0 に着くので、止まる） | 終了条件を `n <= 0` にする |
| (c) | **問題が小さくならない**。`sumAll(n)` と、同じ `n` を渡している | `sumAll(n - 1)` を渡す |

**解説**

- 終了条件は、ちょうどの値（`n == 0`）よりも、範囲（`n <= 0`）で書くほうが、通り過ぎに強くなります。ただし、負の数を渡すこと自体がまちがいなら、入り口で `IllegalArgumentException` を投げるほうが、まちがいに早く気づけます。
- (b) は、偶数だけでテストしていると見つかりません。

### 1-2：計算量

| | 答え | 理由 |
|---|---|---|
| (d) | O(n) | n が1ずつ減るので、n + 1 回呼び出される。1回の手間は O(1) |
| (e) | O(log n) | n が半分ずつになるので、呼び出しは約 log₂n 回。1回の手間は O(1) |
| (f) | O(n) | どの部署でも1回ずつ、全部で n 回呼び出される。`for` 文がまわる回数も、全部の部署を合わせて n − 1 回 |
| (g) | O(2ⁿ) | 1回の呼び出しが、n − 1 で2回ずつ呼び出す。1回、2回、4回、8回、… と段ごとに2倍になり、全部で 2ⁿ⁺¹ − 1 回 |
| (h) | O(n²) | 呼び出しは n + 1 回だが、1回ごとに、残りを新しい `ArrayList` に写す。写す数は (n−1) + (n−2) + … + 1 + 0 |

**解説**

- (g) は、`branch(n - 1)` の結果を変数に入れて `2 * half` とすれば、呼び出しは1回ずつになり、O(n) です。同じ引数で2回呼び出しているのが、遅い原因です。
- (h) は、Day 1 の「隠れたループ」が再帰の中にある例です。リストを写さず、`sumList(list, index + 1)` のように「どこまで見たか」を渡せば O(n) になります。それでも、深さが件数と同じだけ増えるので、件数が多いと `StackOverflowError` になります。ふつうに `for` 文で書くのが一番です。

## 演習2：商品カテゴリをたどる

### 実装する前の問い

1. **子がないカテゴリでは、自分を呼び出さずに、自分の商品の数だけを返すことです。** 子がなければ `children()` は空のリストなので、`for` 文が1回もまわらず、そのまま `return` に進みます。`if` 文を書かなくても、「子がないなら呼び出さない」になっています。
2. **パソコンでは 2 + 30 + 10 = 42、家電では 1 + 42 + 5 = 48 です。** 家電で呼び出したとき、パソコンの下（ノートとデスクトップ）を自分で見に行くことはありません。パソコンが返した 42 を足すだけです。

### `CategoryTree.java` の `totalItems`

<!-- code-check: solutions/src/main/java/com/example/algo/day5/CategoryTree.java -->
```java
    public int totalItems(Category category) {
        int total = category.itemCount();
        // 子がなければ、ループは1回もまわらず、自分の数だけを返す（終了条件）
        for (Category child : category.children()) {
            total += totalItems(child);
        }
        return total;
    }
```

### `CategoryTree.java` の `addLines`

<!-- code-check: solutions/src/main/java/com/example/algo/day5/CategoryTree.java -->
```java
    private void addLines(Category category, int depth, List<String> lines) {
        // 子より先に自分の行を足すので、親が子の上に並ぶ
        lines.add("  ".repeat(depth) + category.name());
        for (Category child : category.children()) {
            addLines(child, depth + 1, lines);
        }
    }
```

**解説**

- `total` は、`totalItems` の中のローカル変数です。呼び出しごとに別々なので、子の計算と混ざりません。フィールドにすると、2回目に呼んだときに前の合計が残り、`2-1：2回続けて呼んでも、同じ合計になる` が赤になります。
- `lines` は、1つのリストの **参照** を渡しているので、どの深さの呼び出しも、同じリストに足していきます。
- `depth + 1` を渡しているところを `depth++` と書くと、子には増える前の値が渡り、しかも兄弟に進むたびに `depth` が増えてしまいます。
- カテゴリが n 個なら、`totalItems` は O(n) です。`toLines` も呼び出しは n 回ですが、字下げの空白を作る分、深いカテゴリほど行が長くなります。階層が数段なら、O(n) と考えてかまいません。

## 演習3：循環したカテゴリで止まらない処理を直す

### 実装する前の問い

1. **「ノート > パソコン > 家電」のように、下から上の順になります。** 今の順番では、親での呼び出しが終わって戻ってきたときに自分の名前を足すので、一番上のカテゴリの名前が最初に入ります。先に自分の名前を足すと、たどった順（下から上）に入ります。
2. **最初に渡されたカテゴリが輪の外にあり、たどった先の親どうしが循環しているときです。** たとえば、C3 の親が C2、C2 の親が C1、C1 の親が C2 なら、C3 → C2 → C1 → C2 → … と回り続け、C3 には戻りません。通った ID を全部覚えておけば、2回目の C2 で気づけます。

### `Breadcrumb.java` の `path`

<!-- code-check: solutions/src/main/java/com/example/algo/day5/Breadcrumb.java -->
```java
    public String path(String id, Map<String, CategoryRow> rowsById) {
        List<String> names = new ArrayList<>();
        addNames(id, rowsById, names, new HashSet<>());
        return String.join(" > ", names);
    }
```

### `Breadcrumb.java` の `addNames`

<!-- code-check: solutions/src/main/java/com/example/algo/day5/Breadcrumb.java -->
```java
    private void addNames(String id, Map<String, CategoryRow> rowsById, List<String> names, Set<String> visitedIds) {
        // add は、もう入っていれば false を返す。同じカテゴリに戻ってきたら、親子が循環している
        if (!visitedIds.add(id)) {
            throw new IllegalStateException("カテゴリの親子が循環しています：" + id);
        }
        CategoryRow row = rowsById.get(id);
        if (row == null) {
            throw new IllegalStateException("カテゴリがありません：" + id);
        }
        if (row.parentId() != null) {
            // 先に、一番上から親までの名前を足す
            addNames(row.parentId(), rowsById, names, visitedIds);
        }
        // そのあとで、自分の名前を足す
        names.add(row.name());
    }
```

ファイルの先頭に、`java.util.HashSet` と `java.util.Set` の `import` も足します。

**解説**

- `Set` の `add` は、新しく入れば `true`、もう入っていれば `false` を返します。「含まれているか調べる」と「入れる」を1行で書けます。
- `StackOverflowError` は、どのデータが悪いのかを教えてくれません。自分で例外を投げれば、メッセージの ID から、直すべきカテゴリがすぐに分かります。
- `visitedIds` をフィールドにして使い回すと、同じカテゴリで2回目に呼んだときに、循環していないのに例外になります（`2回続けて呼んでも、同じ結果になる` が赤になります）。
- 親は1つしかないので、この処理はまっすぐな繰り返しです。`while` 文で親をたどりながら名前を集め、最後に逆順にしてもかまいません。その場合も、循環の確認は必要です。この演習は「100段以内」という前提があるので再帰で書きましたが、何段あるか決められないデータなら、深くても `StackOverflowError` にならない `while` 文で書きます。

## 演習4：同じ計算を繰り返す再帰を直す

### `Fibonacci.java` の `fibFast`

<!-- code-check: solutions/src/main/java/com/example/algo/day5/Fibonacci.java -->
```java
    private long fibFast(int n, Map<Integer, Long> memo) {
        calls++;   // 呼び出された回数を数える（この行は残す）
        if (n <= 1) {
            return n;
        }
        Long known = memo.get(n);
        if (known != null) {
            return known;   // もう求めてあるので、計算しない
        }
        long result = fibFast(n - 1, memo) + fibFast(n - 2, memo);
        memo.put(n, result);
        return result;
    }
```

### 実行結果の例

呼び出しの回数は、どのパソコンでも同じです（`fast` は、書き方によって少し変わります）。時間はパソコンによって違います。

<!-- code-check: skip 実行結果 -->
```
== 式のとおりの再帰（slow） ==
n = 10   値 =          55   呼び出し =         177 回   時間 =     0.001 ms
n = 20   値 =       6,765   呼び出し =      21,891 回   時間 =     0.031 ms
n = 30   値 =     832,040   呼び出し =   2,692,537 回   時間 =     3.801 ms
n = 40   値 = 102,334,155   呼び出し = 331,160,281 回   時間 =   470.351 ms

== 結果を覚えておく再帰（fast） ==
n = 10   値 =          55   呼び出し =          19 回   時間 =     0.002 ms
n = 20   値 =       6,765   呼び出し =          39 回   時間 =     0.001 ms
n = 30   値 =     832,040   呼び出し =          59 回   時間 =     0.001 ms
n = 40   値 = 102,334,155   呼び出し =          79 回   時間 =     0.001 ms
```

**答えの例**

- 予想：`slow` は、n を1増やすごとに約1.6倍なので、10増やすと約120倍。`fast` は、どの n も1回しか計算せず、呼び出しは 2n − 1 回（O(n)）なので、n が 30 から 40 なら約1.3倍。
- 実測：`slow` の呼び出しは、約269万回から約3億3,116万回で、約123倍。`fast` は 59回から 79回で、約1.3倍。どちらも予想と合っています。
- 考察の例：`slow` の時間も、約3.8 ms から約470 ms と、約124倍になりました。呼び出しの回数と同じ割合で増えています。`fast` は、どの n でも 0.002 ms 以下で、短すぎて時間では違いが分からないので、回数で比べました。

**解説**

- 終了条件（`n <= 1`）と、`memo` を調べる順番は、どちらが先でもかまいません。大事なのは、**計算する前に調べ、計算したら入れてから返す** ことです。片方を忘れると、結果は正しいまま、回数が減りません。
- `memo` は、`fast` を呼ぶたびに新しく作っています。フィボナッチ数は変わらないので使い回してもよいのですが、業務のデータは変わるので、1回の計算ごとに作るほうが安全です。
- `fast` は、小さいほうから順に足していく `for` 文でも書けます。「小さい問題の答えを覚えておき、大きい問題に使う」という考え方は、Day 9 の動的計画法の入口です。
