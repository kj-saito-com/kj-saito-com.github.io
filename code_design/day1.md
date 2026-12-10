---
layout: default
title: "Day 1: Strategy ― 送料の計算方法を差し替える"
---
# Day 1: Strategy ― 送料の計算方法を差し替える

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 配送方法ごとの送料の計算を、注文処理の中の `switch` に書く形と、配送方法ごとの部品に任せる形（Strategy）を、同じ仕様のコードで読み比べる
2. メソッドに切り出すと、処理にまとまりと名前ができる。部品として渡すと、呼び出し側が知っている範囲そのものが変わる
3. どちらで進めるかは、今回の変更で直す場所と、増えるクラス・呼び出し先の両方を見て決める
</div>

## この日のゴール

- 送料の計算を注文処理の中に置く形と、別の部品に任せる形の違いを、コードの行を指して説明できる
- 今回の改定ならどちらで進めるかを選び、どんな変更が来たら判断を変えるかを説明できる

**目安**：30分。このページのコードを読むだけで進められます。Java を動かす必要はありません。ページの最後の「発展：期間限定の送料無料を足すなら」は任意で、30分に含みません。

## 1. 何が変わるのか（5分）

あなたは、ある通販サイトの注文処理を担当しています。注文を確定するときに、配送方法に応じた送料を足して、支払う合計を出しています。

| 配送方法 | 配送する会社 | 送料 |
| --- | --- | --- |
| 通常便 | やまびこ運輸 | 600円。商品の合計が5,000円以上なら無料 |
| お急ぎ便 | はやて急便 | 全国一律 1,000円 |
| 店舗受け取り | （配送しない） | 無料 |

配送会社の名前と料金は、この教材のための架空のものです。

物流の担当者から、次の連絡が届きました。

> はやて急便から、4月1日から料金が変わると案内がありました。全国一律1,000円をやめて、荷物の重さで決めるそうです。2kgまでは900円、2kgを超えると1,400円です。サイトの送料も4月1日に合わせてください。

ほかの配送方法の料金は変わりません。注文には、商品の合計金額のほかに、荷物の合計の重さも入っています（梱包する箱を選ぶのに、すでに使っています）。

直す必要があるのは、**お急ぎ便の送料の計算**です。これまでの改定は金額を書き換えるだけでしたが、今回は「重さによって金額が変わる」という、計算のしかたそのものの変更です。

## 2. 今のコードならどこを直すか（10分）

今のコードです。注文（`Order`）は、配送方法・商品の合計金額・重さ（グラム）を持っています。

<!-- code-check: SwitchVersion.java -->
```java
enum ShippingMethod { STANDARD, EXPRESS, STORE_PICKUP }

record Order(ShippingMethod shippingMethod, int subtotal, int weightGrams) {}
```

`STANDARD` は通常便、`EXPRESS` はお急ぎ便、`STORE_PICKUP` は店舗受け取りです。

注文処理（`OrderService`）の `totalPrice` が、送料を計算して合計を返します。

<!-- code-check: SwitchVersion.java -->
```java
class OrderService {
    int totalPrice(Order order) {
        int shippingFee = switch (order.shippingMethod()) {
            case STANDARD -> order.subtotal() >= 5_000 ? 0 : 600;
            case EXPRESS -> 1_000;
            case STORE_PICKUP -> 0;
        };
        return order.subtotal() + shippingFee;
    }
}
```

読み方を四つだけ補います。

- `record Order(…) {}` は、かっこの中の項目を持つ型を短く書く方法です（Java 16 から使えます）。項目と同じ名前の読み取り用のメソッドを Java が作るので、`order.subtotal()` や `order.weightGrams()` で値を取り出せます。
- `switch (…) { case 値 -> 式; … }` は、`case` に書いた値に合う行の式を、`switch` 全体の値にする書き方です（Java 14 から使えます）。ここでは、配送方法に合う行の金額が `shippingFee` に入ります。
- `a ? b : c` は、`a` が成り立てば `b`、成り立たなければ `c` になる式です。
- `5_000` の `_` は、桁を読みやすくするための区切りで、`5000` と同じ値です（Java 7 から書けます）。このページの金額や重さは、この書き方で書いています。

注文を確定する処理（`Checkout`）は、注文処理に合計を聞くだけです。

<!-- code-check: SwitchVersion.java -->
```java
class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order) {
        return orderService.totalPrice(order);
    }
}
```

<div class="callout important" markdown="1">
<span class="box-title">先に考える</span>

今回の改定で、どの行をどう書き換えますか。書き換えない行はどれですか。
</div>

<details markdown="1">
<summary>考えてから開く（直す行と、その理由）</summary>

書き換えるのは `case EXPRESS -> 1_000;` の1行だけです。たとえば次のようにします。

```java
case EXPRESS -> order.weightGrams() <= 2_000 ? 900 : 1_400;
```

重さは、注文がすでに `weightGrams()` で持っているので、引数を増やす必要もありません。通常便と店舗受け取りの行、合計を出す `return` の行は変わりません。

分岐は3つで、どの計算も1行に収まっています。このくらいなら、`switch` の行をその場で直すのは自然な選択です。直す場所はすぐ見つかり、読む人も `totalPrice` 一つを開けば、すべての送料が分かります。

</details>

## 3. 計算を任せると何が変わるか（10分）

直す前に、もう一つの書き方と比べておきます。今回の改定は、金額の書き換えではなく、お急ぎ便の計算のしかたの変更でした。配送方法ごとに計算のしかたが変わっていくなら、計算を配送方法ごとの部品に分けて持つ書き方もあります。同じ仕様をその形で書いたコードを読み、今回どちらの形で直すかを、根拠を持って決められるようにします。

### 送料を計算する部品

まず、「注文を受け取って、送料を返す」という呼び出し方だけを決めます。

<!-- code-check: StrategyVersion.java -->
```java
interface ShippingFeeCalculator {
    int feeFor(Order order);
}
```

`interface`（インターフェース）を使って、ここでは `feeFor` の呼び出し方だけを決めています。送料の計算そのものは、このインターフェースを実装（`implements`）するクラスが書きます。配送方法ごとに一つずつ作ります。

<!-- code-check: StrategyVersion.java -->
```java
class StandardShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return order.subtotal() >= 5_000 ? 0 : 600;
    }
}

class ExpressShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 1_000;
    }
}

class StorePickup implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 0;
    }
}
```

計算の中身は、2節の `switch` の各行と同じです。

### 注文処理は、渡された部品に送料を聞く

<!-- code-check: StrategyVersion.java -->
```java
class OrderService {
    int totalPrice(Order order, ShippingFeeCalculator calculator) {
        return order.subtotal() + calculator.feeFor(order);
    }
}
```

`OrderService` が送料について知っているのは、`calculator.feeFor(order)` で送料を返してもらえる、ということだけです。5,000円・600円・1,000円といった数字も、配送方法の種類も、このクラスには出てきません。

### 配送方法に合う部品を選ぶ処理は、ここに残る

`switch` がなくなったわけではありません。配送方法から部品を選ぶ処理として、別の場所に残ります。

<!-- code-check: StrategyVersion.java -->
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

注文を確定する処理（`Checkout`）は、2節では注文処理に合計を聞くだけでしたが、この形では、選んだ部品を注文処理に渡します。

<!-- code-check: StrategyVersion.java -->
```java
class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod());
        return orderService.totalPrice(order, calculator);
    }
}
```

2節の形では、`switch` の1か所が「どの配送方法か」と「いくらか」の両方を決めていました。この形では、`ShippingFeeCalculators.forMethod` が「どの部品を使うか」だけを決め、金額は部品の `feeFor` が決めます。

次の注文の例では、2節の形でも、この節の形でも、送料と合計は同じになります（節の最後の補足で見る、enum に部品を持たせる書き方でも同じです。どれもこの教材のコードで確かめています）。

| 配送方法 | 商品の合計 | 重さ | 送料 | 合計 |
| --- | --- | --- | --- | --- |
| 通常便 | 4,800円 | 1,200g | 600円 | 5,400円 |
| 通常便 | 5,000円 | 1,200g | 0円 | 5,000円 |
| お急ぎ便 | 3,000円 | 2,000g | 1,000円 | 4,000円 |
| お急ぎ便 | 3,000円 | 2,500g | 1,000円 | 4,000円 |
| 店舗受け取り | 2,000円 | 800g | 0円 | 2,000円 |

### 店のレジに置き換えると

ここで少しだけ、コードの役割を店のレジに置き換えます。2節の形は、レジ係が全部の配送会社の料金表を覚えていて、自分で送料を出すやり方です。この節の形は、受付の人が配送方法に合った会社の料金カードをレジ係に渡し、レジ係はそのカードで送料を出して、商品の代金に足すやり方です。レジ係（`OrderService`）は料金を覚えていません。カードを選ぶのは受付（`Checkout` と `forMethod`）、料金を知っているのはカード（`ExpressShipping` など）です。

レジの話はここまでです。コードに戻ります。

### メソッドに切り出すのと、何が違うか

2節のコードでも、送料の計算を同じクラスのメソッドに切り出すことはできます。

```java
class OrderService {
    int totalPrice(Order order) {
        return order.subtotal() + shippingFee(order);
    }

    private int shippingFee(Order order) {
        return switch (order.shippingMethod()) {
            case STANDARD -> order.subtotal() >= 5_000 ? 0 : 600;
            case EXPRESS -> 1_000;
            case STORE_PICKUP -> 0;
        };
    }
}
```

切り出すと、送料の計算にまとまりと `shippingFee` という名前ができ、`totalPrice` は読みやすくなります。ただ、送料の数字と配送方法の種類は、今も `OrderService` の中にあります。改定のたびに開くのも、`OrderService` です。

部品として渡す形では、`OrderService` が知っている範囲そのものが変わります。知っているのは `ShippingFeeCalculator` の `feeFor` だけで、送料の数字は部品のクラスに、どの部品を使うかは `forMethod` にあります。

### クラスを増やすと、読むときに何が変わるか

この形では、2節の `switch` の形になかったものが増えています。インターフェース `ShippingFeeCalculator` が1つ、配送方法ごとのクラスが3つ、部品を選ぶ `ShippingFeeCalculators` が1つです。`Checkout` も、部品を選んで渡す処理に変わりました。

読むときにたどる先も変わります。2節の形では、お急ぎ便の送料は `OrderService.totalPrice` を開けば見えました。この形では、`Checkout.confirm` → `ShippingFeeCalculators.forMethod` → `ExpressShipping.feeFor` とたどって、やっと 1,000円が出てきます。その代わり、お急ぎ便の計算は `ExpressShipping` の中だけに書かれ、ほかの配送方法の計算と同じメソッドに並ぶことはありません。

このように、計算のしかたを部品（オブジェクト）にして、使う側に渡し、差し替えられるようにする形を **Strategy**（ストラテジー）パターンと呼びます。この例では、`ShippingFeeCalculator` とそれを実装した各クラスが Strategy、それを使う `OrderService` が「使う側」です。

### 補足：選ぶ処理を enum に持たせる書き方

ここまでの形では、`forMethod` の `switch` で部品を選びました。この `switch` は、配送方法の enum に部品を持たせると、なくすこともできます。

<!-- code-check: EnumVersion.java -->
```java
enum ShippingMethod {
    STANDARD(new StandardShipping()),
    EXPRESS(new ExpressShipping()),
    STORE_PICKUP(new StorePickup());

    private final ShippingFeeCalculator calculator;

    ShippingMethod(ShippingFeeCalculator calculator) {
        this.calculator = calculator;
    }

    ShippingFeeCalculator calculator() {
        return calculator;
    }
}
```

`STANDARD(new StandardShipping())` は、定数 `STANDARD` を作るときに、コンストラクタへ `StandardShipping` の部品を渡す書き方です。`Checkout` は、注文の配送方法から部品を受け取るだけになります。

<!-- code-check: EnumVersion.java -->
```java
ShippingFeeCalculator calculator = order.shippingMethod().calculator();
```

配送方法と部品の対応を書くのは、`forMethod` でも enum でも1か所です。配送方法を足すときに対応を書き忘れるとコンパイルエラーになるのも、同じです（`forMethod` の `switch` は、`default` がないので、すべての配送方法を書かないとコンパイルできません）。違うのは次の2点です。

- **対応の置き場所**：配送方法の定義そのものに置くか、選ぶ専用のクラスに置くか。
- **`ShippingMethod` がつながる先**：enum に持たせると、`ShippingMethod` が送料の計算クラスに依存します。`Order` や画面の選択肢のように、送料と関係なく配送方法を使うところも、計算クラスとつながります。`forMethod` に分けておけば、`ShippingMethod` はただの一覧のままです。

もう一つ、enum の定数は、そのクラスが最初に使われたときに一度だけ作られ、コンストラクタに渡した部品はアプリが終わるまで変わりません。今回の計算は状態を持たないので、困ることはありません。日付などの条件で部品を切り替えたくなったときにどうなるかは、ページの最後の「発展：期間限定の送料無料を足すなら」で比べます。

この書き方でも、`OrderService` が知っているのは `ShippingFeeCalculator` の `feeFor` だけで、計算を配送方法ごとのクラスに任せるところは変わりません。変わったのは部品を選ぶ場所だけなので、これも Strategy パターンです。Strategy パターンが決めているのは、計算を部品にして使う側に渡すところまでで、部品をどこで選ぶかは決めていません。

## 4. 今回はどちらを選ぶか（5分）

<div class="callout important" markdown="1">
<span class="box-title">先に考える</span>

今回の改定（お急ぎ便を重さで2段階にする）なら、2節「今のコードならどこを直すか」の `switch` の形と、3節「計算を任せると何が変わるか」の部品に任せる形の、どちらで進めますか。次にどんな変更が来たら、その判断を変えますか。
</div>

<details markdown="1">
<summary>自分の答えを書いてから開く（考え方の例）</summary>

どちらを選んでも、直す場所と、増えるもの・たどる先を比べて説明できれば十分です。

**今回の変更で直す場所**

- `switch` の形：`OrderService` の `case EXPRESS` の1行を `case EXPRESS -> order.weightGrams() <= 2_000 ? 900 : 1_400;` にする
- 部品に任せる形：`ExpressShipping` の `feeFor` の1行を `return order.weightGrams() <= 2_000 ? 900 : 1_400;` にする。`OrderService` と、ほかの配送方法のクラスは開かない

どちらも直すのは1行です。

**増えるクラスと、たどる先**

今のコードは `switch` の形です。今回のために部品に任せる形へ移るなら、3節「計算を任せると何が変わるか」で見たクラス5つ（インターフェース1つ、配送方法ごとのクラス3つ、部品を選ぶクラス1つ）を足し、`Checkout` と `OrderService` も書き換えます。1行の改定のために、変更の範囲は注文処理の周り全体に広がります。読むときも、送料を見るのに3つのクラスをたどるようになります。

**今回の判断の例**

分岐は3つで、改定後のお急ぎ便の計算も1行に収まります。今回は `switch` の形のまま、その行を直す、という判断には十分な根拠があります。部品に任せる形を選ぶなら、その理由として、次に挙げるような変更が近いうちに来ると分かっていることを説明します。

**判断を変えるきっかけの例**

- ある配送方法の計算が長くなる。たとえば、地域・サイズ・離島の追加料金の表を使うようになり、`case` の1行に収まらなくなる
- 配送会社ごとに、改定の時期や担当者が別々で、別の会社の料金を直すたびに同じメソッドを開くことになる
- 配送方法がたびたび増える。部品に任せる形でも、クラスを1つ足し、`forMethod` に1行足す必要はあります。ただ、送料の計算そのものは、新しいクラスの中だけで書けます
- 同じ配送方法でも、期間限定の送料無料のように、日付などの条件で計算を切り替えたい。部品に任せる形なら、無料の部品を1つ足し、選ぶ処理に条件を足せば済み、注文処理と配送会社の料金のクラスは開きません。`switch` の形では、注文処理が日付とキャンペーンまで知ることになります（ページの最後の「発展：期間限定の送料無料を足すなら」に、直し方を並べています）

逆に、部品に任せる形で書いてあっても、どの計算も1行のままで、ほとんど変わらないなら、`switch` にまとめ直したほうが読みやすい、という判断もありえます。

</details>

## まとめ

送料の改定は、`switch` の形でも、部品に任せる形でも、1行の変更で済みました。違いが出たのは、注文処理がどこまで知っているかと、増えるクラス・たどる先です。`switch` の形では、注文処理が全部の送料を知っていて、1つのメソッドを開けば読めます。部品に任せる形では、注文処理は `feeFor` を呼ぶだけになり、そのぶん部品のクラスと、部品を選ぶ処理が増えます。どちらで進めるかは、今回の変更と、次に来そうな変更から決めます。

## 発展：期間限定の送料無料を足すなら

ここからは任意です。4節「今回はどちらを選ぶか」の「判断を変えるきっかけ」に挙げた、期間限定の送料無料を、それぞれの形に足すとどうなるかを比べます。仕様は架空のもので、「12月1日から7日までに確定した注文は、お急ぎ便の送料を無料にする」とします。お急ぎ便の料金は、改定前の1,000円のコードに足す場合で書きます。

### どの形でも共通の部品

期間かどうかの判定は、どの形でも同じものを使います。

<!-- code-check: CampaignStrategy.java -->
```java
class FreeShippingCampaign {
    static final LocalDate START = LocalDate.of(2026, 12, 1);
    static final LocalDate END = LocalDate.of(2026, 12, 7);

    static boolean isActive(LocalDate today) {
        return !today.isBefore(START) && !today.isAfter(END);
    }
}
```

今日の日付は、`Checkout` が受け取る `Clock`（今の時刻を返す部品）から `LocalDate.now(clock)` で得ます。`LocalDate.now()` を直接呼ぶと、テストで「12月1日の注文」を試せないためです。

<!-- code-check: CampaignStrategy.java -->
```java
class Checkout {
    private final OrderService orderService = new OrderService();
    private final Clock clock;

    Checkout(Clock clock) {
        this.clock = clock;
    }
```

### switch の形に足す

送料を決めているのは `OrderService` なので、`OrderService` が今日の日付を受け取ります。

<!-- code-check: CampaignSwitch.java -->
```java
class OrderService {
    int totalPrice(Order order, LocalDate today) {
        int shippingFee = switch (order.shippingMethod()) {
            case STANDARD -> order.subtotal() >= 5_000 ? 0 : 600;
            case EXPRESS -> FreeShippingCampaign.isActive(today) ? 0 : 1_000;
            case STORE_PICKUP -> 0;
        };
        return order.subtotal() + shippingFee;
    }
}
```

<!-- code-check: CampaignSwitch.java -->
```java
int confirm(Order order) {
    return orderService.totalPrice(order, LocalDate.now(clock));
}
```

直すのは、`OrderService` の引数と `case EXPRESS` の行、`Checkout` の呼び出しです。注文処理が、配送会社の料金に加えて、店のキャンペーンと今日の日付まで知ることになります。

### Strategy の形（forMethod で選ぶ）に足す

キャンペーン中の計算を、部品として1つ足します。

<!-- code-check: CampaignStrategy.java -->
```java
class FreeShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 0;
    }
}
```

期間中はこの部品を選ぶように、選ぶ処理に今日の日付を渡します。

<!-- code-check: CampaignStrategy.java -->
```java
class ShippingFeeCalculators {
    static ShippingFeeCalculator forMethod(ShippingMethod method, LocalDate today) {
        return switch (method) {
            case STANDARD -> new StandardShipping();
            case EXPRESS -> FreeShippingCampaign.isActive(today)
                    ? new FreeShipping() : new ExpressShipping();
            case STORE_PICKUP -> new StorePickup();
        };
    }
}
```

<!-- code-check: CampaignStrategy.java -->
```java
int confirm(Order order) {
    ShippingFeeCalculator calculator =
            ShippingFeeCalculators.forMethod(order.shippingMethod(), LocalDate.now(clock));
    return orderService.totalPrice(order, calculator);
}
```

`FreeShipping` を新しく作り、`forMethod` と `Checkout` の呼び出しを直します。`OrderService` と `ExpressShipping` は開きません。「どの計算を使うか」は選ぶ処理、「いくらか」は部品、という分担がそのまま保たれます。

`ExpressShipping` の `feeFor` の中に日付の条件を書く手もあります。ただそうすると、はやて急便の料金（配送会社が決めること）と、送料無料のキャンペーン（店が決めること）が、一つのクラスに混ざります。キャンペーンが終わったときにも、配送会社の料金のクラスを開くことになります。

### enum に部品を持たせる形に足す

3節「計算を任せると何が変わるか」の「補足：選ぶ処理を enum に持たせる書き方」では、各定数の部品は、定数を作るときに一度だけ決まります。日付で切り替える場所が enum の中にないので、条件は `Checkout` に書くことになります。

<!-- code-check: CampaignEnumField.java -->
```java
int confirm(Order order) {
    ShippingMethod method = order.shippingMethod();
    ShippingFeeCalculator calculator =
            method == ShippingMethod.EXPRESS && FreeShippingCampaign.isActive(LocalDate.now(clock))
                    ? new FreeShipping()
                    : method.calculator();
    return orderService.totalPrice(order, calculator);
}
```

`FreeShipping` を新しく作り、`Checkout` に条件を足します。どの部品を使うかの判断が、enum の定義（ふだんの対応）と `Checkout`（キャンペーン中の例外）の2か所に分かれます。次に別のキャンペーンが来たとき、両方を見ないと、どの部品が使われるかが分かりません。

### enum に、部品を選ぶメソッドを持たせる

判断を1か所に戻したいなら、enum に、今日の日付を受け取って部品を返すメソッドを持たせる手もあります。

<!-- code-check: CampaignEnumMethod.java -->
```java
enum ShippingMethod {
    STANDARD, EXPRESS, STORE_PICKUP;

    ShippingFeeCalculator calculatorOn(LocalDate today) {
        return switch (this) {
            case STANDARD -> new StandardShipping();
            case EXPRESS -> FreeShippingCampaign.isActive(today)
                    ? new FreeShipping() : new ExpressShipping();
            case STORE_PICKUP -> new StorePickup();
        };
    }
}
```

<!-- code-check: CampaignEnumMethod.java -->
```java
ShippingFeeCalculator calculator = order.shippingMethod().calculatorOn(LocalDate.now(clock));
```

これで動きますし、日付は引数で受け取るのでテストもしやすく、判断も1か所にまとまります。中身をよく見ると、`forMethod` の `switch` を、そのまま enum の中に移したものです。できることは `forMethod` と同じで、違いは置き場所だけです。

その置き場所の違いが、次の差になります。配送方法の一覧（通常便・お急ぎ便・店舗受け取り）は、めったに変わりません。キャンペーンは、店の都合で何度も入れ替わります。enum に入れると、キャンペーンのたびに `ShippingMethod` を直すことになり、`Order` や画面の選択肢のように配送方法を使うだけのところまで、キャンペーンの日付とつながります。`forMethod` を別のクラスに置いておけば、キャンペーンで直すのはそのクラスだけです。配送方法が少なく、キャンペーンもめったに入らないなら、enum に持たせる形でも十分成り立ちます。

### 比べると

| 形 | 新しく作るもの | 直すもの | 今日の日付を知るところ |
| --- | --- | --- | --- |
| switch | なし | `OrderService`、`Checkout` | 注文処理 |
| Strategy（`forMethod` で選ぶ） | `FreeShipping` | `forMethod`、`Checkout` | 選ぶ処理 |
| enum に部品を持たせる | `FreeShipping` | `Checkout` | `Checkout`（判断が enum と2か所に分かれる） |
| enum に選ぶメソッドを持たせる | `FreeShipping` | `ShippingMethod`、`Checkout` | 配送方法の enum |

4つの形は、同じ日付・同じ注文で同じ送料になります（11月30日と12月8日はお急ぎ便1,000円、12月1日と7日は0円。この教材のコードで確かめています）。どの形でも、注文を確定するときの日付で判定するので、期間の前に出しておけば、12月1日に無料が始まり、12月8日に元の料金へ戻ります。一方、期間を変えたり、別のキャンペーンを足したりするには、コードを変えて出し直す必要があります。キャンペーンがたびたび入るようになったら、期間を設定ファイルやデータベースから読み、コードを変えずに切り替える段階に進みます。
