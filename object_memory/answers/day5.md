---
layout: default
title: "Day 5: 誰が作るか：new と Factory、DI コンテナ - 解答例"
---
# Day 5: 誰が作るか：new と Factory、DI コンテナ - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：1日の受付処理で、番号が重複しないようにする

### 予想と実行結果

1. 番号は、1件目から順に `0410-001`・`0410-001`・`0410-002` です。
2. `OrderNumberGenerator` の実体は **2つ** です。`WebDesk` と `PhoneDesk` のコンストラクタが、1つずつ `new` しています。注文を受け付けても、採番器は増えません。

**書けていればよいこと**：予想は外れていてかまいません。「受付日が同じなので、同じ採番器だと思っていた」「受付処理が1つなので、採番器も1つだと思っていた」のように、**いくつあると思っていたか** と、図5-1 のどこが違ったかが書けていれば完了です。同じ引数で `new` しても、できるのは別々の実体です。

### 書き換える前の問い

1. 範囲は **1日の注文受付処理** です。1日の受付処理を表す `DailyReception` が、コンストラクタで1つ作り、2つの窓口に渡します。窓口が作ると、窓口の数だけできてしまいます。
2. **別の日の受付処理を作ったとき** です。`static` フィールドはクラスに1つだけなので、4月10日に3件受け付けたあとで4月11日の受付処理を作ると、番号は 001 ではなく 004 から始まります。テストでも、前のテストで進んだ番号が、次のテストに影響します。

### `WebDesk.java` のコンストラクタ

<!-- code-check: solutions/src/main/java/com/example/objmem/day5/WebDesk.java -->
```java
    public WebDesk(OrderNumberGenerator generator) {
        this.generator = generator;
    }
```

### `PhoneDesk.java` のコンストラクタ

<!-- code-check: solutions/src/main/java/com/example/objmem/day5/PhoneDesk.java -->
```java
    public PhoneDesk(OrderNumberGenerator generator) {
        this.generator = generator;
    }
```

### `DailyReception.java` のコンストラクタ

<!-- code-check: solutions/src/main/java/com/example/objmem/day5/DailyReception.java -->
```java
    public DailyReception(String receptionDate) {
        // 採番器は、1日の受付処理に1つ。作るのはここだけで、窓口には渡す
        OrderNumberGenerator generator = new OrderNumberGenerator(receptionDate);
        this.webDesk = new WebDesk(generator);
        this.phoneDesk = new PhoneDesk(generator);
    }
```

直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
1件目：0410-001 ノート（Web）
2件目：0410-002 ペン（電話）
3件目：0410-003 消しゴム（Web）
```

**解説**

- `generator` はローカル変数なので、コンストラクタが終わると変数はなくなります。それでも採番器の実体が残るのは、2つの窓口のフィールドが指しているからです。
- 雛形でも、`1つの窓口だけで受け付けると、番号は順に進む` は最初から緑でした。窓口ごとのテストだけでは、この問題は見つかりません。
- `new PhoneDesk(new OrderNumberGenerator(receptionDate))` と書くと、受け取る形に直してあっても、番号は重複します。大切なのは、受け取ることだけでなく、**同じものを渡す** ことです。
- `別の日の受付処理は、別々に 001 から数える` のテストは、採番器を `static` で1つにすると赤になります。範囲が狭すぎても、広すぎても、条件を満たしません。

## 演習2：実体をいくつ使っているかを読む

| | 表示される値 | 理由 |
|---|---|---|
| (a) | `1` | `new` が2回動いたので、`Counter` は2つ。`a1` を進めても、`a2` は進まない |
| (b) | `1` | `create()` は、呼ぶたびに `new` する。3回呼んだので `Counter` は3つでき、どれも 1 から始まる |
| (c) | `3` | `shared()` は、いつも同じ `SHARED` を返す。使った `Counter` は1つなので、3回目の `next()` は 3。`SHARED` は、クラスが使えるようになるときに作られたもので、`shared()` を呼んでも新しくは作られない |
| (d) | `3` | `create()` を呼んだのは1回なので、`Counter` は1つ。2人の受付係が、同じ `Counter` を使っている |
| (e) | `2` | `"web"` と `"phone"` で、`Counter` は2つ。2回目の `counterOf("web")` は、`Map` に入れておいたものを返す |
| (f) | `2` | 受付係は3人とも別の実体だが、`f1` と `f3` は、同じ `Counter` を受け取っている。`f2` が使ったのは、別の `Counter` |

(f) の最後の行まで実行したときの図は、次のとおりです。

<!-- code-check: skip 図を文字で書いたもの -->
```
f  → Counter1（最後の番号 2）
f1 → 受付係1 → Counter1
f2 → 受付係2 → Counter2（最後の番号 1）
f3 → 受付係3 → Counter1
```

**最後の問い**：いちばん近いのは `counterOf(…)` です。最初に頼まれたときに **作り**、`Map` に **取っておき**、次からは同じものを **渡す** からです。Spring の DI コンテナも、Bean の名前と実体を `Map` のように覚えています。違うのは、頼まれてからではなく、ふつうはアプリの起動時にまとめて作ることと、部品どうしの組み立てまで引き受けることです。`shared()` も同じものを渡しますが、1種類しか扱えません。理由が合っていれば、`shared()` と答えていてもかまいません。

**解説**

- (b) と (c) は、呼ぶ側の書き方がほとんど同じですが、結果が違います。ファクトリメソッドを使うときは、**毎回新しいのか、使い回しなのか** を、説明（Javadoc）や中のコードで確かめます。状態を持つものを返すメソッドでは、とくに大切です。
- (f) では、使う側（受付係）がいくつあるかと、使われる側（`Counter`）がいくつあるかは、別の話だということを確かめました。
