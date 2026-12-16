---
layout: default
title: "Day 2: 定期予約を受け付ける"
---
# Day 2: 定期予約を受け付ける

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 新しい入口を足すときは、今ある処理のうち、どこまでが同じで、どこからが違うかを分けて考える
2. 同じ部分を使う方法は、一つではない。写す方法も、別のクラスに出す方法もある
3. どれを選ぶかは、次の変更でどこを開くかと、入口がこれから増えそうかで考える
</div>

## この日のゴール

- 変更の依頼を読んで、予約を組み立てる処理のどこを直すかを指せる
- 同じ処理をどこに置くかを、理由と一緒に説明できる

コードは、読むだけで進められます。答えを書くための紙かメモ帳を、用意してください。

## 1. 最初にあるもの：Web 予約の受付

貸会議室の予約は、お客さんが Web から申し込みます。部屋・日時・支払い方法を選ぶと、枠を押さえて **仮予約** を作り、予約受付のメールを送ります。支払いの処理は、あとでお客さんが確定したときなので、ここでは行いません。

この処理は、`WebReservationService` の `reserve` にあります。

<!-- code-check: examples/day2/1-web/rental/WebReservationService.java -->
```java
public class WebReservationService {
    // 予約の保存先
    private final ReservationRepository reservations;
    // 料金表
    private final PriceTable priceTable;
    // メールを送る部品
    private final Mailer mailer;

    public WebReservationService(
            ReservationRepository reservations, PriceTable priceTable, Mailer mailer) {
        this.reservations = reservations;
        this.priceTable = priceTable;
        this.mailer = mailer;
    }

    // 予約を1件、受け付ける
    public Reservation reserve(
            Room room, Customer customer,
            TimeSlot slot, PaymentMethod paymentMethod) {
        // 枠が埋まっていれば、例外を投げて止まる
        if (reservations.existsOverlap(room, slot)) throw new SlotTakenException(slot);
        // 料金は、料金表から決める
        int price = priceTable.priceFor(room, slot);
        // 無料で取り消せる期限は、利用日の何日か前（日数は、部屋ごとに決まっている）
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
        // 仮予約として組み立てる。支払い方法も記録する
        Reservation reservation = new Reservation(
                room,
                customer,
                slot,
                paymentMethod,
                price,
                freeCancelUntil,
                ReservationStatus.TENTATIVE);
        // 保存する
        reservations.save(reservation);
        // 予約受付のメールを送る
        mailer.sendReceipt(reservation);
        return reservation;
    }
}
```

使っている部品と型は、次のとおりです。

| 名前 | 何を表すか |
|---|---|
| `Room` | 部屋。`freeCancelDays()` は、利用日の何日前まで無料で取り消せるか |
| `TimeSlot` | 予約する枠。利用日と、開始・終了の時刻 |
| `PriceTable` | 料金表。部屋ごとの時間単価が入っていて、`priceFor` は「時間単価 × 時間」を返す |
| `ReservationRepository` | 予約の保存先。`existsOverlap` は、同じ部屋で時間の重なる予約があるかを調べる |
| `ReservationStatus.TENTATIVE` | 仮予約 |

`reserve` がしていることは、4つに分けられます。

1. 枠の空きを確かめる
2. 予約を **組み立てる**（料金・無料で取り消せる期限・最初の状態を決め、選ばれた支払い方法と一緒に、`Reservation` にまとめる）
3. 保存する
4. 予約受付のメールを送る

予約番号は、保存するときに付きます。組み立てには出てきません。

## 2. 依頼：毎週の予約を、まとめて受け付けたい

次の依頼が来ました。

> 毎週火曜の10時から12時、のように、同じ枠を何週分もまとめて予約したいお客さんがいる。定期予約として受け付けたい。

決まったことは、次の3つです。

- すでに埋まっている週は飛ばして、取れる週だけ予約する
- 取れた予約と、埋まっていた週の両方を、結果として返す
- 予約受付のメールは、1通にまとめる

予約の中身の決め方（料金・無料で取り消せる期限・最初の状態・支払い方法の記録）は、Web 予約と同じです。

では、定期予約から、Web の `reserve` を週の数だけ呼べばよいでしょうか。そのままでは、うまくいきません。

- `reserve` は、保存とメールまで行う。4週分を呼ぶと、メールが4通届いてしまう
- 埋まっている週があると、`reserve` は例外を投げて止まる。その週を飛ばして先に進むかどうかは、定期予約が決めること

使いたいのは、`reserve` の中の **組み立てだけ** です。

## 3. 同じ仕様を、2つの形で読む

定期予約を、2つの形で書きました。どちらも、同じ予約をすると同じ結果になります。

### 定期予約のクラスに、組み立ての行を写す形

定期予約のクラス `RecurringReservationService` を新しく作り、`reserve` の組み立ての行を写します。`WebReservationService` は、1節「最初にあるもの：Web 予約の受付」のままです。

<!-- code-check: examples/day2/2-recurring/rental/copied/RecurringReservationService.java -->
```java
// 毎週の枠を、まとめて受け付ける
public RecurringResult reserveWeekly(
        Room room, Customer customer,
        List<TimeSlot> slots, PaymentMethod paymentMethod) {
    // 取れた予約
    List<Reservation> created = new ArrayList<>();
    // 埋まっていた枠
    List<TimeSlot> taken = new ArrayList<>();
    for (TimeSlot slot : slots) {
        // 枠が埋まっている週は、記録して飛ばす
        if (reservations.existsOverlap(room, slot)) {
            taken.add(slot);
            continue;
        }
        // 料金は、料金表から決める
        int price = priceTable.priceFor(room, slot);
        // 無料で取り消せる期限は、利用日の何日か前（日数は、部屋ごとに決まっている）
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
        // 仮予約として組み立てる。支払い方法も記録する
        Reservation reservation = new Reservation(
                room,
                customer,
                slot,
                paymentMethod,
                price,
                freeCancelUntil,
                ReservationStatus.TENTATIVE);
        created.add(reservation);
    }
    // 取れた予約を、まとめて保存する
    reservations.saveAll(created);
    // 予約受付のメールを、1通にまとめて送る
    mailer.sendRecurringReceipt(customer, created, taken);
    return new RecurringResult(created, taken);
}
```

`slots` には、予約したい枠が週の数だけ入っています。`RecurringResult` は、取れた予約（`created`）と、埋まっていた枠（`taken`）をまとめた型です。

### 組み立てを、別のクラスに出す形

こちらは、組み立てだけをするクラス `ReservationFactory` を作ります。`Factory` は「工場」という意味の英語で、ここでは予約を作るクラスに付けています。

<!-- code-check: examples/day2/2-recurring/rental/factory/ReservationFactory.java -->
```java
public class ReservationFactory {
    // 料金表
    private final PriceTable priceTable;

    public ReservationFactory(PriceTable priceTable) {
        this.priceTable = priceTable;
    }

    // 予約を組み立てて返す。保存とメールは、しない
    public Reservation create(
            Room room, Customer customer,
            TimeSlot slot, PaymentMethod paymentMethod) {
        // 料金は、料金表から決める
        int price = priceTable.priceFor(room, slot);
        // 無料で取り消せる期限は、利用日の何日か前（日数は、部屋ごとに決まっている）
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
        // 仮予約として組み立てる。支払い方法も記録する
        return new Reservation(
                room,
                customer,
                slot,
                paymentMethod,
                price,
                freeCancelUntil,
                ReservationStatus.TENTATIVE);
    }
}
```

Web の `reserve` は、組み立ての行の代わりに、`create` を呼びます。

<!-- code-check: examples/day2/2-recurring/rental/factory/WebReservationService.java -->
```java
// 予約を1件、受け付ける
public Reservation reserve(
        Room room, Customer customer,
        TimeSlot slot, PaymentMethod paymentMethod) {
    // 枠が埋まっていれば、例外を投げて止まる
    if (reservations.existsOverlap(room, slot)) throw new SlotTakenException(slot);
    // 予約を組み立てる
    Reservation reservation = factory.create(room, customer, slot, paymentMethod);
    // 保存する
    reservations.save(reservation);
    // 予約受付のメールを送る
    mailer.sendReceipt(reservation);
    return reservation;
}
```

定期予約も、同じ `create` を呼びます。

<!-- code-check: examples/day2/2-recurring/rental/factory/RecurringReservationService.java -->
```java
// 毎週の枠を、まとめて受け付ける
public RecurringResult reserveWeekly(
        Room room, Customer customer,
        List<TimeSlot> slots, PaymentMethod paymentMethod) {
    // 取れた予約
    List<Reservation> created = new ArrayList<>();
    // 埋まっていた枠
    List<TimeSlot> taken = new ArrayList<>();
    for (TimeSlot slot : slots) {
        // 枠が埋まっている週は、記録して飛ばす
        if (reservations.existsOverlap(room, slot)) {
            taken.add(slot);
            continue;
        }
        // 予約を組み立てる
        Reservation reservation = factory.create(room, customer, slot, paymentMethod);
        created.add(reservation);
    }
    // 取れた予約を、まとめて保存する
    reservations.saveAll(created);
    // 予約受付のメールを、1通にまとめて送る
    mailer.sendRecurringReceipt(customer, created, taken);
    return new RecurringResult(created, taken);
}
```

空きの確認・保存・メールは、`ReservationFactory` に入れていません。「埋まっていたら止まる」のか「飛ばして進む」のか、メールを1件ごとに送るのか1通にまとめるのかが、入口によって違うからです。

定期予約を足すときの手間も、2つの形で違います。写す形は、Web のコードを変えません。組み立てを出す形は、**動いている Web のコードから** 組み立てを移すので、Web 予約が前と同じように動くことも確かめます。

## 4. 次の依頼：仮予約に、失効の日時を持たせたい

定期予約を始めてしばらくすると、次の依頼が来ました。

> 仮予約のまま、確定されずに残っている枠が増えてきた。いつまでに確定すればよいかを、予約に持たせたい。

業務のルールは、一つだけです。

**受付の日時の3日後までに確定しなければ、失効とする。**

この依頼ですることは、仮予約に **失効の日時** を持たせるところまでです。Web 予約にも、定期予約にも、同じルールを使います。期限が切れた仮予約をどう扱うかは、別の依頼とします。

無料で取り消せる期限とは、別のものです。無料で取り消せる期限は **利用日** から、失効の日時は **受付の日時** から数えます。

## 5. 問い1：失効の日時を持たせるとき、どこを直すか

仮予約に、失効の日時を持たせるとします。組み立ての行を写す形と、組み立てを別のクラスに出す形の **それぞれについて**、次の2つを書いてください。コードを正しく書く必要はありません。

- どのファイルを開くか
- そのファイルの、どこを直すか

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、失効の日時を足したあとのコード</summary>

**どちらの形でも要る変更**

- `Reservation` に、失効の日時の項目 `expiresAt` を足す（コンストラクタの引数も増える）

**写す形で直すところ**

`WebReservationService` と `RecurringReservationService` の2つを開き、それぞれの組み立てに1行を足します。足す行は同じです（`import` の行は数えていません）。

`WebReservationService` の組み立ては、次のようになります。

<!-- code-check: examples/day2/3-expiry/rental/copied/WebReservationService.java -->
```java
// 仮予約として組み立てる。支払い方法も記録する
Reservation reservation = new Reservation(
        room,
        customer,
        slot,
        paymentMethod,
        price,
        freeCancelUntil,
        // 足す（失効の日時は、受付の日時の3日後）
        LocalDateTime.now().plusDays(3),
        ReservationStatus.TENTATIVE);
```

`RecurringReservationService` にも、同じ直しをします。

<!-- code-check: examples/day2/3-expiry/rental/copied/RecurringReservationService.java -->
```java
// 仮予約として組み立てる。支払い方法も記録する
Reservation reservation = new Reservation(
        room,
        customer,
        slot,
        paymentMethod,
        price,
        freeCancelUntil,
        // 足す（失効の日時は、受付の日時の3日後）
        LocalDateTime.now().plusDays(3),
        ReservationStatus.TENTATIVE);
```

`LocalDateTime.now()` は、今の日時です。予約を組み立てるのは受け付けたときなので、その3日後が失効の日時になります。

**組み立てを出す形で直すところ**

`ReservationFactory` を開き、1行を足します。`WebReservationService` と `RecurringReservationService` は、開きません。

<!-- code-check: examples/day2/3-expiry/rental/factory/ReservationFactory.java -->
```java
// 予約を組み立てて返す。保存とメールは、しない
public Reservation create(
        Room room, Customer customer,
        TimeSlot slot, PaymentMethod paymentMethod) {
    // 料金は、料金表から決める
    int price = priceTable.priceFor(room, slot);
    // 無料で取り消せる期限は、利用日の何日か前（日数は、部屋ごとに決まっている）
    LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
    // 仮予約として組み立てる。支払い方法も記録する
    return new Reservation(
            room,
            customer,
            slot,
            paymentMethod,
            price,
            freeCancelUntil,
            // 足す（失効の日時は、受付の日時の3日後）
            LocalDateTime.now().plusDays(3),
            ReservationStatus.TENTATIVE);
}
```

**並べて比べる**

| | 写す形 | 組み立てを出す形 |
|---|---|---|
| 予約の項目 | `Reservation` に足す | `Reservation` に足す |
| 組み立て | `WebReservationService` と `RecurringReservationService` に、1行ずつ | `ReservationFactory` に、1行 |

違いは、「2か所」と「1か所」です。入口が2つなので、大きな差ではありません。入口が3つ、4つと増えれば、写す形で直す場所も同じだけ増えます。

**直し忘れには、気づけるか**

写す形で、片方を直し忘れたとします。`Reservation` のコンストラクタの引数が増えているので、直していないほうは **コンパイルエラー** になります。今回の依頼では、直し忘れたまま動き出すことはありません。

気づきにくいのは、あとで **ルールだけ** が変わるときです。たとえば、「3日後」を「5日後」に変えるとします。片方の `plusDays(3)` だけを `plusDays(5)` に直しても、コンパイルは通ります。そのまま動かすと、Web 予約は5日後、定期予約は3日後に失効する、という食い違いが起きます。組み立てを出す形なら、`plusDays(3)` は1か所にしかないので、この食い違いは起きません。

</details>

## 6. 問い2：Web のクラスのメソッドを、定期予約から呼ぶか

組み立てを2か所に書かない方法は、もう一つあります。新しいクラスを作らずに、**Web のクラスに「組み立てるだけ」のメソッドを作って公開し、定期予約から呼ぶ** 方法です。失効の日時を持たせる前のコードで見てみます。

`WebReservationService` に `buildTentative` を作り、`reserve` からも呼びます。

<!-- code-check: examples/day2/2-recurring/rental/webcreate/WebReservationService.java -->
```java
// 予約を1件、受け付ける
public Reservation reserve(
        Room room, Customer customer,
        TimeSlot slot, PaymentMethod paymentMethod) {
    // 枠が埋まっていれば、例外を投げて止まる
    if (reservations.existsOverlap(room, slot)) throw new SlotTakenException(slot);
    // 予約を組み立てる
    Reservation reservation = buildTentative(room, customer, slot, paymentMethod);
    // 保存する
    reservations.save(reservation);
    // 予約受付のメールを送る
    mailer.sendReceipt(reservation);
    return reservation;
}

// 予約を組み立てて返す。保存とメールは、しない
public Reservation buildTentative(
        Room room, Customer customer,
        TimeSlot slot, PaymentMethod paymentMethod) {
    // 料金は、料金表から決める
    int price = priceTable.priceFor(room, slot);
    // 無料で取り消せる期限は、利用日の何日か前（日数は、部屋ごとに決まっている）
    LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
    // 仮予約として組み立てる。支払い方法も記録する
    return new Reservation(
            room,
            customer,
            slot,
            paymentMethod,
            price,
            freeCancelUntil,
            ReservationStatus.TENTATIVE);
}
```

定期予約は、`WebReservationService` を受け取って、`buildTentative` を呼びます。ほかの行は、組み立てを出す形と同じです。

<!-- code-check: examples/day2/2-recurring/rental/webcreate/RecurringReservationService.java -->
```java
// 予約を組み立てる
Reservation reservation = web.buildTentative(room, customer, slot, paymentMethod);
```

次の2つを書いてください。

- `ReservationFactory` に出す形と、Web のクラスのメソッドを公開する形では、何が違うか。失効の日時を持たせるときに開く場所と、クラスどうしの関係を比べる
- このシステムを受け持つとしたら、自分ならどちらの形を選ぶか。その理由は何か

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、選び方の例</summary>

**同じところ**

失効の日時を持たせるときに開く場所の数は、同じです。どちらの形も、組み立てが1か所にあります。

| | `ReservationFactory` に出す形 | Web のクラスのメソッドを公開する形 |
|---|---|---|
| 予約の項目 | `Reservation` に足す | `Reservation` に足す |
| 組み立て | `ReservationFactory` に、1行 | `WebReservationService` に、1行 |

定期予約を足すときに、動いている Web のコードに手を入れるのも、同じです。組み立ての行を、`reserve` の外へ移すからです。

**違うところ**

違うのは、定期予約が **Web 予約用のクラスに依存する** かどうかです。依存するとは、そのクラスがないと動かない、という関係です。

公開する形では、定期予約が `WebReservationService` を使います。画面からの入力の確認や、メールの送り方など、Web 予約だけの都合でこのクラスを直すたびに、定期予約に影響がないかも確かめることになります。`ReservationFactory` に出す形では、Web 予約と定期予約は、お互いを知りません。

そのかわり、`ReservationFactory` に出す形では、クラスが一つ増えます。

**どちらを選ぶか**

正解は一つではありません。「これから何が増えそうか」を理由にできていれば十分です。たとえば、次のように書けます。

- 予約の入口は、これからも増えそうだ。入口が増えるたびに、Web 予約用のクラスに依存するものを増やしたくない。だから、`ReservationFactory` に出す
- 入口は Web と定期の2つで、これ以上増えない見込みだ。Web 予約のクラスを直すことも少ない。だから、クラスを増やさずに、メソッドを公開する形で足りる

「同じコードが2か所にあるのは、よくないから」だけでは、理由として足りません。どちらの形も、組み立ては1か所です。この2つのどちらを選ぶかの理由まで書けているか、見直してください。

</details>

## 7. この形の名前

組み立てを `ReservationFactory` に出した形は、**作り方を1か所に集める** 形です。**単純な Factory**（ファクトリー）と呼ばれることがあります。役は、次の2つです。

| 役 | 今回のコード |
|---|---|
| 作り方を知っているもの | `ReservationFactory` |
| 作ってもらって使うもの | `WebReservationService`・`RecurringReservationService` |

使う側は、料金や期限の決め方を知らずに、部屋・お客さん・枠・支払い方法を渡すだけで、予約を受け取れます。

名前の似た **Factory Method**（ファクトリーメソッド）は、GoF のパターンの一つで、**これとは別のもの** です。Factory Method は、作るためのメソッドを親クラスに決めておき、何を作るかをサブクラスで変えます。今回は、サブクラスで変えるところがありません。

チームの人に伝えるときは、「予約の組み立ては、`ReservationFactory` にまとめています」のように、何をまとめたかも一緒に言うと、取り違えを防げます。

## 8. 元の形で十分な条件

組み立ては、いつも別のクラスに出したほうがよいわけではありません。予約の入口が Web の1つだけなら、`reserve` の中に書いたままで十分です。直す場所は、初めから1か所です。

出すときには、手間もかかります。クラスが一つ増え、動いている Web のコードにも手を入れます。2つ目の入口ができて、**同じ決め方で予約を作る** と分かってから出しても、遅くはありません。

分ける前に、**データの変更で済まないか** も考えます。たとえば、次の依頼が来たとします。

> 会議室Aの時間単価を、3,000 円から 3,300 円にしたい。

これは、料金表の数字を変えるだけで済みます。2時間の予約の料金は、6,000 円から 6,600 円に変わりますが、予約を組み立てるコードは、どの形でもそのままです。一方、失効の日時は、予約が持つ **項目そのもの** が増えるので、料金表の変更では済みませんでした。

## 9. 完了チェックとまとめ

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 問い1：2つの形のそれぞれについて、開くファイルと直すところを書いた
- 問い2：2つの形の違いと、自分が選ぶ形を、理由と一緒に書いた
- 解答例と違っていたところを見直した
</div>

- 入口が増えたら、同じところ（予約の組み立て）と、入口ごとに違うところ（空きがないときの判断・保存・メール）を分けて考える
- 同じ決め方を1か所に集めると、決め方が変わったときに、直す場所も1か所で済む。入口とは別のクラスに出せば、入口のコードを開かずに済む
- 入口が1つだけなら、分けずに置いておく。数字が変わるだけなら、データの変更で済ませる

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

<div class="callout" markdown="1">
**手元で動かしたい人へ（任意）**：このページのコードは、[GitHub の `code_design/examples/day2`]({{ site.examples_url }}/day2) に、動く形で置いてあります。JDK 21（Java の開発に使うソフト）があれば、そのフォルダで次を実行できます。

```
cd 3-expiry
javac -encoding UTF-8 -d out Day2Check.java
java -cp out Day2Check
```

問い2の公開する形も入れた3つの形に、同じ予約をして、料金・期限・メールが仕様どおりになるかを確かめます。最後に「すべて OK」と出れば成功です。
</div>
