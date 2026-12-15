---
layout: default
title: "Day 1: 支払い方法が増えたとき、どこを直すか"
---
# Day 1: 支払い方法が増えたとき、どこを直すか

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 同じ仕様でも、コードの分け方によって、変更のときに開く場所が変わる
2. 依頼を読んだら、どのファイルを開いて、どこを直すかを、2つの形で比べてみる
3. 分ける前に、データの変更で済むか、今の形で足りるかを考える
</div>

## この日のゴール

- 変更の依頼を読んで、どのファイルのどこを直すかを指せる
- 2つの形のどちらを選ぶかを、理由と一緒に説明できる

コードは、読むだけで進められます。答えを書くための紙かメモ帳を、用意してください。

## 1. 最初にあるもの：月次請求だけ

貸会議室の予約システムには、予約の確定・取消・延長の操作があります。支払い方法は、**月次請求** だけです。お客さんごとに明細をためておき、月末にまとめて請求書を送ります。

支払いの処理は、`PaymentService` にあります。`Reservation r` は予約、`r.price()` は予約したときの料金です。`//` の行には、業務として何をしているかを書いています。

<!-- code-check: examples/day1/1-monthly/rental/PaymentService.java -->
```java
public class PaymentService {
    // 月次請求の明細をためておく台帳
    private final BillingLedger billing;

    public PaymentService(BillingLedger billing) {
        this.billing = billing;
    }

    // 確定：予約の料金を、明細に加える
    public void onConfirm(Reservation r) {
        billing.add(r.customer(), r.id(), r.price());
    }

    // 取消：取消料だけを請求する
    public void onCancel(Reservation r, int cancelFee) {
        // この予約の明細を、台帳から取り除く
        billing.remove(r.id());
        // 取消料があるときだけ、明細に加える
        if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
    }

    // 延長：追加料金を、明細に加える
    public void onExtend(Reservation r, int extraPrice) {
        billing.add(r.customer(), r.id(), extraPrice);
    }
}
```

| メソッド | いつ呼ばれるか |
|---|---|
| `onConfirm` | お客さんが、仮予約を確定したとき |
| `onCancel` | 確定した予約を、利用の前に取り消したとき |
| `onExtend` | 利用の当日に、時間を延ばしたとき |

延長は、利用の当日に起きる別の追加料金です。予約の料金（`r.price()`）は変わりません。取消は利用の前にしか起きないので、延長した予約を取り消すことはありません。

`cancelFee` は取消料です。利用の3日前までは無料で、それ以降は、予約の料金に決まった率（料率）を掛けた金額になります。料率は、部屋ごとの表に入っています。**この数字を変えるのは、表の変更で済みます**。コードは直しません。

## 2. カード払いが加わる

最初の依頼が来ました。

> 月次請求のほかに、カードでも払えるようにしたい。

支払い方法は、お客さんが予約の受付のときに選びます。選んだ方法は予約に記録しておき、確定・取消・延長では、**記録された方法で** 支払いの処理をします。`r.paymentMethod()` で、その方法が分かります。

<!-- code-check: examples/day1/2-card/rental/PaymentMethod.java -->
```java
public enum PaymentMethod {
    // 月次請求：1か月分をまとめて請求する
    MONTHLY_BILLING,
    // カード：操作のたびに、カードに請求する
    CARD
}
```

`enum`（列挙型）は、決まった値だけを取る型です。ここでは、月次請求（`MONTHLY_BILLING`）とカード（`CARD`）の2つがあります。

カードでは、操作ごとに次のことをします。

| 操作 | カードですること |
|---|---|
| 確定 | 予約の料金を、カードに請求する |
| 取消 | 「予約の料金 − 取消料」を返金する |
| 延長 | 追加料金を、カードに請求する |

## 3. 同じ仕様を、2つの形で読む

月次請求とカードの処理を、2つの形で書きました。どちらも、同じ操作をすると同じ結果になります。

### 操作ごとに、switch で分ける形

`PaymentService` の3つのメソッドの中で、支払い方法を `switch` で分けます。API は、外部のサービスを、プログラムから呼び出すための窓口です。

<!-- code-check: examples/day1/2-card/rental/switchform/PaymentService.java -->
```java
public class PaymentService {
    // 月次請求の明細をためておく台帳
    private final BillingLedger billing;
    // カード会社の API を呼び出す部品
    private final CardGateway cards;

    public PaymentService(BillingLedger billing, CardGateway cards) {
        this.billing = billing;
        this.cards = cards;
    }

    // お客さんが、仮予約を確定したとき
    public void onConfirm(Reservation r) {
        switch (r.paymentMethod()) {
            // 確定：予約の料金を、
            // 明細に加える
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), r.price());
            // 確定：予約の料金を、
            // カードに請求する
            // （cardToken は、登録した
            // カードを表す文字列）
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), r.price());
        }
    }

    // 確定した予約を、利用の前に取り消したとき
    public void onCancel(Reservation r, int cancelFee) {
        switch (r.paymentMethod()) {
            // 取消：取消料だけを
            // 請求する
            case MONTHLY_BILLING -> {
                // この予約の明細を、
                // 台帳から取り除く
                billing.remove(r.id());
                // 取消料があるときだけ、
                // 明細に加える
                if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
            }
            // 取消：予約の料金から取消料を
            // 引いた額を、返金する
            case CARD -> cards.refund(r.id(), r.price() - cancelFee);
        }
    }

    // 利用の当日に、時間を延ばしたとき
    public void onExtend(Reservation r, int extraPrice) {
        switch (r.paymentMethod()) {
            // 延長：追加料金を、
            // 明細に加える
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), extraPrice);
            // 延長：追加料金を、
            // カードに請求する
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), extraPrice);
        }
    }
}
```

この `PaymentService` を使うのが、予約の操作をする `ReservationService` です。確定は、次のとおりです。

<!-- code-check: examples/day1/2-card/rental/switchform/ReservationService.java -->
```java
// 仮予約を確定する
public void confirm(Reservation r) {
    // 仮予約でなければ、例外を投げて止まる
    requireStatus(r, ReservationStatus.TENTATIVE);
    // 支払いの処理を、先にする
    paymentService.onConfirm(r);
    // 成功したら、予約を確定にする
    r.setStatus(ReservationStatus.CONFIRMED);
}
```

`TENTATIVE` は仮予約、`CONFIRMED` は確定を表します。支払いの処理で例外が起きたら、そこで止まるので、予約は仮予約のままです。

部品は、`AppSetup` で組み立てます。

<!-- code-check: examples/day1/2-card/rental/switchform/AppSetup.java -->
```java
// 部品を組み立てる
public static ReservationService create(BillingLedger billing, CardGateway cards) {
    return new ReservationService(new PaymentService(billing, cards));
}
```

### 支払い方法ごとに、クラスにまとめる形

こちらは、先に共通の呼び方をインターフェースで決めます。

<!-- code-check: examples/day1/2-card/rental/strategy/Payment.java -->
```java
public interface Payment {
    // お客さんが、仮予約を確定したとき
    void onConfirm(Reservation r);

    // 確定した予約を、利用の前に取り消したとき
    void onCancel(Reservation r, int cancelFee);

    // 利用の当日に、時間を延ばしたとき
    void onExtend(Reservation r, int extraPrice);
}
```

そして、支払い方法ごとにクラスを作ります。カードのクラスは、次のとおりです。

<!-- code-check: examples/day1/2-card/rental/strategy/CardPayment.java -->
```java
public class CardPayment implements Payment {
    // カード会社の API を呼び出す部品
    private final CardGateway cards;

    public CardPayment(CardGateway cards) {
        this.cards = cards;
    }

    // 確定：予約の料金を、カードに請求する
    // （cardToken は、登録したカードを表す文字列）
    @Override
    public void onConfirm(Reservation r) {
        cards.charge(r.id(), r.customer().cardToken(), r.price());
    }

    // 取消：予約の料金から取消料を
    // 引いた額を、返金する
    @Override
    public void onCancel(Reservation r, int cancelFee) {
        cards.refund(r.id(), r.price() - cancelFee);
    }

    // 延長：追加料金を、カードに請求する
    @Override
    public void onExtend(Reservation r, int extraPrice) {
        cards.charge(r.id(), r.customer().cardToken(), extraPrice);
    }
}
```

月次請求のクラス `MonthlyBilling` も、同じように3つのメソッドを持ちます。中の処理は、`switch` の形の `case MONTHLY_BILLING` と同じです。

`ReservationService` は、支払い方法と部品の対応を `Map` で受け取ります。`Map` は、キーと値の組をしまう入れ物です。ここでは、支払い方法がキー、その処理をする部品が値です。

<!-- code-check: examples/day1/2-card/rental/strategy/ReservationService.java -->
```java
// 支払い方法と、その処理をする部品の対応
private final Map<PaymentMethod, Payment> payments;

public ReservationService(Map<PaymentMethod, Payment> payments) {
    this.payments = payments;
}

// 仮予約を確定する
public void confirm(Reservation r) {
    // 仮予約でなければ、例外を投げて止まる
    requireStatus(r, ReservationStatus.TENTATIVE);
    // 支払いの処理を、先にする
    payments.get(r.paymentMethod()).onConfirm(r);
    // 成功したら、予約を確定にする
    r.setStatus(ReservationStatus.CONFIRMED);
}
```

確定では、予約に記録された支払い方法で部品を取り出し、`onConfirm` を呼びます。ほかの行は、`switch` の形と同じです。

部品は、こちらも `AppSetup` で組み立てます。

<!-- code-check: examples/day1/2-card/rental/strategy/AppSetup.java -->
```java
// 部品を組み立てる
public static ReservationService create(BillingLedger billing, CardGateway cards) {
    // 支払い方法と、その処理をする部品の対応
    return new ReservationService(Map.of(
            PaymentMethod.MONTHLY_BILLING, new MonthlyBilling(billing),
            PaymentMethod.CARD, new CardPayment(cards)));
}
```

`Map.of` には、キーと値を交互に並べます。支払い方法と部品の対応は、この組み立てる場所に **一度だけ** 書きます。

### 今のコードを読むときの違い

| 読みたいこと・やりたいこと | `switch` の形 | クラスにまとめる形 |
|---|---|---|
| カードの予約は、確定・取消・延長でどう扱われるか | 3つのメソッドから `case CARD` を拾って読む | `CardPayment` を読む |
| 月次請求の処理だけを試したい | カード会社の API も渡して、`PaymentService` を組み立てる | `MonthlyBilling` と、明細（`BillingLedger`）だけを用意する |

## 4. 次の依頼：前払いを始めたい

次の依頼が来ました。

> よく使うお客さん向けに、先にまとめて入金してもらい、そこから払える前払いを始めたい。

前払いの残高は、円で持ちます。業務のルールは、一つだけです。

**残高が足りなければ、確定も延長も成立せず、残高も変わらない。**

## 5. 問い1：支払い方法を一つ増やすとき、どこを直すか

前払いを足すとします。`switch` の形と、クラスにまとめる形の **それぞれについて**、次の2つを書いてください。コードを正しく書く必要はありません。

- どのファイルを開くか。新しく作るファイルはあるか
- そのファイルの、どこを直すか

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、前払いを足したあとのコード</summary>

前払いでは、操作ごとに次のことをします。お金が動く向きは、カードとよく似ています。

| 操作 | 前払いですること |
|---|---|
| 確定 | 残高から、予約の料金を引く |
| 取消 | 「予約の料金 − 取消料」を、残高に戻す |
| 延長 | 残高から、追加料金を引く |

残高を増やす入金の操作は、支払いの処理とは別の機能として、すでにあるものとします。

**どちらの形でも要る変更**

- `PaymentMethod` に、`PREPAID` を足す
- 残高の台帳 `PrepaidLedger` を、新しく作る
- 残高が足りないことを知らせる例外 `InsufficientBalanceException` を、新しく作る
- `AppSetup` で、台帳を受け取って渡す

「残高が足りなければ、何も変えない」というルールは、台帳の `withdraw`（残高から引くメソッド）に置きます。2つの形は、同じ台帳を使います。専用の例外にしたのは、「予約の状態が違う」などの、ほかの失敗と区別できるようにするためです。

<!-- code-check: examples/day1/3-prepaid/rental/PrepaidLedger.java -->
```java
// 残高から引く
public void withdraw(Customer customer, int amount) {
    int balance = balanceOf(customer);
    if (balance < amount) {
        // 足りなければ、残高を変えずに、
        // 例外を投げて止まる
        throw new InsufficientBalanceException();
    }
    balances.put(customer, balance - amount);
}
```

**`switch` の形で直すところ**

`PaymentService` を開き、`// 足す` の印がある6か所を直します。印の下の行は、処理の説明です。

<!-- code-check: examples/day1/3-prepaid/rental/switchform/PaymentService.java -->
```java
public class PaymentService {
    // 月次請求の明細をためておく台帳
    private final BillingLedger billing;
    // カード会社の API を呼び出す部品
    private final CardGateway cards;
    // 足す
    // 前払いの残高の台帳
    private final PrepaidLedger prepaid;

    // 足す（引数 prepaid）
    public PaymentService(BillingLedger billing, CardGateway cards, PrepaidLedger prepaid) {
        this.billing = billing;
        this.cards = cards;
        // 足す
        this.prepaid = prepaid;
    }

    // お客さんが、仮予約を確定したとき
    public void onConfirm(Reservation r) {
        switch (r.paymentMethod()) {
            // 確定：予約の料金を、
            // 明細に加える
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), r.price());
            // 確定：予約の料金を、
            // カードに請求する
            // （cardToken は、登録した
            // カードを表す文字列）
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), r.price());
            // 足す
            // 確定：残高から、
            // 予約の料金を引く
            case PREPAID -> prepaid.withdraw(r.customer(), r.price());
        }
    }

    // 確定した予約を、利用の前に取り消したとき
    public void onCancel(Reservation r, int cancelFee) {
        switch (r.paymentMethod()) {
            // 取消：取消料だけを
            // 請求する
            case MONTHLY_BILLING -> {
                // この予約の明細を、
                // 台帳から取り除く
                billing.remove(r.id());
                // 取消料があるときだけ、
                // 明細に加える
                if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
            }
            // 取消：予約の料金から取消料を
            // 引いた額を、返金する
            case CARD -> cards.refund(r.id(), r.price() - cancelFee);
            // 足す
            // 取消：予約の料金から取消料を
            // 引いた額を、残高に戻す
            case PREPAID -> prepaid.deposit(r.customer(), r.price() - cancelFee);
        }
    }

    // 利用の当日に、時間を延ばしたとき
    public void onExtend(Reservation r, int extraPrice) {
        switch (r.paymentMethod()) {
            // 延長：追加料金を、
            // 明細に加える
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), extraPrice);
            // 延長：追加料金を、
            // カードに請求する
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), extraPrice);
            // 足す
            // 延長：残高から、
            // 追加料金を引く
            case PREPAID -> prepaid.withdraw(r.customer(), extraPrice);
        }
    }
}
```

**クラスにまとめる形で直すところ**

前払いのクラス `PrepaidPayment` を、新しく作ります。

<!-- code-check: examples/day1/3-prepaid/rental/strategy/PrepaidPayment.java -->
```java
public class PrepaidPayment implements Payment {
    // 前払いの残高の台帳
    private final PrepaidLedger prepaid;

    public PrepaidPayment(PrepaidLedger prepaid) {
        this.prepaid = prepaid;
    }

    // 確定：残高から、予約の料金を引く
    @Override
    public void onConfirm(Reservation r) {
        prepaid.withdraw(r.customer(), r.price());
    }

    // 取消：予約の料金から取消料を
    // 引いた額を、残高に戻す
    @Override
    public void onCancel(Reservation r, int cancelFee) {
        prepaid.deposit(r.customer(), r.price() - cancelFee);
    }

    // 延長：残高から、追加料金を引く
    @Override
    public void onExtend(Reservation r, int extraPrice) {
        prepaid.withdraw(r.customer(), extraPrice);
    }
}
```

そして `AppSetup` を開き、登録の1行を足します。引数 `prepaid` を足すのは、どちらの形でも要る変更です。

<!-- code-check: examples/day1/3-prepaid/rental/strategy/AppSetup.java -->
```java
// 部品を組み立てる
// 足す（引数 prepaid）
public static ReservationService create(BillingLedger billing, CardGateway cards, PrepaidLedger prepaid) {
    // 支払い方法と、その処理をする部品の対応
    return new ReservationService(Map.of(
            PaymentMethod.MONTHLY_BILLING, new MonthlyBilling(billing),
            PaymentMethod.CARD, new CardPayment(cards),
            // 足す（登録の1行）
            PaymentMethod.PREPAID, new PrepaidPayment(prepaid)));
}
```

登録の1行を忘れると、その支払い方法の予約を確定したところで例外になります。予約も残高も変わりません。

**並べて比べる**

| | `switch` の形 | クラスにまとめる形 |
|---|---|---|
| 支払いの処理 | `PaymentService` の6か所 | `PrepaidPayment` を新しく作る |
| 部品の登録 | なし（`case` がそのまま登録になる） | `AppSetup` の1行 |
| 月次請求・カードの処理 | 同じメソッドの中に足すので、3つのメソッドを開く | 開かない |
| 前払いの処理を読む場所 | 3つのメソッドの `case PREPAID` | `PrepaidPayment` の1か所 |

`switch` の形は、支払いの処理を `PaymentService` の6か所に足します。クラスにまとめる形は、クラスを一つ作り、登録を1行足します。ほかに、次の2つが違います。

- 動いている月次請求・カードの処理が入ったメソッドを、開くかどうか
- 前払いの処理を、1か所で読めるかどうか

**残高が足りないときは、どうなるか**

`ReservationService` は、どちらの形でも直しません。延長は、次のようになっています（クラスにまとめる形のコード）。

<!-- code-check: examples/day1/3-prepaid/rental/strategy/ReservationService.java -->
```java
// 利用の当日に、終了時刻を延ばす
public void extend(Reservation r, LocalTime newEnd, int extraPrice) {
    // 確定した予約でなければ、例外を投げて止まる
    requireStatus(r, ReservationStatus.CONFIRMED);
    // 支払いの処理を、先にする
    payments.get(r.paymentMethod()).onExtend(r, extraPrice);
    // 成功したら、追加料金と終了時刻を変える
    r.addExtraCharge(extraPrice);
    r.setEnd(newEnd);
}
```

支払いの処理を先に呼び、成功してから、追加料金と終了時刻を変えています。残高が足りなければ、`withdraw` が例外を投げ、そこで止まります。だから、残高も、追加料金も、終了時刻も変わりません。確定も同じ順番なので、仮予約のまま残ります。

</details>

## 6. 問い2：全方式に共通の操作を一つ増やすとき、どこを直すか

今度は、支払い方法ではなく、**操作** が増える場合を考えます。たとえば、「予約の日時を変更して料金が変わったときの、差額の精算」です。月次請求・カード・前払いの全部に、この操作が要るとします。精算の細かいルールは、ここでは考えなくてかまいません。

次の2つを書いてください。

- `switch` の形と、クラスにまとめる形で、それぞれどこを直すか
- このシステムを受け持つとしたら、自分ならどちらの形を選ぶか。その理由は何か

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、選び方の例</summary>

**直すところ**

| | `switch` の形 | クラスにまとめる形 |
|---|---|---|
| 支払いの処理 | `PaymentService` に、メソッドを一つ足す。その中に、3つの方法の処理を書く | `Payment` インターフェースにメソッドを足し、`MonthlyBilling`・`CardPayment`・`PrepaidPayment` を **全部開いて** 足す |
| 新しい操作の処理を読む場所 | 足したメソッドの1か所 | 3つのクラスに分かれる |

支払い方法ごとの精算の中身は、どちらの形でも書く必要があります。新しい操作を呼び出すところを `ReservationService` に足すのも、同じです。

問い1とは、直しやすさが **逆** になりました。

**どちらを選ぶか**

正解は一つではありません。「これから何が増えそうか」を理由にできていれば十分です。たとえば、次のように書けます。

- 支払い方法は、これからも増えそうだ。操作は、確定・取消・延長でほぼ出そろっている。だから、クラスにまとめる形を選ぶ
- 支払い方法は、この3つで当分変わらない。差額の精算のような操作のほうが増えそうだ。だから、`switch` の形のままにする

「クラスに分けたほうが、きれいだから」だけでは、理由として足りません。どんな変更が楽になるのかまで書けているか、見直してください。

</details>

## 7. この形の名前

支払い方法ごとにクラスにまとめた形は、**Strategy**（ストラテジー）と呼ばれるデザインパターンです。次の3つの役でできています。

| 役 | 今回のコード |
|---|---|
| 共通の呼び方を決めるもの | `Payment` インターフェース |
| 種類ごとの処理を持つもの | `MonthlyBilling`・`CardPayment` など |
| 処理を、選ばれた部品に任せるもの | `ReservationService` |

`ReservationService` は、相手がカードなのか月次請求なのかを知らずに、`onConfirm` を呼びます。実際に動く処理は、選ばれたクラスによって変わります。この仕組みを **多態性**（ポリモーフィズム）といいます。

名前を知っていると、「支払い方法は Strategy で分けています」の一言で、チームの人にコードの形を伝えられます。

## 8. 元の形で十分な条件

Strategy の形は、いつも `switch` の形よりよいわけではありません。次のような場合は、`switch` の形で十分です。

- 支払い方法が増える見込みがない
- 支払い方法よりも、操作のほうが増えていく

逆に、支払い方法がこれからも増えそうなら、Strategy の形にする理由になります。

もう一つ、分ける前に考えることがあります。**データの変更で済まないか** です。1節「最初にあるもの：月次請求だけ」の取消料は、料率の数字が変わるだけなので、表を直せば済みました。支払い方法の追加は、請求する・返金する・残高から引くと、**することそのもの** が違うので、表の変更だけでは済みませんでした。

## 9. 完了チェックとまとめ

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 問い1：2つの形のそれぞれについて、開くファイルと直すところを書いた
- 問い2：2つの形で直すところと、自分が選ぶ形を、理由と一緒に書いた
- 解答例と違っていたところを見直した
</div>

- 支払い方法が増えるときは、Strategy の形だと、ほかの方法の処理を開かずに足せる
- 共通の操作が増えるときは、`switch` の形だと、メソッドを一つ足せば済む
- どちらを選ぶかは、これから何が増えそうかで決める。数字が変わるだけなら、データの変更で済ませる

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

<div class="callout" markdown="1">
**手元で動かしたい人へ（任意）**：このページのコードは、[GitHub の `code_design/examples/day1`]({{ site.examples_url }}/day1) に、動く形で置いてあります。JDK 21（Java の開発に使うソフト）があれば、そのフォルダで次を実行できます。

```
cd 3-prepaid
javac -encoding UTF-8 -d out Day1Check.java
java -cp out Day1Check
```

2つの形に同じ操作をして、残高や予約の状態が仕様どおりになるかを確かめます。最後に「すべて OK」と出れば成功です。
</div>
