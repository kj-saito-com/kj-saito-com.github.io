---
layout: default
title: "Day 9: グラフ（BFS・DFS）と貪欲法・動的計画法の入口 - 解答例"
---
# Day 9: グラフ（BFS・DFS）と貪欲法・動的計画法の入口 - 解答例

完成版のプロジェクトは `algorithms_data_structures/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：探索の動きを追い、方法を選ぶ

### 1-1：幅優先探索

| 取り出した駅 | キューに残っている駅（前 → 後ろ） |
|---|---|
| P | Q, R |
| Q | R, S |
| R | S, T |
| S | T, U |
| T | U |
| U | （空） |

移動の回数は、P が 0、Q と R が 1、S と T が 2、U が 3 です。V と W には着きません。

**解説**

- R を調べるとき、S にはもう印があるので、キューに入れません。Q から見つけたときの 2 回が、一番少ない回数です。

### 1-2：深さ優先探索

- 順番：**P, Q, S, R, T, U**
- V と W は、お互いにはつながっていますが、P から行ける駅のどれともつながっていないので、入りません。

**解説**

- P から Q、S と進み、S のリストの順（Q, R, U）に見ます。Q は調べ終わっているので戻り、R へ進みます。R の先の T が行き止まりなので、S まで戻ってから、U へ進みます。

### 1-3：計算量

| | 答え | 理由 |
|---|---|---|
| (a) | O(V × E) | 辺を1本見るたびに `visited.contains` を1回呼ぶ。`ArrayList` なので、1回が O(V)。辺は全部で E 本（どちらの向きにも行けるなら 2E 回見るが、2倍は省く） |
| (b) | O(n log n) | 並べるのが O(n log n)。そのあとの `for` 文は、1件につき一定の手間なので O(n)。大きいほうの O(n log n) が残る |
| (c) | O(n × k) | n 個の欄を、それぞれ k 種類の箱で試す |

**解説**

- (a) は、`visited` を `HashSet` に変えれば、平均 O(V + E) になります。
- (c) の個数 n と箱の種類 k は、別々に増えるので、別の文字で書きます。

### 1-4：方法を選ぶ

| | 答え | 理由 |
|---|---|---|
| (d) | 幅優先探索 | 紹介の回数が一番少ない道順なので、近い順に調べる |
| (e) | 幅優先探索か深さ優先探索 | 行ける商品を全部調べるだけなので、順番は関係ない。どちらも O(V + E)。つながりが長いかもしれないなら、再帰でない書き方にする |
| (f) | どれでもない | 駅の間ごとに運賃が違うので、移動の回数が少ない道順が、安いとはかぎらない。運賃が0以上なら、`PriorityQueue` を使うダイクストラ法などを使う |
| (g) | 前提の順に並べる処理 | 先に読み込むものが全部終わってから、次を読み込む。循環していれば、設定のまちがいとして気づける |

### 1-5：箱の数

- (h) **5箱**（10個入りが1箱、1個入りが4箱）
- (i) **2箱**（7個入りが2箱）

### 1-6：表（発展）

| 個数 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| 箱の数 | 0 | -1 | 1 | -1 | 2 | 1 | 3 | 2 | 4 |

**解説**

- 3個は、5個入りは入らず、2個入りを使うと残りが1個です。1個は詰められない（-1）ので、3個も詰められません。
- 6個は、5個入りを使うと残りが1個で詰められず、2個入りを使うと残りが4個（2箱）なので、3箱です。大きい箱から順に使うと、5個入りを使ったところで1個余り、詰められません。

## 演習2：移動の回数が一番少ない道順を求める

### 実装する前の問い

1. **近い順に調べられなくなるからです。** スタックでは、あとに見つけた駅が先に出てくるので、1つの道を奥まで進みます。遠回りの道で先に見つけた駅に、多い回数のまま印が付き、あとで近い道から来ても直されません。
2. **同じ駅が、何度もキューに入ることがあります。** まだ取り出されていない駅には印がないので、別の駅から見つけるたびに、また入るからです。取り出したあとで印を調べ、もう調べた駅を飛ばせば、答えは正しくなりますが、キューが大きくなります。印を調べずに進むと、同じ駅を何度も調べることになります。

### `RouteFinder.java` の `fewestMoves`

<!-- code-check: solutions/src/main/java/com/example/algo/day9/RouteFinder.java -->
```java
    public int fewestMoves(String from, String to) {
        Map<String, Integer> moves = new HashMap<>();    // 駅 → from からの移動の回数。訪問済みの印も兼ねる
        Queue<String> queue = new ArrayDeque<>();
        moves.put(from, 0);
        queue.offer(from);
        while (!queue.isEmpty()) {
            String station = queue.poll();
            if (station.equals(to)) {
                return moves.get(station);
            }
            for (String next : neighbors.get(station)) {
                if (!moves.containsKey(next)) {
                    moves.put(next, moves.get(station) + 1);    // キューに入れるときに、印を付ける
                    queue.offer(next);
                }
            }
        }
        return -1;    // 行ける駅を全部調べても、to がなかった
    }
```

### `RouteFinder.java` の `route`

<!-- code-check: solutions/src/main/java/com/example/algo/day9/RouteFinder.java -->
```java
    public List<String> route(String from, String to) {
        Map<String, String> previous = new HashMap<>();    // 駅 → 1つ前の駅。訪問済みの印も兼ねる
        Queue<String> queue = new ArrayDeque<>();
        previous.put(from, null);    // from には、1つ前の駅がない
        queue.offer(from);
        while (!queue.isEmpty()) {
            String station = queue.poll();
            if (station.equals(to)) {
                return pathTo(to, previous);
            }
            for (String next : neighbors.get(station)) {
                if (!previous.containsKey(next)) {
                    previous.put(next, station);
                    queue.offer(next);
                }
            }
        }
        return new ArrayList<>();    // 着けない
    }
```

`pathTo` は、雛形に書いてあるものをそのまま使います。

**解説**

- `fewestMoves` では、`to` を見つけてキューに入れるときに返しても正解です。ただし、`from` と `to` が同じときに 0 を返すことを、別に書く必要があります。
- `route` で、駅ごとに「ここまでの道順のリスト」を写して持つ書き方もありますが、長い道では、写す手間とメモリが大きくなります。1つ前の駅だけを覚えて、最後にたどれば、道順の長さの分の手間で済みます。
- 印があるかどうかを `previous.get(next) == null` で調べると、出発した駅も「印がない」とみなされ、1つ前の駅が書き換わります。`pathTo` でたどると輪になるので、`containsKey` で調べます。
- `pathTo` が、先頭に入れる `path.add(0, station)` を使わないのは、毎回後ろをずらすので、道順が m 駅なら O(m²) になるからです（Day 2）。最後に入れていって、`Collections.reverse` で逆にしています。

## 演習3：バッチの実行順の、まちがいを直す

### 書き換える前に考えること

1. **取込、単価更新、集計、請求** の順です。請求は、取込と集計の両方が終わるまで動かせないので、最後になります。
2. **請求の前提のうち、取込が終わっただけで、請求がキューに入るからです。** 今のコードは「まだキューに入れていなければ、入れる」ので、幅優先探索と同じように、取込から1回で行ける単価更新と請求を、どちらもすぐに入れます。集計が終わったかどうかは、調べていません。

今のコードで、キューを追った例です。

| 取り出したジョブ | キューに残っているジョブ（前 → 後ろ） |
|---|---|
| 取込 | 単価更新, 請求 |
| 単価更新 | 請求, 集計 |
| 請求 | 集計 |
| 集計 | （空） |

単価更新と請求は、`HashMap` などから取り出した順にキューへ入るので、請求が先になり、「取込、請求、単価更新、集計」と並ぶこともあります。どちらでも、請求は集計より先に動いてしまいます。

`順番：前提が1つずつなら…` が緑なのは、どのジョブも前提が1つ以下だからです。前提が1つなら、それが終わったときに、前提は全部終わっています。

### ヒントの問い

- 請求が集計より先に並ぶ理由は、上の2のとおりです。
- 「A は B を待ち、B は A を待つ」のときは、**0件のリストを返します。** どちらのジョブも、まだ終わっていない前提の数が1なので、最初にキューに入るジョブがありません。`while` 文が1回もまわらずに終わり、並んだ数も調べないので、循環に気づきません。

### `JobOrder.java` の `order`

<!-- code-check: solutions/src/main/java/com/example/algo/day9/JobOrder.java -->
```java
    public List<String> order(Map<String, List<String>> prerequisites) {
        Map<String, Integer> remaining = new HashMap<>();        // ジョブ → まだ終わっていない前提の数
        Map<String, List<String>> nextJobs = new HashMap<>();    // ジョブ → それを前提にしているジョブ
        for (Map.Entry<String, List<String>> entry : prerequisites.entrySet()) {
            remaining.put(entry.getKey(), entry.getValue().size());
            for (String prerequisite : entry.getValue()) {
                nextJobs.computeIfAbsent(prerequisite, k -> new ArrayList<>()).add(entry.getKey());
            }
        }

        Queue<String> queue = new ArrayDeque<>();    // 動かせるジョブ
        for (Map.Entry<String, Integer> entry : remaining.entrySet()) {
            if (entry.getValue() == 0) {
                queue.offer(entry.getKey());
            }
        }

        List<String> order = new ArrayList<>();
        while (!queue.isEmpty()) {
            String job = queue.poll();
            order.add(job);
            for (String next : nextJobs.getOrDefault(job, List.of())) {
                int count = remaining.get(next) - 1;    // 前提が1つ終わった
                remaining.put(next, count);
                if (count == 0) {                       // 前提が全部終わったので、動かせる
                    queue.offer(next);
                }
            }
        }
        if (order.size() < prerequisites.size()) {
            throw new IllegalStateException("前提が循環していて、動かせないジョブがあります（"
                    + (prerequisites.size() - order.size()) + "件）");
        }
        return order;
    }
```

### 2つのまちがい

- **1つ目：前提が1つ終わっただけで、動かしている**。`visited` で「初めて見つけたか」を調べるのではなく、`remaining` の数を1つ減らし、**0 になったとき** に入れる。0 になるのは1回だけなので、`visited` は要らなくなる。
- **2つ目：循環に気づかない**。最後に、並んだ数が全部のジョブの数より少なければ、例外を投げる。

**解説**

- 1つも並ばなかったとき（`order.isEmpty()`）だけ例外にすると、一部だけが循環しているときに気づけません。並んだ数を、全体の数と比べます。
- `nextJobs` と `remaining` を先に作っておくので、ジョブの数を V、前後関係の数を E とすると、平均 O(V + E) です。1件並べるたびに、全部のジョブから動かせるものを探し直すと、O(V²) より遅くなります。

## 演習4：箱詰めを、動的計画法で直して測る

### `BoxPlanner.java` の `fewest`

<!-- code-check: solutions/src/main/java/com/example/algo/day9/BoxPlanner.java -->
```java
    public int fewest(int[] sizes, int count) {
        int[] boxes = new int[count + 1];    // boxes[n]：n 個をちょうど詰めるときの答え。boxes[0] は 0
        for (int n = 1; n <= count; n++) {
            int best = -1;
            for (int size : sizes) {
                if (size <= n && boxes[n - size] != -1) {    // 最後の1箱を、size 個入りにしてみる
                    int candidate = boxes[n - size] + 1;
                    if (best == -1 || candidate < best) {
                        best = candidate;
                    }
                }
            }
            boxes[n] = best;
        }
        return boxes[count];
    }
```

**解説**

- 「詰められない」を表す値に、-1 の代わりに `Integer.MAX_VALUE` を使うときは、1 を足すと桁があふれて負の数になることに注意します（Day 6）。足す前に、詰められるかどうかを調べます。
- 貪欲法の答えが出たときだけそれを使い、-1 のときだけ計算し直す、という書き方では、6個を3箱と答えるまちがいが残ります。答えが出ることと、それが一番少ないことは別です。

### `Exercise4Main.java` の `main` に足すコード

<!-- code-check: solutions/src/main/java/com/example/algo/day9/Exercise4Main.java -->
```java
        // 動的計画法：100,000個から 3,200,000個まで、6段階で測る
        DoublingRunner.run("動的計画法（fewest）で、n 個を詰める", 100_000, 6, n -> {
            return () -> result = planner.fewest(SIZES, n);
        });
```

### 実行結果の例

時間はパソコンによって違います。呼び出しの回数は、どのパソコンでも同じです。

<!-- code-check: skip 実行結果 -->
```
== 式のとおりの再帰（slow） ==
n = 10   箱の数 =  3   呼び出し =           168 回   時間 =     0.011 ms
n = 20   箱の数 =  5   呼び出し =        20,736 回   時間 =     0.277 ms
n = 30   箱の数 =  8   呼び出し =     2,550,408 回   時間 =     5.492 ms
n = 40   箱の数 = 10   呼び出し = 313,679,521 回   時間 =   563.991 ms

== 動的計画法（fewest）で、n 個を詰める ==
n =   100,000   時間 =      0.20 ms   前の件数との比 =
n =   200,000   時間 =      0.40 ms   前の件数との比 = ×2.0
n =   400,000   時間 =      0.98 ms   前の件数との比 = ×2.5
n =   800,000   時間 =      1.91 ms   前の件数との比 = ×1.9
n = 1,600,000   時間 =      3.63 ms   前の件数との比 = ×1.9
n = 3,200,000   時間 =      6.59 ms   前の件数との比 = ×1.8
比の中央値 = ×1.9（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

**答えの例**

- 予想：動的計画法は O(n × k)。箱の種類 k は3のまま変わらないので、個数を2倍にすると約2倍。
- 実測：比の中央値は ×1.9 で、見積もりと合っている。式のとおりの再帰は、個数が10増えるごとに、呼び出しが約123倍になった。
- 考察の例：式のとおりの再帰では、40個を求めるのに約3億回の呼び出しが要る。動的計画法では、40個なら、40 × 3 = 120 回試すだけで済む。どちらも「最後の1箱を全部試す」という同じ式を使っているが、同じ個数の答えを何度も計算するか、1回だけ計算して覚えておくかが違う。

**解説**

- 動的計画法は、個数 n に比例した大きさの表を使います。320万個なら、`int` が320万個で約13 MB です。速さの代わりに、メモリを使っています。
