---
layout: default
title: "Day 5: 誰が作り、いくつできるか：new と使い回し、DI コンテナ - 解答例"
---
# Day 5: 誰が作り、いくつできるか：new と使い回し、DI コンテナ - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：見つけたエラーを、1つの入れ物に集める

### 予想と実行結果

1. `エラー：0件` と `3行を取り込みました` が表示されます。
2. `ErrorList` の実体は **3つ** です。`OrderImport`・`ProductChecker`・`QuantityChecker` が、1つずつ `new` しています。調べる行が増えても、入れ物は増えません。

**書けていればよいこと**：予想は外れていてかまいません。「どれも `errors` という名前なので、同じ入れ物だと思っていた」「取り込みが1回なので、入れ物も1つだと思っていた」のように、**いくつあると思っていたか** と、図5-1 のどこが違ったかが書けていれば完了です。

### 書き換える前の問い

1. 範囲は **1回の取り込み** です。1回の取り込みを表す `OrderImport` が1つ作り、2つのチェックに渡します。チェックが作ると、チェックの数だけできてしまいます。
2. **2回目の取り込みをしたとき** です。`static` フィールドはクラスに1つだけなので、1回目のエラーが残っています。間違いを直したファイルを取り込んでも、前のエラーが表示されて、また中止になります。テストでも、前のテストのエラーが、次のテストに混ざります。

### `ProductChecker.java` のフィールドとコンストラクタ

<!-- code-check: solutions/src/main/java/com/example/objmem/day5/ProductChecker.java -->
```java
    private final ErrorList errors;

    /**
     * @param errors 見つけたエラーを足す入れ物
     */
    public ProductChecker(ErrorList errors) {
        this.errors = errors;
    }
```

### `QuantityChecker.java` のフィールドとコンストラクタ

<!-- code-check: solutions/src/main/java/com/example/objmem/day5/QuantityChecker.java -->
```java
    private final ErrorList errors;

    /**
     * @param errors 見つけたエラーを足す入れ物
     */
    public QuantityChecker(ErrorList errors) {
        this.errors = errors;
    }
```

### `OrderImport.java` のフィールドとコンストラクタ

<!-- code-check: solutions/src/main/java/com/example/objmem/day5/OrderImport.java -->
```java
    private final ErrorList errors;
    private final ProductChecker productChecker;
    private final QuantityChecker quantityChecker;

    public OrderImport() {
        // エラーの入れ物は、1回の取り込みに1つ。作るのはここだけで、チェックには渡す
        this.errors = new ErrorList();
        this.productChecker = new ProductChecker(errors);
        this.quantityChecker = new QuantityChecker(errors);
    }
```

直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
エラー：2件
2行目：商品名がありません
3行目：数量は1以上にしてください
取り込みを中止しました
```

**解説**

- 雛形でも、`間違いのない行だけなら、エラーは0件` と `別の取り込みのエラーは混ざらない` は最初から緑でした。間違いのないデータだけで試していると、この問題は見つかりません。
- `new QuantityChecker(new ErrorList())` と書くと、受け取る形に直してあっても、数量のエラーは集まりません。大切なのは、受け取ることだけでなく、**同じものを渡す** ことです。
- `別の取り込みのエラーは混ざらない` のテストは、入れ物を `static` で1つにすると赤になります。`static` のまま、コンストラクタで毎回作り直しても、`2つの取り込みを作っても、それぞれのエラーだけが入っている` が赤になります。2つ目を作ったときに、1つ目の取り込みが見る入れ物まで入れ替わるからです。範囲が狭すぎても、広すぎても、条件を満たしません。
- チェックが見つけたエラーを `check` の戻り値で返し、`OrderImport` が自分のリストに足す書き方もあります。入れ物を共有しなくて済むので、チェックが少なければ、こちらも分かりやすい書き方です。この演習では、1つを作って渡す練習のために、入れ物を渡す形にしています。

## 演習2：実体をいくつ使っているかを読む

| | 表示される値 | 理由 |
|---|---|---|
| (a) | `1` | `new` が2回動いたので、`Counter` は2つ。`a1` に足しても、`a2` は増えない |
| (b) | `1` | `create()` は、呼ぶたびに `new` する。3回呼んだので `Counter` は3つでき、どれも 1 から始まる |
| (c) | `3` | `shared()` は、いつも同じ `SHARED` を返す。使った `Counter` は1つなので、3回目の `add()` は 3。`SHARED` は、クラスが使えるようになるときに作られたもので、`shared()` を呼んでも新しくは作られない |
| (d) | `3` | `create()` を呼んだのは1回なので、`Counter` は1つ。2つの入口が、同じ `Counter` を使っている |
| (e) | `2` | `"east"` と `"west"` で、`Counter` は2つ。2回目の `counterOf("east")` は、`Map` に入れておいたものを返す |
| (f) | `2` | 入口は3つとも別の実体だが、`f1` と `f3` は、同じ `Counter` を受け取っている。`f2` が使ったのは、別の `Counter` |

(f) の最後の行まで実行したときの図は、次のとおりです。

<!-- code-check: skip 図を文字で書いたもの -->
```
f  → Counter1（2人）
f1 → 入口1 → Counter1
f2 → 入口2 → Counter2（1人）
f3 → 入口3 → Counter1
```

**最後の問い**：いちばん近いのは `counterOf(…)` です。最初に頼まれたときに **作り**、`Map` に **取っておき**、次からは同じものを **渡す** からです。Spring の DI コンテナも、Bean の名前と実体を `Map` のように覚えています。違うのは、頼まれてからではなく、ふつうはアプリの起動時にまとめて作ることと、部品どうしの組み立てまで引き受けることです。`shared()` も同じものを渡しますが、1種類しか扱えません。理由が合っていれば、`shared()` と答えていてもかまいません。

**解説**

- (b) と (c) は、呼ぶ側の書き方がほとんど同じですが、結果が違います。メソッドから実体を受け取るときは、**毎回新しいのか、使い回しなのか** を、説明（Javadoc）や中のコードで確かめます。状態を持つものを返すメソッドでは、とくに大切です。
- (f) では、使う側（入口）がいくつあるかと、使われる側（`Counter`）がいくつあるかは、別の話だということを確かめました。
