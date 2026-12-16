---
layout: default
title: "Day 4: 予約が確定したら、清掃を手配し、受付スタッフに知らせる"
---
# Day 4: 予約が確定したら、清掃を手配し、受付スタッフに知らせる

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 処理を足す前に、どこまでが操作そのもので、どこからがそのあとの処理かを決める。失敗したときの扱いが違うため
2. そのあとの処理は、順に呼ぶ形でも、知らせて受け手に任せる形でも書ける。足すときに開く場所と、読みやすいところが変わる
3. どちらを選ぶかは、そのあとの処理がこれから増えそうかと、処理どうしに順番や受け渡しがあるかで考える
</div>

## この日のゴール

- 確定・取消のあとの処理を一つ増やす依頼を読んで、どのファイルのどこを直すかを指せる
- 2つの形のどちらを選ぶかを、理由と一緒に説明できる

コードは、読むだけで進められます。答えを書くための紙かメモ帳を、用意してください。

## 1. 最初にあるもの：予約の確定と取消

貸会議室の予約は、お客さんが確定の操作をすると、確定になります。確定した予約は、利用の前なら取り消せます。どちらも、終わったらお客さんにメールを送ります。

この処理は、`ReservationService` の `confirm`（確定）と `cancel`（取消）にあります。

<!-- code-check: examples/day4/1-mail/rental/ReservationService.java -->
```java
// 仮予約を確定する
public void confirm(Reservation r) {
    // 仮予約でなければ、例外を投げて止まる
    requireStatus(r, ReservationStatus.TENTATIVE);
    // 支払いの処理を、先にする
    payments.get(r.paymentMethod()).onConfirm(r);
    // 成功したら、予約を確定にする
    r.setStatus(ReservationStatus.CONFIRMED);
    // 予約を保存する
    reservations.save(r);
    // 確定：確定のメールを送る
    mailer.sendConfirmed(r);
}
```

<!-- code-check: examples/day4/1-mail/rental/ReservationService.java -->
```java
// 確定した予約を、利用の前に取り消す
public void cancel(Reservation r, int cancelFee) {
    // 確定した予約でなければ、例外を投げて止まる
    requireStatus(r, ReservationStatus.CONFIRMED);
    // 支払いの処理を、先にする
    payments.get(r.paymentMethod()).onCancel(r, cancelFee);
    // 成功したら、予約を取消にして、枠を空ける
    r.setStatus(ReservationStatus.CANCELLED);
    slots.release(r);
    // 予約を保存する
    reservations.save(r);
    // 取消：取消のメールを送る
    mailer.sendCancelled(r);
}
```

| 名前 | 何を表すか |
|---|---|
| `r` | 予約 |
| `cancelFee` | 取消料 |
| `payments` | 支払い方法と、その処理をする部品の対応。Day 1 で見た `Map` |
| `slots` | 部屋の空き枠。`release` で、予約が押さえていた枠を空ける |
| `reservations` | 予約の保存先 |
| `mailer` | お客さんにメールを送る部品 |

`reservations.save(r)` は、保存できなければ例外を投げます。戻ってきたら、保存は終わっています。Day 1 のコードでは、保存の行を省いていました。今回は、保存の前か後かが大事になるので、載せています。

## 2. 依頼：清掃の手配と、受付スタッフへの通知もしてほしい

次の依頼が来ました。

> 予約が確定したら、清掃の手配と、受付スタッフへの通知もしてほしい。取り消されたら、清掃の手配も取り消し、受付スタッフにも知らせてほしい。

### 確定・取消そのものと、そのあとの処理の境目

メールの下に2行ずつ足せば、依頼の処理は動きます。ただ、その前に決めることがあります。**途中で失敗したら、どうするか** です。たとえば、メールを送れなかったときに、清掃の手配までやめてよいでしょうか。

次のように決めました。

- **予約の変更を保存するところまでが、確定・取消そのもの**。保存に失敗したら例外で止まり、メール・清掃・受付スタッフへの通知は、一つも動かない
- **メール・清掃・受付スタッフへの通知は、そのあとの処理**。保存できてから動かす。どれかが失敗しても、確定・取消はそのままにする。失敗を記録して、次の処理に進む

支払いの処理は、そのあとの処理には入れません。支払いに失敗したら、確定そのものをやめるべきだからです。これまでどおり、保存の前に呼びます。

保存に失敗したとき、保存先の予約は前のままです。確定なら、仮予約のまま残ります。`r` は、操作のたびに保存先から読み出した予約なので、状態を変えたあとで保存に失敗した `r` は、もう使いません。次の操作は、保存先から読み出し直して始めます（読み出すところは、このページのコードでは省いています）。

支払いや、枠を空ける処理が済んだあとで、保存に失敗することもあります。そのときに支払いや枠をどう戻すかは、この教材では扱いません。

## 3. 同じ仕様を、2つの形で読む

清掃の手配と、受付スタッフへの通知を足したコードを、2つの形で書きました。どちらも、2節「依頼：清掃の手配と、受付スタッフへの通知もしてほしい」で決めた境目のとおりに動き、同じ操作をすると同じ結果になります。

### 確定・取消の処理から、順に呼ぶ形

`confirm` と `cancel` の中に、そのあとの処理を順に並べます。

<!-- code-check: examples/day4/2-cleaning/rental/sequential/ReservationService.java -->
```java
public class ReservationService {
    // 支払い方法と、その処理をする部品の対応
    private final Map<PaymentMethod, Payment> payments;
    // 部屋の空き枠
    private final RoomSlots slots;
    // 予約の保存先
    private final ReservationRepository reservations;
    // メールを送る部品
    private final Mailer mailer;
    // 清掃を手配する部品
    private final CleaningService cleaning;
    // 受付スタッフに知らせる部品
    private final FrontDesk frontDesk;
    // 失敗の記録
    private final FailureLog failures;

    public ReservationService(
            Map<PaymentMethod, Payment> payments,
            RoomSlots slots,
            ReservationRepository reservations,
            Mailer mailer,
            CleaningService cleaning,
            FrontDesk frontDesk,
            FailureLog failures) {
        this.payments = payments;
        this.slots = slots;
        this.reservations = reservations;
        this.mailer = mailer;
        this.cleaning = cleaning;
        this.frontDesk = frontDesk;
        this.failures = failures;
    }

    // 仮予約を確定する
    public void confirm(Reservation r) {
        // 仮予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.TENTATIVE);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onConfirm(r);
        // 成功したら、予約を確定にする
        r.setStatus(ReservationStatus.CONFIRMED);
        // 予約を保存する。ここまでが確定
        reservations.save(r);
        // 確定：確定のメールを送る
        afterwards("確定のメール", r, () -> mailer.sendConfirmed(r));
        // 確定：清掃を手配する
        afterwards("清掃の手配", r, () -> cleaning.arrange(r));
        // 確定：受付スタッフに、確定を知らせる
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyConfirmed(r));
    }

    // 確定した予約を、利用の前に取り消す
    public void cancel(Reservation r, int cancelFee) {
        // 確定した予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.CONFIRMED);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onCancel(r, cancelFee);
        // 成功したら、予約を取消にして、枠を空ける
        r.setStatus(ReservationStatus.CANCELLED);
        slots.release(r);
        // 予約を保存する。ここまでが取消
        reservations.save(r);
        // 取消：取消のメールを送る
        afterwards("取消のメール", r, () -> mailer.sendCancelled(r));
        // 取消：清掃の手配を取り消す
        afterwards("清掃の取消", r, () -> cleaning.cancelFor(r));
        // 取消：受付スタッフに、取消を知らせる
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyCancelled(r));
    }

    // 保存のあとの処理を動かす。失敗しても止めず、記録して先に進む
    private void afterwards(String what, Reservation r, Runnable task) {
        try {
            task.run();
        } catch (RuntimeException e) {
            failures.record(what, r, e);
        }
    }
```

`cleaning` は清掃を手配する部品、`frontDesk` は受付スタッフに知らせる部品です。

`afterwards` は、保存のあとの処理を動かすメソッドです。`() -> cleaning.arrange(r)` は、「`cleaning.arrange(r)` を実行する」という処理そのものを、引数として渡す書き方です（ラムダ式といいます）。渡された処理は、`afterwards` の中の `task.run()` で動きます。失敗して例外が起きても、`catch` で受け止めて記録するので、次の行に進みます。

部品は、`AppSetup` で組み立てます。

<!-- code-check: examples/day4/2-cleaning/rental/sequential/AppSetup.java -->
```java
// 部品を組み立てる
public static ReservationService create(
        Map<PaymentMethod, Payment> payments,
        RoomSlots slots,
        ReservationRepository reservations,
        Mailer mailer,
        CleaningService cleaning,
        FrontDesk frontDesk,
        FailureLog failures) {
    return new ReservationService(
            payments,
            slots,
            reservations,
            mailer,
            cleaning,
            frontDesk,
            failures);
}
```

### 確定・取消を知らせ、受け手がそれぞれ動く形

こちらは、「確定した」「取り消された」という知らせを受け取る側を、**受け手** として分けます。受け手が持つメソッドを、先にインターフェースで決めます。

<!-- code-check: examples/day4/2-cleaning/rental/listener/ReservationListener.java -->
```java
public interface ReservationListener {
    // 予約が確定したとき（保存できたあと）
    void confirmed(Reservation r);

    // 確定した予約が、取り消されたとき（保存できたあと）
    void cancelled(Reservation r);
}
```

そして、そのあとの処理ごとに、受け手のクラスを作ります。清掃の手配のクラスは、次のとおりです。

<!-- code-check: examples/day4/2-cleaning/rental/listener/CleaningArranger.java -->
```java
public class CleaningArranger implements ReservationListener {
    // 清掃を手配する部品
    private final CleaningService cleaning;

    public CleaningArranger(CleaningService cleaning) {
        this.cleaning = cleaning;
    }

    // 確定：清掃を手配する
    @Override
    public void confirmed(Reservation r) {
        cleaning.arrange(r);
    }

    // 取消：清掃の手配を取り消す
    @Override
    public void cancelled(Reservation r) {
        cleaning.cancelFor(r);
    }
}
```

メールの `MailSender` と、受付スタッフへの通知の `FrontDeskNotifier` も、同じ作りです。たとえば `MailSender` は、`confirmed` で確定のメールを、`cancelled` で取消のメールを送ります。

`ReservationService` は、受け手の一覧 `listeners` を持ち、保存できたら順に知らせます。

<!-- code-check: examples/day4/2-cleaning/rental/listener/ReservationService.java -->
```java
public class ReservationService {
    // 支払い方法と、その処理をする部品の対応
    private final Map<PaymentMethod, Payment> payments;
    // 部屋の空き枠
    private final RoomSlots slots;
    // 予約の保存先
    private final ReservationRepository reservations;
    // 確定・取消を知らせる相手（受け手）の一覧
    private final List<ReservationListener> listeners;
    // 失敗の記録
    private final FailureLog failures;

    public ReservationService(
            Map<PaymentMethod, Payment> payments,
            RoomSlots slots,
            ReservationRepository reservations,
            List<ReservationListener> listeners,
            FailureLog failures) {
        this.payments = payments;
        this.slots = slots;
        this.reservations = reservations;
        this.listeners = listeners;
        this.failures = failures;
    }

    // 仮予約を確定する
    public void confirm(Reservation r) {
        // 仮予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.TENTATIVE);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onConfirm(r);
        // 成功したら、予約を確定にする
        r.setStatus(ReservationStatus.CONFIRMED);
        // 予約を保存する。ここまでが確定
        reservations.save(r);
        // 確定を、受け手に順に知らせる
        for (ReservationListener listener : listeners) {
            afterwards(listener.getClass().getSimpleName(), r, () -> listener.confirmed(r));
        }
    }
```

`cancel` も、保存までは順に呼ぶ形と同じで、そのあとに `listener.cancelled(r)` で知らせます。`listener.getClass().getSimpleName()` は、受け手のクラスの名前です。失敗したときに、どの受け手だったかを記録に残すために渡しています。

`afterwards` は、順に呼ぶ形とまったく同じメソッドです。一つが失敗しても次に進むところに、**2つの形の差はありません**。

受け手の一覧は、組み立てる場所の `AppSetup` に並べます。知らせる順番は、この並びの順です。

<!-- code-check: examples/day4/2-cleaning/rental/listener/AppSetup.java -->
```java
// 部品を組み立てる
public static ReservationService create(
        Map<PaymentMethod, Payment> payments,
        RoomSlots slots,
        ReservationRepository reservations,
        Mailer mailer,
        CleaningService cleaning,
        FrontDesk frontDesk,
        FailureLog failures) {
    return new ReservationService(
            payments,
            slots,
            reservations,
            // 確定・取消を知らせる相手（受け手）の一覧
            List.of(
                    new MailSender(mailer),
                    new CleaningArranger(cleaning),
                    new FrontDeskNotifier(frontDesk)),
            failures);
}
```

残りのコードは、次のとおりです。

| ファイル | 中身 |
|---|---|
| [`MailSender`]({{ site.examples_url }}/day4/2-cleaning/rental/listener/MailSender.java)・[`FrontDeskNotifier`]({{ site.examples_url }}/day4/2-cleaning/rental/listener/FrontDeskNotifier.java) | メールと、受付スタッフへの通知の受け手 |
| [知らせる形の `ReservationService`]({{ site.examples_url }}/day4/2-cleaning/rental/listener/ReservationService.java) | `cancel` と `afterwards` も入った全文 |

## 4. 次の依頼：社内の共有カレンダーに載せたい

しばらくして、次の依頼が来ました。

> 社内の共有カレンダーに、確定した予約を載せたい。取り消されたら、消してほしい。

カレンダーに載せられなくても、予約の確定はやめません。メールや清掃と同じ、そのあとの処理です。

## 5. 問い1：共有カレンダーを足すとき、どこを直すか

共有カレンダーを足すとします。順に呼ぶ形と、知らせる形の **それぞれについて**、次の2つを書いてください。コードを正しく書く必要はありません。

- どのファイルを開くか。新しく作るファイルはあるか
- そのファイルの、どこを直すか

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、共有カレンダーを足したあとのコード</summary>

**どちらの形でも要る変更**

- 共有カレンダーにつなぐ部品 `SharedCalendar` を、新しく作る。載せる `add` と、消す `remove` を持つ
- `AppSetup` で、その部品を受け取って渡す

**順に呼ぶ形で直すところ**

`ReservationService` を開き、`// 足す` の印がある5か所を直します。

フィールド：

<!-- code-check: examples/day4/3-calendar/rental/sequential/ReservationService.java -->
```java
// 足す
// 社内の共有カレンダーにつなぐ部品
private final SharedCalendar calendar;
```

コンストラクタの引数と、代入：

<!-- code-check: examples/day4/3-calendar/rental/sequential/ReservationService.java -->
```java
public ReservationService(
        Map<PaymentMethod, Payment> payments,
        RoomSlots slots,
        ReservationRepository reservations,
        Mailer mailer,
        CleaningService cleaning,
        FrontDesk frontDesk,
        // 足す
        SharedCalendar calendar,
        FailureLog failures) {
    this.payments = payments;
    this.slots = slots;
    this.reservations = reservations;
    this.mailer = mailer;
    this.cleaning = cleaning;
    this.frontDesk = frontDesk;
    // 足す
    this.calendar = calendar;
    this.failures = failures;
}
```

確定（`confirm`）の、受付スタッフへの通知のあと：

<!-- code-check: examples/day4/3-calendar/rental/sequential/ReservationService.java -->
```java
// 足す
// 確定：カレンダーに載せる
afterwards("カレンダーに載せる", r, () -> calendar.add(r));
```

取消（`cancel`）の、受付スタッフへの通知のあと：

<!-- code-check: examples/day4/3-calendar/rental/sequential/ReservationService.java -->
```java
// 足す
// 取消：カレンダーから消す
afterwards("カレンダーから消す", r, () -> calendar.remove(r));
```

**知らせる形で直すところ**

共有カレンダーの受け手 `CalendarUpdater` を、新しく作ります。

<!-- code-check: examples/day4/3-calendar/rental/listener/CalendarUpdater.java -->
```java
public class CalendarUpdater implements ReservationListener {
    // 社内の共有カレンダーにつなぐ部品
    private final SharedCalendar calendar;

    public CalendarUpdater(SharedCalendar calendar) {
        this.calendar = calendar;
    }

    // 確定：カレンダーに載せる
    @Override
    public void confirmed(Reservation r) {
        calendar.add(r);
    }

    // 取消：カレンダーから消す
    @Override
    public void cancelled(Reservation r) {
        calendar.remove(r);
    }
}
```

そして `AppSetup` を開き、登録の1行を足します。引数 `calendar` を足すのは、どちらの形でも要る変更です。

<!-- code-check: examples/day4/3-calendar/rental/listener/AppSetup.java -->
```java
// 部品を組み立てる
public static ReservationService create(
        Map<PaymentMethod, Payment> payments,
        RoomSlots slots,
        ReservationRepository reservations,
        Mailer mailer,
        CleaningService cleaning,
        FrontDesk frontDesk,
        // 足す
        SharedCalendar calendar,
        FailureLog failures) {
    return new ReservationService(
            payments,
            slots,
            reservations,
            // 確定・取消を知らせる相手（受け手）の一覧
            List.of(
                    new MailSender(mailer),
                    new CleaningArranger(cleaning),
                    new FrontDeskNotifier(frontDesk),
                    // 足す（登録の1行）
                    new CalendarUpdater(calendar)),
            failures);
}
```

`ReservationService` は開きません。

**並べて比べる**

| | 順に呼ぶ形 | 知らせる形 |
|---|---|---|
| カレンダーの処理 | `ReservationService` の5か所 | `CalendarUpdater` を新しく作る |
| 受け手の登録 | なし | `AppSetup` の1行 |
| `ReservationService` | 開く | 開かない |
| 共有カレンダーについて、確定と取消で何をするかを読む場所 | `confirm` と `cancel` の2つのメソッドから拾う | `CalendarUpdater` を読めば、対で分かる |
| 確定したら、何がどの順で起きるかを読む場所 | `confirm` を読めば、順番も含めて分かる | `confirm` には「知らせる」としか書かれていない。`AppSetup` と、受け手のクラスを見る |

組み立てる場所のほかに開くファイルは、順に呼ぶ形が `ReservationService`、知らせる形が新しい `CalendarUpdater` で、どちらも1つです。書く行数は、クラスを作る分だけ、知らせる形のほうが多くなります。違うのは、動いている確定・取消のコードを開くかどうかと、読みやすいところです。

最後の行は、**知らせる形の弱いところ** です。「確定したら何が起きるのか」と聞かれたとき、`ReservationService` だけを読んでも答えられません。

**足し忘れたときは、どうなるか**

- 順に呼ぶ形：確定の1行だけを足して、取消の1行を忘れると、コンパイルも実行も通り、取り消した予約がカレンダーに残ります
- 知らせる形：受け手には確定と取消の両方を書く決まりなので、片方を書かないとコンパイルエラーになります。ただし、`AppSetup` の登録を忘れると、コンパイルも実行も通り、カレンダーには何も載りません

Day 1 と Day 3 の `Map` は、登録を忘れると、使うときに例外が起きました。受け手の一覧は、忘れても例外が起きないので、気づきにくくなります。

</details>

## 6. 問い2：確定のメールに暗証番号を載せるとき、どう足すか

今度は、次の依頼を考えます。

> 部屋の鍵を、暗証番号で開けられるようにした。確定のメールに、入室用の暗証番号を載せたい。

暗証番号は、鍵のサービスに頼んで発行します。メールに載せるので、発行は **メールより先** でなければなりません。発行に失敗しても、2節「依頼：清掃の手配と、受付スタッフへの通知もしてほしい」で決めたとおり、予約は確定のままにします。取り消されたときに暗証番号を使えなくする処理は、Day 5 で扱うので、ここでは考えなくてかまいません。

次の3つを書いてください。

- 順に呼ぶ形と、知らせる形で、それぞれどう足すか
- 問い1で見た、知らせる形の利点は、ここでも効くか
- この依頼を受け持つとしたら、自分ならどちらの形を選ぶか。その理由は何か

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、選び方の例</summary>

鍵のサービスにつなぐ部品を `KeyService` とし、`issueCode` を呼ぶと、暗証番号が返ってくるものとします。この部品を作ること、`AppSetup` で渡すこと、`Mailer` の `sendConfirmed` に暗証番号の引数を足すことは、どちらの形でも要ります。

**順に呼ぶ形**

`ReservationService` の、確定のメールの行を直します。

<!-- code-check: examples/day4/4-entry-code/rental/sequential/ReservationService.java -->
```java
// 直す（発行とメールを、一つのまとまりにする）
afterwards("暗証番号の発行と確定のメール", r, () -> {
    // 確定：入室用の暗証番号を発行する
    String entryCode = keys.issueCode(r);
    // 確定：暗証番号を載せて、確定のメールを送る
    mailer.sendConfirmed(r, entryCode);
});
```

発行とメールを、別々の `afterwards` に分けることはできません。`afterwards` は、動かした処理の結果を返さないので、発行した暗証番号を、次のメールの処理に渡せないからです。そこで、一つのまとまりにして、その中で順に呼びます。

**知らせる形**

受け手どうしは、互いの結果を受け取れません。「鍵の受け手」を作って、一覧でメールの受け手より先に並べても、暗証番号を渡す方法がありません。こちらも、発行とメールを、一つの受け手にまとめます。

<!-- code-check: examples/day4/4-entry-code/rental/listener/MailSender.java -->
```java
public class MailSender implements ReservationListener {
    // メールを送る部品
    private final Mailer mailer;
    // 足す
    // 鍵のサービスにつなぐ部品
    private final KeyService keys;

    public MailSender(
            Mailer mailer,
            // 足す
            KeyService keys) {
        this.mailer = mailer;
        // 足す
        this.keys = keys;
    }

    // 直す（発行とメールを、一つのまとまりにする）
    @Override
    public void confirmed(Reservation r) {
        // 確定：入室用の暗証番号を発行する
        String entryCode = keys.issueCode(r);
        // 確定：暗証番号を載せて、確定のメールを送る
        mailer.sendConfirmed(r, entryCode);
    }

    // 取消：取消のメールを送る
    @Override
    public void cancelled(Reservation r) {
        mailer.sendCancelled(r);
    }
}
```

`MailSender` は、メールだけの受け手ではなくなりました。名前と中身が合わなくなるので、名前も直すかどうかを考えることになります。

**どちらの形でも同じこと**

- 発行とメールを、一つのまとまりにして、その中で順に呼ぶ
- 発行に失敗すると、同じまとまりの中のメールも送られない。予約は確定のままで、清掃の手配からあとの処理は動く

**並べて比べる**

| | 順に呼ぶ形 | 知らせる形 |
|---|---|---|
| 発行とメールの処理 | `ReservationService` の4か所（フィールド、コンストラクタの引数と代入、確定のメール） | `MailSender` の4か所（フィールド、コンストラクタの引数と代入、確定のメール） |
| 今ある処理のコード | 開く | 開く |
| 発行がメールより先だと分かる場所 | `confirm` | `MailSender` |

**直す量は、同じくらいです**。問い1で見た、知らせる形の「今ある処理を開かずに、受け手を足せる」という利点は、ここでは効きません。今ある `MailSender` を開いて、その中に発行を入れるからです。

**どちらを選ぶか**

この依頼だけを見るなら、順に呼ぶ形のほうが素直です。理由は2つあります。

- 発行してからメールを送る、という順番が、`confirm` にそのまま見える
- 知らせる形の利点が、ここでは効かない

知らせる形は、受け手どうしが関係しないときに向いています。

ただし、正解は一つではありません。次の2つを理由にできていれば十分です。

- 受け手は、これからも増えそうか
- 受け手どうしに、順番や受け渡しがあるか

たとえば、次のように書けます。

- 確定のあとの処理は、発行とメールのように、つながったものが多くなりそうだ。だから、順に呼ぶ形を選ぶ
- 順番があるのは、発行とメールだけだ。共有カレンダーのような、ほかと関係しない処理は、これからも増えそうだ。だから、発行とメールを一つの受け手にまとめて、知らせる形を選ぶ

</details>

## 7. この形の名前

確定・取消を知らせて、受け手がそれぞれ動く形は、**Observer**（オブザーバー）と呼ばれるデザインパターンです。Observer は「観察する人」という意味の英語です。次の3つの役でできています。

| 役 | 今回のコード |
|---|---|
| 何が起きたときに知らせるかを決めるもの | `ReservationListener` インターフェース |
| 知らせを受けて動くもの（受け手） | `MailSender`・`CleaningArranger`・`FrontDeskNotifier` など |
| 起きたことを、受け手に知らせるもの | `ReservationService` |

受け手のことを、**リスナー**（listener。「聞く人」の意味）と呼ぶこともあります。Java の部品やフレームワークで、名前に `Listener` が付くものを見かけたら、「何かが起きたときに、知らせてもらう側」と考えると読みやすくなります。

`ReservationService` は、受け手が何をするかも、何個あるかも知りません。知っているのは、「確定した」「取り消された」と知らせることだけです。

## 8. 元の形で十分な条件

Observer の形は、いつも順に呼ぶ形よりよいわけではありません。次のような場合は、順に呼ぶ形で十分です。

- **受け手が2〜3個で、増える見込みがない**：確定したら何が起きるかを、1つのメソッドで読めます
- **処理どうしに、順番や受け渡しがある**：順番が `confirm` にそのまま見えるので、順に呼ぶ形のほうが素直です

失敗したら確定そのものをやめるべき処理は、どちらの形を選んでも、受け手にしません。支払いの処理のように、確定の中で直接呼びます。

もう一つ、**出来事の種類** が増えていく場合も考えます。出来事とは、確定・取消のような、知らせるきっかけです。日時の変更や延長も知らせたくなると、知らせる形では、`ReservationListener` にメソッドを足し、受け手のクラスを全部開くことになります。Day 1 の6節「問い2：全方式に共通の操作を一つ増やすとき、どこを直すか」と、同じことが起きます。

### 状態が増えても、分けずに済んだ例：清掃の手配

Day 3 の7節「元の形で十分な条件」で、「状態が増えたら、この形にする」ではない、と書きました。清掃の手配が、もう一つの例です。

清掃を外部の業者に頼むようになると、清掃の手配に「業者の返答待ち」と「受諾済み」という状態が増えます。予約の取消・日時の変更・清掃の再手配で、することは状態によって変わります。ところが、違いを調べると、「今の依頼をどう止めるか」の一点だけでした。

- 返答待ちなら、依頼を取り下げる
- 受諾済みなら、業者に取消を連絡する

この決まりを一つのメソッドにまとめれば足り、状態ごとのクラスは要りませんでした。状態が増えたことだけでは、状態ごとにまとめる理由になりません。

## 9. 完了チェックとまとめ

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 問い1：2つの形のそれぞれについて、開くファイルと直すところを書いた
- 問い2：2つの形での足し方と、知らせる形の利点が効くか、自分が選ぶ形を、理由と一緒に書いた
- 解答例と違っていたところを見直した
</div>

- 保存するところまでが、確定・取消そのもの。そのあとの処理は、失敗しても確定・取消をやめず、記録して先に進む
- Observer の形だと、互いに関係しない処理を、`ReservationService` を開かずに足せる。その代わり、確定したら何が起きるかは、`confirm` だけでは分からない
- 順に呼ぶ形だと、確定したら何がどの順で起きるかを、1つのメソッドで読める。処理が少ないときや、順番や受け渡しがあるときは、こちらが素直

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

<div class="callout" markdown="1">
**手元で動かしたい人へ（任意）**：このページのコードは、[GitHub の `code_design/examples/day4`]({{ site.examples_url }}/day4) に、動く形で置いてあります。JDK 21（Java の開発に使うソフト）があれば、そのフォルダで次を実行できます。

```
cd 3-calendar
javac -encoding UTF-8 -d out Day4Check.java
java -cp out Day4Check
```

2つの形に同じ操作をして、起きたことと、その順番が仕様どおりになるかを確かめます。保存や清掃の手配が失敗したときも確かめます。最後に「すべて OK」と出れば成功です。
</div>
