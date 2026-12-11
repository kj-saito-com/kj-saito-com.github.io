---
layout: default
title: "Day 2: Factory ― 送料の部品を、設定を使って組み立てる"
---
# Day 2: Factory ― 送料の部品を、設定を使って組み立てる

見直し前の Day 2「部門ごとの承認ルールをどう分ける？」は、[旧 Day 2]({{ '/old-day2' | relative_url }})に移しました。

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 通常便の送料無料ラインを設定から受け取るようにすると、送料の部品（`StandardShipping`）は、その値を渡さないと作れなくなる
2. 設定から値を取り出して部品を作る仕事を、送料を出す各画面（呼び出し元）が受け持つか、部品を作る処理（`forMethod`）に任せるかで、呼び出し元が知っている範囲が変わる
3. どちらで進めるかは、設定の項目が増えたときに直す場所と、呼び出し元ごとに違う値を使いたいかどうかを見て決める
</div>

## この日のゴール

- 二つの直し方で、カートの送料表示と注文の確定が、それぞれ何を知っているかを、コードの行を指して説明できる
- お急ぎ便の重さの境目も設定できるようにするとき、それぞれの直し方で直す場所を挙げられる

**目安**：30分。このページのコードを読むだけで進められます。Java を動かす必要はありません。Day 1 の3節「計算を任せると何が変わるか」の、送料の計算を部品に任せる形を読んでいることを前提にします。

## 1. 何が変わるのか（5分）

あなたは Day 1 に続いて、通販サイトの注文処理を担当しています。4月のお急ぎ便の改定（重さで2段階にする）は、送料の計算を部品に任せる形で入れました。Day 1 の4節「今回はどちらを選ぶか」で `switch` のままにすると決めた人も、この回は、部品に任せる形になったコードから始めます。

販促の担当者から、次の依頼が届きました。

> 通常便の送料無料ライン（今は5,000円）を、管理画面から変えられるようにしてほしいです。売れ行きを見ながら4,000円に下げたり、5,000円に戻したりしたいので、そのたびにリリースを待ちたくありません。

管理画面と、そこで入力した値を保存する処理は、別の担当者が作りました。保存した設定は、`ShopSettings` という型で取り出せます。

<!-- code-check: FactoryVersion.java -->
```java
record ShopSettings(int freeShippingThreshold) {}
```

`freeShippingThreshold` が送料無料ライン（円）です。設定をどこから取り出すかは、このページでは扱いません。カートを表示するときと、注文を確定するときに、その時点の設定を取り出して渡すものとします。

送料を出している場所は2か所です。

- **カートの送料表示**（`CartPage`）：カートの画面で、今の中身なら送料がいくらかを表示する
- **注文の確定**（`Checkout`）：注文を確定するときに、送料を足して支払う合計を出す

この2か所は、同じ注文・同じ設定なら、同じ送料を出さなければなりません。設定は変わっていないのに、カートでは「送料無料」と表示し、確定したら600円になった、ということがあってはいけません。

なお、カートを表示したあと、確定する前に管理画面で値が変わった場合は、確定するときの設定で計算し直し、新しい送料を利用者に示してから確定する、という決まりにします（そのための画面は、この回では扱いません）。

## 2. 今のコード（5分）

通常便の部品は、送料無料ラインの5,000円をコードに直接書いています。

<!-- code-check: BeforeVersion.java -->
```java
class StandardShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return order.subtotal() >= 5_000 ? 0 : 600;
    }
}
```

部品を選ぶ処理（`forMethod`）は、Day 1 と同じです。

<!-- code-check: BeforeVersion.java -->
```java
class ShippingFeeCalculators {
    static ShippingFeeCalculator forMethod(ShippingMethod method) {
        return switch (method) {
            case STANDARD -> new StandardShipping();
            case EXPRESS -> new ExpressShipping();
            case STORE_PICKUP -> new StorePickup();
        };
    }
}
```

カートの送料表示と注文の確定は、どちらも `forMethod` で部品を受け取り、送料を出しています。

<!-- code-check: BeforeVersion.java -->
```java
class CartPage {
    int shippingFee(Order order) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod());
        return calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod());
        return orderService.totalPrice(order, calculator);
    }
}
```

カートの中身も、注文（`Order`）と同じ形で持っているものとします。`Order`・`ShippingFeeCalculator`・`OrderService`、お急ぎ便（改定後の計算）と店舗受け取りの部品は、Day 1 と同じです。

### 部品が、送料無料ラインを受け取るようにする

まず、通常便の部品が5,000円を自分で決めず、作るときに受け取るようにします。この変更は、このあとの二つの直し方で共通です。

<!-- code-check: FactoryVersion.java -->
```java
class StandardShipping implements ShippingFeeCalculator {
    private final int freeShippingThreshold;

    StandardShipping(int freeShippingThreshold) {
        this.freeShippingThreshold = freeShippingThreshold;
    }

    @Override
    public int feeFor(Order order) {
        return order.subtotal() >= freeShippingThreshold ? 0 : 600;
    }
}
```

`StandardShipping(int freeShippingThreshold) { … }` はコンストラクタ（`new` で部品を作るときに動く処理）です。受け取った送料無料ラインを、フィールド `freeShippingThreshold` にしまっておき、`feeFor` で使います。

これで、通常便の部品は `new StandardShipping()` とは書けなくなりました。作るときに、送料無料ラインを渡す必要があります。ところが、今 `new StandardShipping()` を書いている `forMethod` は、設定を受け取っていません。送料無料ラインを設定から取り出して部品に渡す仕事を、どこに置くかを決める必要があります。

## 3. 二つの直し方（12分）

どちらの直し方でも、カートの送料表示と注文の確定は、引数で設定（`ShopSettings`）を受け取ります。違うのは、受け取った設定を、それぞれがどう使うかです。

### 案A：呼び出し元が、設定から値を取り出して部品を作る

通常便のときだけ、カートの送料表示と注文の確定が、設定から送料無料ラインを取り出して、`new StandardShipping(…)` で部品を作ります。ほかの配送方法は、今までどおり `forMethod` に頼みます。

<!-- code-check: CallerVersion.java -->
```java
class CartPage {
    int shippingFee(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = order.shippingMethod() == ShippingMethod.STANDARD
                ? new StandardShipping(settings.freeShippingThreshold())
                : ShippingFeeCalculators.forMethod(order.shippingMethod());
        return calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = order.shippingMethod() == ShippingMethod.STANDARD
                ? new StandardShipping(settings.freeShippingThreshold())
                : ShippingFeeCalculators.forMethod(order.shippingMethod());
        return orderService.totalPrice(order, calculator);
    }
}
```

`forMethod` は通常便の部品を作れなくなったので、通常便で呼ばれたら例外を投げるようにします。

<!-- code-check: CallerVersion.java -->
```java
class ShippingFeeCalculators {
    static ShippingFeeCalculator forMethod(ShippingMethod method) {
        return switch (method) {
            case STANDARD -> throw new IllegalArgumentException("通常便は、送料無料ラインを渡して作る");
            case EXPRESS -> new ExpressShipping();
            case STORE_PICKUP -> new StorePickup();
        };
    }
}
```

`case STANDARD` を `new StandardShipping(5_000)` のように、これまでの値で作るようにしておく手もありそうです。ただそうすると、通常便でも `forMethod` を呼んでしまった呼び出し元だけが、管理画面の値ではなく5,000円で計算します。管理画面で4,000円に下げたあと、カートは「送料無料」、確定では600円、というずれが起きても、コンパイルも実行も止まりません。例外にしておけば、その呼び出し元を動かした時点で気づけます。

### 案B：forMethod に設定を渡し、そこで部品を組み立てる

`forMethod` が設定を受け取り、通常便の部品を作るときに、送料無料ラインを取り出して渡します。

<!-- code-check: FactoryVersion.java -->
```java
class ShippingFeeCalculators {
    static ShippingFeeCalculator forMethod(ShippingMethod method, ShopSettings settings) {
        return switch (method) {
            case STANDARD -> new StandardShipping(settings.freeShippingThreshold());
            case EXPRESS -> new ExpressShipping();
            case STORE_PICKUP -> new StorePickup();
        };
    }
}
```

カートの送料表示と注文の確定は、受け取った設定を、そのまま `forMethod` に渡すだけです。

<!-- code-check: FactoryVersion.java -->
```java
class CartPage {
    int shippingFee(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod(), settings);
        return calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod(), settings);
        return orderService.totalPrice(order, calculator);
    }
}
```

`forMethod` は、引数を一つ足しただけで、`static` メソッドのままです。送料の部品は、これまでどおり `forMethod` の中で `new` して作ります。部品を作るのに要る値を引数で受け取れば、`ShippingFeeCalculators` のほうのインスタンスを作らなくても、`ShippingFeeCalculators.forMethod(…)` と呼ぶだけで組み立てられます。

### 呼び出し元が知っていること

二つの案で、カートの送料表示と注文の確定（呼び出し元）が知っていることを比べます。

| 知っていること | 案A | 案B |
| --- | --- | --- |
| 設定の中の、送料無料ラインの項目（`freeShippingThreshold()`） | 呼び出し元（2か所） | `forMethod` |
| 通常便の部品の作り方（`StandardShipping` のコンストラクタ） | 呼び出し元（2か所） | `forMethod` |
| 通常便だけは `forMethod` に頼まない、という決まり | 呼び出し元（2か所） | （決まり自体がない） |
| 呼び出し元が、設定について知っていること | 中の項目まで | `ShopSettings` を受け取って渡すことだけ |

案Aでは、呼び出し元が `settings.freeShippingThreshold()` の行を持ち、設定の中身と通常便の部品の作り方を知っています。案Bでは、呼び出し元のコードに、設定の項目も、`StandardShipping` という名前も出てきません。知っているのは、設定を `forMethod` に渡せば部品が返ってくる、ということだけです。

次の注文の例では、二つの案の送料は同じになり、カートの送料と確定の送料もそろいます（この教材のコードで確かめています）。

| 設定の送料無料ライン | 配送方法 | 商品の合計 | カートの送料 | 確定の送料 |
| --- | --- | --- | --- | --- |
| 5,000円 | 通常便 | 4,000円 | 600円 | 600円 |
| 5,000円 | 通常便 | 5,000円 | 0円 | 0円 |
| 4,000円 | 通常便 | 3,800円 | 600円 | 600円 |
| 4,000円 | 通常便 | 4,000円 | 0円 | 0円 |

管理画面で4,000円に下げると、4,000円ちょうどの注文は送料無料になります。

案Aにも利点があります。`forMethod` は設定を知らないままで済み、呼び出し元を読めば、どの設定の値で部品を作ったかがその場で分かります。また、呼び出し元ごとに違う値を使いたい場合（たとえば、会員向けのカートだけ別の送料無料ラインにする）は、値を決める場所が呼び出し元にあるほうが自然です。

部品を作る処理を、使う側から分けて1か所に置き、使う側には出来上がった部品だけを渡す考え方を、**Factory**（ファクトリ）と呼びます。Day 1 の `forMethod` は、配送方法に合った部品を選んで作るだけでした。案Bの `forMethod` は、部品を作るのに要る値を設定から取り出して渡すところまで受け持ちます。このように、部品を作って返す `static` メソッドは、static ファクトリメソッドとも呼ばれます（デザインパターンの本にある Factory Method パターンは、作る部品の種類をサブクラスで決める形で、これとは別のものです）。

<details markdown="1">
<summary>補足：部品が自分で設定を読みに行く書き方</summary>

`StandardShipping` が、`feeFor` の中で、設定を自分で取り出す書き方もあります（`SettingsStore` は、設定の保存先から今の値を返す部品という想定です）。

```java
@Override
public int feeFor(Order order) {
    int threshold = SettingsStore.current().freeShippingThreshold();
    return order.subtotal() >= threshold ? 0 : 600;
}
```

この書き方なら、呼び出し元も `forMethod` も、今のまま変えずに済みます。その代わり、送料の部品が、設定の保存先とつながります。`feeFor` を呼ぶ側からは、どの値で計算したのかが見えません。また、「送料無料ラインが4,000円のとき」を試すには、保存先の値を書き換える準備が要ります。案A・案Bのように値を外から受け取る部品なら、`new StandardShipping(4_000)` と書くだけで試せます。

</details>

## 4. お急ぎ便の重さの境目も設定できるようにすると（8分）

物流の担当者から、次の連絡が届きました。

> はやて急便は、重さの境目（今は2kg）を見直すことがあるそうです。これも管理画面から変えられるようにしてください。

<div class="callout important" markdown="1">
<span class="box-title">先に考える</span>

お急ぎ便の重さの境目も設定できるようにすると、案A・案Bのそれぞれで、どのクラスのどこを直しますか。開かずに済むクラスはどれですか。
</div>

<details markdown="1">
<summary>自分の答えを書いてから開く（直す場所と考え方の例）</summary>

**どちらの案でも直すところ**

設定に重さの境目の項目を足し、お急ぎ便の部品が、作るときに境目を受け取るようにします。通常便の部品に送料無料ラインを渡したのと同じ形です。

<!-- code-check: FactoryExpressVersion.java -->
```java
record ShopSettings(int freeShippingThreshold, int expressWeightLimitGrams) {}
```

<!-- code-check: FactoryExpressVersion.java -->
```java
class ExpressShipping implements ShippingFeeCalculator {
    private final int weightLimitGrams;

    ExpressShipping(int weightLimitGrams) {
        this.weightLimitGrams = weightLimitGrams;
    }

    @Override
    public int feeFor(Order order) {
        return order.weightGrams() <= weightLimitGrams ? 900 : 1_400;
    }
}
```

**案A：呼び出し元の2か所と、forMethod を直す**

お急ぎ便も `forMethod` では作れなくなるので、`case EXPRESS` も例外にします。カートの送料表示と注文の確定は、どちらも、お急ぎ便の部品を自分で作るように直します。分かれ道が三つになるので、`switch` で書きます。

<!-- code-check: CallerExpressVersion.java -->
```java
ShippingFeeCalculator calculator = switch (order.shippingMethod()) {
    case STANDARD -> new StandardShipping(settings.freeShippingThreshold());
    case EXPRESS -> new ExpressShipping(settings.expressWeightLimitGrams());
    case STORE_PICKUP -> ShippingFeeCalculators.forMethod(order.shippingMethod());
};
```

この `switch` を、カートの送料表示と注文の確定の両方に書きます。よく見ると、Day 1 で `forMethod` に集めた「配送方法から部品を選んで作る処理」が、呼び出し元ごとに戻ってきています。送料を出す画面を3つ目（たとえば、商品ページの送料の目安）に増やす人も、この `switch` を書き写すことになります。

**案B：forMethod の1行を直す**

<!-- code-check: FactoryExpressVersion.java -->
```java
case EXPRESS -> new ExpressShipping(settings.expressWeightLimitGrams());
```

カートの送料表示と注文の確定は、もともと設定を `forMethod` に渡しているだけなので、開きません。

| 直すもの | 案A | 案B |
| --- | --- | --- |
| `ShopSettings`・`ExpressShipping` | 直す | 直す |
| `forMethod` | `case EXPRESS` を例外にする | `case EXPRESS` の1行 |
| カートの送料表示・注文の確定 | 2か所とも、部品を作る処理を書き直す | 開かない |

境目を2,000gから3,000gに変えると、2,500gのお急ぎ便は1,400円から900円になります。どちらの案でも、カートの送料と確定の送料は同じです（この教材のコードで確かめています）。

**考え方の例**

設定の項目が増えるたびに、案Aでは呼び出し元のすべてが直す対象になり、案Bでは `forMethod` だけが直す対象になります。どの呼び出し元も同じ設定の値で部品を作るなら、組み立てを `forMethod` に任せる案Bが、今回の変更に合っています。

一方、呼び出し元ごとに違う値を使う必要が出てきたら、その値は呼び出し元が決めることになります。その場合も、すべての組み立てを呼び出し元に戻すのではなく、呼び出し元ごとに違う値だけを `forMethod` に渡す、という分け方ができます。また、送料を出す場所が1か所だけで、設定の項目も一つなら、案Aでも直す場所は増えません。

</details>

## まとめ

依頼を受ける前、送料無料ラインは `StandardShipping` の中に5,000円と書かれていて、部品は何も受け取らずに作れました。値を外から受け取るようにしたことで、その値を設定から取り出して部品に渡す仕事が生まれ、それをどこに置くかが問題になりました。呼び出し元に置く案Aでは、呼び出し元が設定の項目と部品の作り方まで知ります。`forMethod` に置く案Bでは、呼び出し元は設定を渡すだけになり、そのぶん `forMethod` が設定の中身を知ります。どちらで進めるかは、設定の項目が増えたときに直す場所の数と、呼び出し元ごとに値を変えたいかどうかから決めます。
