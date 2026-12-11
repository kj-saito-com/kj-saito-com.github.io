---
layout: default
title: "Day 2: Factory ― 送料の部品を、設定を使って組み立てる"
---
# Day 2: Factory ― 送料の部品を、設定を使って組み立てる

見直し前の Day 2「部門ごとの承認ルールをどう分ける？」は、[旧 Day 2]({{ '/old-day2' | relative_url }})に移しました。

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 通常便の送料無料ラインを設定から受け取るようにすると、送料の部品（`StandardShipping`）は、その値を渡して作ることになる。部品を作るのは、Day 1 と同じ `forMethod` の1か所
2. `forMethod` に、送料無料ラインの値だけを渡すか、設定をまるごと渡すかで、呼び出す側と `forMethod` がそれぞれ知ることが変わる
3. どちらで進めるかは、使う設定の数と、設定が増えたときに直す場所を見て決める
</div>

## この日のゴール

- 二つの渡し方で、カートの送料表示・注文の確定・`forMethod` が、それぞれ何を知っているかを、コードの行を指して説明できる
- お急ぎ便の重さの境目も設定できるようにするとき、それぞれの渡し方で直す場所を挙げられる

**目安**：30分。このページのコードを読むだけで進められます。Java を動かす必要はありません。Day 1 の3節「計算を任せると何が変わるか」の、送料の計算を部品に任せる形を読んでいることを前提にします。

## 1. 何が変わるのか（5分）

あなたは Day 1 に続いて、通販サイトの注文処理を担当しています。4月のお急ぎ便の改定（重さで2段階にする）は、送料の計算を部品に任せる形で入れました。Day 1 の4節「今回はどちらを選ぶか」で `switch` のままにすると決めた人も、この回は、部品に任せる形になったコードから始めます。

販促の担当者から、次の依頼が届きました。

> 通常便の送料無料ライン（今は5,000円）を、管理画面から変えられるようにしてほしいです。売れ行きを見ながら4,000円に下げたり、5,000円に戻したりしたいので、そのたびにリリースを待ちたくありません。

管理画面で変えた値は、データベースに保存されます。保存と読み出しの処理は別の担当者が作り、読み出した設定は `ShopSettings` という型で受け取れます。

<!-- code-check: FactoryVersion.java -->
```java
record ShopSettings(int freeShippingThreshold) {}
```

`freeShippingThreshold` が送料無料ライン（円）です。このページでは、読み出した設定を使って、送料の部品をどう作るかを見ます。

送料を出している場所は、カートの送料表示（`CartPage`）と、注文の確定（`Checkout`）の2か所です。どちらも、読み出した設定を引数で受け取ることにします。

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

部品を作る処理（`forMethod`）は、Day 1 と同じです。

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

まず、通常便の部品が5,000円を自分で決めず、作るときに受け取るようにします。この変更は、このあとの二つの案で共通です。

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

これで、`forMethod` の `case STANDARD` は、送料無料ラインを渡して部品を作る必要があります。ところが、`forMethod` はまだその値を受け取っていません。カートの送料表示と注文の確定から、`forMethod` に何を渡すかを決めます。

## 3. 何を渡すか（12分）

どちらの案でも、部品を作るのは `forMethod` の1か所で、通常便・お急ぎ便・店舗受け取りのすべてを作ります。違うのは、`forMethod` が受け取るものです。

### 案A：送料無料ラインの値を渡す

`forMethod` は、送料無料ラインを `int` で受け取り、通常便の部品に渡します。

<!-- code-check: CallerVersion.java -->
```java
class ShippingFeeCalculators {
    static ShippingFeeCalculator forMethod(ShippingMethod method, int freeShippingThreshold) {
        return switch (method) {
            case STANDARD -> new StandardShipping(freeShippingThreshold);
            case EXPRESS -> new ExpressShipping();
            case STORE_PICKUP -> new StorePickup();
        };
    }
}
```

カートの送料表示と注文の確定は、設定から送料無料ラインを取り出して渡します。

<!-- code-check: CallerVersion.java -->
```java
class CartPage {
    int shippingFee(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod(), settings.freeShippingThreshold());
        return calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod(), settings.freeShippingThreshold());
        return orderService.totalPrice(order, calculator);
    }
}
```

### 案B：設定をまるごと渡す

`forMethod` は、設定（`ShopSettings`）を受け取り、通常便の部品を作るときに、送料無料ラインを取り出して渡します。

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

カートの送料表示と注文の確定は、受け取った設定を、そのまま渡します。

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

どちらの案でも、`forMethod` は引数を一つ足しただけで、`static` メソッドのままです。送料の部品は、これまでどおり `forMethod` の中で `new` して作ります。`ShippingFeeCalculators` のほうのインスタンスを作らなくても、`ShippingFeeCalculators.forMethod(…)` と呼ぶだけで組み立てられます。

### 比べると

| | 案A（値を渡す） | 案B（設定を渡す） |
| --- | --- | --- |
| カートと注文の確定が渡すもの | `settings.freeShippingThreshold()` | `settings` |
| 設定の中の、送料無料ラインの項目を知っているところ | カートと注文の確定 | `forMethod` |
| `forMethod` が受け取る型 | `int`（`ShopSettings` を知らない） | `ShopSettings` |

案Aは、使う設定が一つなら素直です。`forMethod` は `ShopSettings` という型に依存せず、ただの数を受け取るだけです。呼び出しの行を見れば、どの設定の値を渡しているかも分かります。案Bでは、カートと注文の確定は設定の中身を知らず、どの値を取り出すかは `forMethod` が決めます。

二つの案の送料は、次の例で同じになります。カートの送料表示と注文の確定でも同じです（この教材のコードで確かめています）。

| 設定の送料無料ライン | 配送方法 | 商品の合計 | 送料 |
| --- | --- | --- | --- |
| 5,000円 | 通常便 | 4,000円 | 600円 |
| 5,000円 | 通常便 | 5,000円 | 0円 |
| 4,000円 | 通常便 | 3,800円 | 600円 |
| 4,000円 | 通常便 | 4,000円 | 0円 |

管理画面で4,000円に下げると、4,000円ちょうどの注文は送料無料になります。

部品を作る処理を、使う側から分けて1か所に置き、使う側には出来上がった部品だけを渡す考え方を、**Factory**（ファクトリ）と呼びます。Day 1 の `forMethod` は、配送方法に合った部品を選んで作るだけでした。今回の `forMethod` は、部品を作るのに要る値も受け取って、組み立ててから返します。このように、部品を作って返す `static` メソッドは、static ファクトリメソッドとも呼ばれます（デザインパターンの本にある Factory Method パターンは、作る部品の種類をサブクラスで決める形で、これとは別のものです）。

<details markdown="1">
<summary>補足：部品が自分で設定を読みに行く書き方</summary>

`StandardShipping` が、`feeFor` の中で、設定を自分で読み出す書き方もあります（`SettingsStore` は、データベースから今の設定を読み出す部品という想定です）。

```java
@Override
public int feeFor(Order order) {
    int threshold = SettingsStore.current().freeShippingThreshold();
    return order.subtotal() >= threshold ? 0 : 600;
}
```

この書き方なら、呼び出す側も `forMethod` も、今のまま変えずに済みます。その代わり、送料の部品が、設定の保存先とつながります。`feeFor` を呼ぶ側からは、どの値で計算したのかが見えません。また、「送料無料ラインが4,000円のとき」を試すには、保存先の値を書き換える準備が要ります。案A・案Bのように値を外から受け取る部品なら、`new StandardShipping(4_000)` と書くだけで試せます。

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

**案A：forMethod の引数と、両方の呼び出しを直す**

`forMethod` は、境目も引数で受け取り、お急ぎ便の部品に渡します。

<!-- code-check: CallerExpressVersion.java -->
```java
static ShippingFeeCalculator forMethod(
        ShippingMethod method, int freeShippingThreshold, int expressWeightLimitGrams) {
    return switch (method) {
        case STANDARD -> new StandardShipping(freeShippingThreshold);
        case EXPRESS -> new ExpressShipping(expressWeightLimitGrams);
        case STORE_PICKUP -> new StorePickup();
    };
}
```

引数が増えたので、カートの送料表示と注文の確定の両方で、境目も取り出して渡すように直します。

<!-- code-check: CallerExpressVersion.java -->
```java
ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod(),
        settings.freeShippingThreshold(), settings.expressWeightLimitGrams());
```

**案B：forMethod の中で、境目を取り出す**

<!-- code-check: FactoryExpressVersion.java -->
```java
case EXPRESS -> new ExpressShipping(settings.expressWeightLimitGrams());
```

`forMethod` の `case EXPRESS` の1行だけを直します。カートの送料表示と注文の確定は、もともと設定をまるごと渡しているので、開きません。

| 直すもの | 案A | 案B |
| --- | --- | --- |
| `ShopSettings`・`ExpressShipping` | 直す | 直す |
| `forMethod` | 引数を足し、`case EXPRESS` で渡す | `case EXPRESS` の1行 |
| カートの送料表示・注文の確定 | 2か所とも、渡す値を足す | 開かない |

境目を2,000gから3,000gに変えると、2,500gのお急ぎ便は1,400円から900円になります。どちらの案でも同じ送料です（この教材のコードで確かめています）。

**考え方の例**

案Aは、使う設定が一つのうちは素直でした。ただ、設定の項目が増えるたびに、`forMethod` の引数と、すべての呼び出しが増えていきます。送料を出す画面が3つ目（たとえば、商品ページの送料の目安）に増えれば、その画面も、どの値をどの順に渡すかを知る必要があります。

案Bは、配送方法ごとに必要な設定が増えても、どの値をどの部品に渡すかを、`forMethod` の1か所で決められます。その代わり、`forMethod` は `ShopSettings` という型に依存します。

今回のように、配送方法ごとの設定が増えていくなら、案Bが合っています。送料に使う設定が送料無料ラインだけのまま、と分かっているなら、案Aでも十分です。

</details>

## まとめ

依頼を受ける前、送料無料ラインは `StandardShipping` の中に5,000円と書かれていて、`forMethod` は何も受け取らずに部品を作れました。値を外から受け取るようにしたことで、`forMethod` に何を渡すかを決める必要が出てきました。値だけを渡す案Aでは、呼び出す側が設定の項目を知り、`forMethod` は設定の型を知りません。設定をまるごと渡す案Bでは、呼び出す側は設定を渡すだけになり、`forMethod` が設定の中身を知ります。どちらで進めるかは、使う設定の数と、設定が増えたときに直す場所から決めます。
