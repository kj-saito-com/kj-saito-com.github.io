# コードの設計とデザインパターン カリキュラム 設計メモ（題材から作り直し）

最終更新: 2026-12-12（Day 5（Adapter）の比較結果を記載。Day 1〜5 はコードで比較を確かめた。Day 6 と候補は未検証）

このメモは、今ある `code_design/` の教材（送料の Strategy・Factory の試作、備品申請の旧版）を前提にしない。`code_design/` の本文・演習・CI には、まだ何も反映していない。旧版の全体設計は [Issue #239](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/239)。

## 目指す形（決定）
- 一つの業務システムが小さく始まって運用され、自然な変更依頼が来るたびに、その箇所をリファクタリングする
- 受講者はまずコードを見て「ここ、直しづらいな」と感じ、そのあとで「こう分ければ、次はここだけで済む」と納得する。パターン名はそのあと
- 各回で見せるのは「何を読まずに済むか」「どこを直せば済むか」「組み立てる手間がどう変わるか」。減る手間がコードに出ていること
- パターンを見せるための要件や不具合は足さない。まず現場で選ぶ素直な方法（データで済む、共通メソッドで済む、SQL で済む）を考え、それで足りるならパターンを使わない
- 比較は公平にする。比較相手は「わざと散らかした形」ではなく、現場で素直に書いた形（共通クラスに `switch` を置く、など）
- 「元の形で十分な条件」と「どんな変更が来たら判断を変えるか」を、各回に必ず書く

## 前提（合意）
- Strategy と Template Method は、選ぶ時点（実行時か、コードを書くときか）では区別しない。違いは構造：共通の手順がサブクラスの処理を呼ぶのが Template Method、使う側が受け取った部品に処理を任せるのが Strategy。種類ごとの実装を開発者が書く設計でも、部品として渡すなら Strategy は成立する
- Strategy も State も、仕組みは多態性。名前が違うのは、何を差し替えるためかが違うから
- 「予約を組み立てる」回は、GoF の Factory Method ではない。Kerievsky のカタログでも、生成の知識を Factory に集めること（書籍の目次では Move Creation Knowledge to Factory、Web のカタログでは Consolidate Creation with Factory）と、Factory Method を導入すること（Introduce Polymorphic Creation with Factory Method）は別の項目。回の見出しに「Factory」とだけ出すと Factory Method を学べるように見えるので、見出しは「予約を組み立てる」のようにする

## 題材（仮決め）：貸会議室の予約システム
選んだ理由：同じシステムの別々の箇所に、自然に変更が来る（支払い方法が増える → Strategy、予約の入口が増える → 組み立て、問い合わせ対応に状態が増える → State、確定後に清掃や受付スタッフが関わる → Observer、拠点が増えて鍵のメーカーが変わる → Adapter）。料金表やキャンセル料のように、データの変更で済ませる依頼もある。

### 最初に動いている範囲（案）
- Web から部屋と日時を選んで予約する。料金は時間単価 × 時間
- 予約を受け付けたら、予約受付のメールを送る（確定の知らせとは別）。スタッフは予約一覧の画面を見る
- 支払いは、法人への月次請求だけ（月末に請求書を送る）
- 予約についての問い合わせを、メールで受けている。スタッフが返信し、問い合わせには「未対応・対応中・お客さんの返信待ち・完了」の状態がある
- 確定・取消・延長の操作がある（Day 1 のコードがこの3つを前提にするため、最初の範囲に含める。予約の状態による可否は、操作ごとに状態を確かめる形のままにする）

### 受付と確定の境目（仮決め。全回でそろえる）
このメモでは、「予約の受付」は予約を受け付ける操作、「受付スタッフ」は拠点の受付にいる人を指す。

予約の受付（`reserve`）は、枠を押さえて仮予約（`TENTATIVE`）を作り、予約受付のメールを送るところまで。確定（`confirm`）は、利用者があとから行う別の操作で、ここで支払いの処理が走り、予約が確定（`CONFIRMED`）になる。

機能が増える順番：当初は、仮予約に期限がなく、利用者が確定するまで仮予約のまま残る。Day 2 の最後の依頼で、仮予約に失効の日時を持たせる。失効の日時を過ぎた仮予約を失効させる処理は、本編の回では扱わない（予約の状態は、操作ごとの `if` で足りる例。下の「State の題材を選ぶまでに比べたもの」を参照）。

- Day 1：支払いの処理（`onConfirm`）が走るのは、確定の操作のとき。受付のときには走らない。支払い方法は、受付のときに選んで予約に記録する
- Day 2：組み立てるのは仮予約。入口ごとに送るメールは予約受付のメール（`sendReceipt`）で、確定の知らせではない
- Day 3：予約ではなく、問い合わせ対応が題材。受付と確定の境目には関わらない
- Day 4：清掃の手配と受付スタッフへの通知のきっかけは、確定の操作。仮予約の受付では動かない
- 確定の操作は、利用者が行う（決定）。支払い方法は、受付のときに選んで予約に記録してある。確定のときは選び直さず、記録された方法で支払いの処理をする
- 予約が持つ料金は、予約したときの料金だけで、あとから変わらない（決定）。延長は、利用の当日に起きる別の追加料金として記録し、支払いの処理（`onExtend`）もその追加料金に対して行う。取消は利用が始まる前にしか起きないので、「延長したあとに取り消す」場面はない。取消の返金は、いつも「予約の料金 − 取消料」。利用の前に時間を延ばすのは、延長ではなく予約の変更として扱う

### データの変更で済ませる依頼（パターンを使わない例）
- 時間帯ごとの料金、半日パック → 料金表
- Web からのキャンセルと取消料（3日前まで無料、以降は料率）→ 部屋ごとの料率の表
- 一覧の並べ替え → SQL
- 置き場所は未決。案：Day 1 の前の導入として置く（Day 1 が取消料を使うため）

## 全回の順番（仮決め・本編6回＋候補1回）

| 回 | 題材 | 受講者が考えること | 状況 |
|---|---|---|---|
| Day 1 Strategy | 月次請求にカードを追加し、さらに回数券を検討する | 確定・取消・延長に散らばる処理を、支払い方法ごとにまとめると何が変わるか | コードで確認済み |
| Day 2 予約を組み立てる | Web 予約に加え、定期予約を受け付ける | 料金・取消期限・初期状態の決め方を共有しながら、空き枠の判断やメールの送り方を入口ごとに保てるか | コードで確認済み |
| Day 3 State | 問い合わせ対応で、「社内で確認している間は保留にしたい」という依頼が来る | 入力ごとのメソッドで状態を調べる形と、状態ごとに動作をまとめる形を比べる。保留中に何が起きるかを、どこで読むか | コードで確認済み |
| Day 4 Observer | 予約の確定後に、清掃の手配と受付スタッフへの通知が加わる。取り消されたら、それも取り消す | 確定・取消の処理から順に呼ぶ形と、確定・取消を知らせて受け手がそれぞれ動く形を比べる。受け手を足すときに、どこを開くか | コードで確認済み |
| Day 5 Adapter | 2拠点目で別メーカーの鍵を使う | 暗証番号の発行・取消の呼び方をどこでそろえるか。予約の処理の中でメーカーごとに分ける形と、予約の側の言葉で呼び方を決めてメーカーの部品を合わせる形を比べる | コードで確認済み |
| Day 6 Decorator | 一部の拠点でだけ、鍵サービスの所要時間と失敗を記録する | Day 5 でそろえた呼び方のまま、記録を追加できるか | 未検証 |
| Day 7 Template Method（候補） | 月次の処理が、請求書に加えて清掃業者への支払明細などに増える。全部に「失敗した相手は飛ばして、最後に一覧で知らせる」を入れる | 共通の流れに、処理ごとの手順（対象を集める・1件処理する・結果をまとめる）を渡す形と、親クラスが流れを持ち、サブクラスが手順を埋める形を、同じ依頼で比べる | 未検証。差が出なければ外す |

回どうしのつながり：
- Day 2 の最後の比較は「仮予約の自動失効（予約に失効日時を持たせる）」で行う。Day 2 では、失効の日時を予約に持たせるところまで（組み立てる場所を1か所直せば済むことを見せる）。期限切れになった仮予約を失効させる処理は、本編では扱わない
- Day 4 の最後で、清掃の手配を例に、Day 3 を短く振り返る（状態が増えても、止め方を一つにまとめれば足りた）
- Day 6 は Day 5 でそろえた呼び方が前提
- Day 7 は、Day 4 で清掃の手配が入ったあとの話（清掃業者への支払いが生まれる）

## Day 1：Strategy（支払い方法）

### 変更前の素直な形
共通の `PaymentService` に、確定・取消・延長のメソッドがあり、それぞれに支払い方法の `switch` がある（月次請求とカードの2つから始める）。

```java
class PaymentService {
    private final CardGateway cards;       // カード会社の API
    private final BillingLedger billing;   // 月次請求の明細

    void onConfirm(Reservation r) {
        switch (r.paymentMethod()) {
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), r.price());
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), r.price());
        }
    }
    void onCancel(Reservation r, int cancelFee) {
        switch (r.paymentMethod()) {
            case MONTHLY_BILLING -> {
                billing.remove(r.id());
                if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
            }
            case CARD -> cards.refund(r.id(), r.price() - cancelFee);
        }
    }
    void onExtend(Reservation r, int extraPrice) {
        switch (r.paymentMethod()) {
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), extraPrice);
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), extraPrice);
        }
    }
}
```

### 変更後の形
```java
interface Payment {
    void onConfirm(Reservation r);
    void onCancel(Reservation r, int cancelFee);
    void onExtend(Reservation r, int extraPrice);
}

class CardPayment implements Payment {
    private final CardGateway cards;
    public void onConfirm(Reservation r) { cards.charge(r.id(), r.customer().cardToken(), r.price()); }
    public void onCancel(Reservation r, int cancelFee) { cards.refund(r.id(), r.price() - cancelFee); }
    public void onExtend(Reservation r, int extraPrice) { cards.charge(r.id(), r.customer().cardToken(), extraPrice); }
}

class Payments {
    Payment forMethod(PaymentMethod method) {
        return switch (method) {
            case MONTHLY_BILLING -> monthlyBilling;
            case CARD -> card;
        };
    }
}

class CancelService {
    void cancel(Reservation r, int cancelFee) {
        Payment payment = payments.forMethod(r.paymentMethod());   // 予約に記録した支払い方法で選ぶ
        payment.onCancel(r, cancelFee);
    }
}
```

そろえること：取消や延長でも、その予約で選んだ支払い方法を使う。予約に支払い方法を記録し、操作のときに対応する部品を選ぶ。`forMethod` に分岐が残るのは自然（そこで一度「カードの処理を使う」と決めれば、確定・取消・延長のたびに呼び出し側が支払い方法を見て判断し直さずに済む）。支払い基盤の全体は説明しない。

### 変更後に減る手間（コードで確認済み）

| 読みたいこと・やりたいこと | `switch` の形 | まとめる形 |
|---|---|---|
| カードの予約は、確定・取消・延長でどう扱われるか | 3つのメソッドから `case CARD` を拾う | `CardPayment` を読めば一通り分かる |
| 月次請求だけを試したい | カード会社の API も持つ共通クラスを組み立てる | `MonthlyBilling` と、請求に必要な部品だけを用意する |
| 回数券を足したい | フィールドとコンストラクタ、3つの操作それぞれに分岐を足す | 回数券の部品を作り、選ぶ場所（`forMethod`）に登録する |
| 回数券の分岐を1つ書き忘れた | コンパイルは通り、その操作では何も起きない | `forMethod` の書き忘れはコンパイルエラー |

### 元の形で十分な条件・判断が逆になる変更
- Day 1 の最後に、「支払い方法が増えるとき」と「全方式に新しい操作が増えるとき」で、直しやすさが逆になる比較を残す。新しい操作の実装は両方の形で必要だが、`switch` の形はメソッドを1つ足すだけで、Strategy の形はインターフェースと各実装を編集する
- 回数券はこの比較に使う
- 支払い方法が2つのまま増えず、操作のほうが増えていく見込みなら、`switch` の形で十分

### 本文にするときの注意
- `switch` の表現は次に絞る：「この enum を使った `switch` 文では、`case` を書き忘れてもコンパイルが通る。`forMethod` の `switch` 式は全ケースを扱う必要がある」。Java 21 には、全ケースを扱う必要がある `switch` 文もある（パターンや `null` を使うものなど。JLS 14.11.2）ので、「`switch` 文は書き忘れに気づけない」と一般化しない
- 延長は、利用の当日に起きる別の追加料金として扱う（「受付と確定の境目」を参照）。`onExtend` が受け取るのは追加料金で、予約の料金（`r.price()`）は変わらない。取消は利用の前にしか起きないので、取消の返金は「予約の料金 − 取消料」で、延長分は関わらない。本文では、この前提を一文で書く
- 回数券は円ではなく時間（枚数）で払う。延長では延長の時間も渡す必要があり、引数が1つ増える（どちらの形でも同じで、差にはならない）
- 回数券の取消時に戻す条件は未決。決まってから例に入れる。決まらなければ、3つ目を現地払いにする手もある

## Day 2：予約を組み立てる

### 変更前の素直な形
Web 予約の `reserve` に、空きの確認・組み立て・保存・予約受付のメールが一つにある。定期予約は、埋まっている週があったときの判断（全件やめるか、空いている週だけ取るか）が自分の仕事で、予約受付のメールも1通にまとめたい。`reserve` を呼ぶと、週ごとに保存と予約受付のメールの送信まで行ってしまうので、呼べない。素直に作ると、組み立ての3行（料金・無料取消の期限・初期状態）を写す。

```java
class WebReservationService {
    Reservation reserve(Room room, Customer customer, TimeSlot slot) {
        if (reservations.existsOverlap(room, slot)) throw new SlotTakenException(slot);
        int price = priceTable.priceFor(room, slot);
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
        Reservation reservation = new Reservation(room, customer, slot, price, freeCancelUntil, Status.TENTATIVE);
        reservations.save(reservation);
        mailer.sendReceipt(reservation);
        return reservation;
    }
}
```

### 変更後の形
組み立てだけを外に出す。空きの確認・保存・予約受付のメール・判断は、入口ごとに残す。

```java
class ReservationFactory {
    Reservation create(Room room, Customer customer, TimeSlot slot) {
        int price = priceTable.priceFor(room, slot);
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
        return new Reservation(room, customer, slot, price, freeCancelUntil, Status.TENTATIVE);
    }
}

class RecurringReservationService {
    RecurringResult reserveWeekly(Room room, Customer customer, List<TimeSlot> slots) {
        List<TimeSlot> taken = slots.stream().filter(s -> reservations.existsOverlap(room, s)).toList();
        List<Reservation> created = slots.stream().filter(s -> !taken.contains(s))
                .map(s -> factory.create(room, customer, s)).toList();
        reservations.saveAll(created);
        mailer.sendRecurringReceipt(customer, created, taken);
        return new RecurringResult(created, taken);
    }
}
```

### 変更後に減る手間（コードで確認済み）
次の依頼「仮予約の自動失効（予約に失効日時を持たせる）」で比べる。

| | 写した形 | 組み立てを出した形 |
|---|---|---|
| 直す場所 | Web・電話・定期の3か所 | `create` の1か所 |
| 作る側が知っていること | 料金表、無料取消の日数、初期状態、失効の決め方 | 部屋・利用者・日時を渡すことだけ |
| 残る違い | ― | 空きの確認・保存・予約受付のメール・判断は、入口ごとに書く |

### 元の形で十分な条件
- 予約の入口が Web の1つだけのうちは、`reserve` の中に書いたままで十分
- 比べる相手は、「`WebReservationService` に、組み立てだけのメソッド（料金・無料取消の期限・初期状態をそろえた予約を、保存せずに返す）を作って公開し、定期予約から呼ぶ」形。これでも写さずに済む（`reserve` そのものは、保存と予約受付のメールまで行うので呼べない）
- ただしこの形では、定期予約と電話予約が、Web 予約用のクラスに依存する。Web 予約だけの事情（画面からの入力の確認、予約受付のメールの送り方など）でそのクラスを直すたびに、ほかの入口への影響を確かめることになる。組み立てを `ReservationFactory` に出す理由はそこ

### 本文にするときの注意
- Day 1 のあとなので、予約を作るときに支払い方法も記録する（組み立てに渡す）
- 定期予約の判断（全件やめるか、空いている週だけ取るか）は、組み立てに混ぜない

## Day 3：State（問い合わせ対応）

### 最初にあるもの
予約についての問い合わせを、メールで受けている。問い合わせには状態があり、入力は3つ。どの入力も、問い合わせがどの状態のときにも届く。

| 入力 | 未対応 | 対応中 | お客さんの返信待ち | 完了 |
|---|---|---|---|---|
| お客さんのメールが届く | 追記するだけ | 追記して、担当に知らせる | 追記して対応中に戻し、担当に知らせる | 7日以内なら再開。過ぎていたら新しい問い合わせを起こす |
| スタッフが返信する | 担当を自分にして送り、返信待ちへ | 送って、返信待ちへ | 送る（追伸） | できない |
| 時間がたつ | 1日で責任者に知らせる | 2日動きがなければ担当に催促 | 7日返信がなければ完了にする | 何もしない |

日数などの数字は仮のもの。

### 変更の依頼（本編で置くのは、この一つ）
「社内で確認している間は、問い合わせを保留にしたい。保留中にもお客さんのメールは届く。そのとき、追記・通知・再開のどれをするか決めたい」

入力の種類はそのままで、状態が一つ増える。増えた状態は、3つの入力すべてに答えを持つ必要がある。

保留中の動作（決定。両方の形で同じものを見せる）：

| 入力 | 保留中の動作 |
|---|---|
| お客さんのメールが届く | 追記して、担当に知らせる。保留は続ける |
| スタッフが返信する | 送って、保留を解き、お客さんの返信待ちにする |
| 時間がたつ | 保留にしてから3日が経過した時点（3日ちょうどを含む）から、同じ保留につき一度だけ、担当に知らせる。最後のやり取りからではなく、保留に入った日時から数える |

保留に入った日時は、保留にする操作のときに問い合わせに記録する。知らせたかどうか（`holdReminderSent`）も問い合わせに持ち、保留にするたびに「まだ知らせていない」に戻す。時間の経過は何度も呼ばれる（定期的な見回り）ので、知らせたあとは、同じ保留では知らせない。

### 変更前の素直な形（入力ごとのメソッドに `switch`）
保留を足すには、メールの受信・スタッフの返信・時間の経過の3つのメソッドを開き、それぞれに `case` を足す。下は、保留を足したあとの形。保留の `case` は3つとも載せ、ほかの状態の `case` は一部を省いている。

```java
class InquiryService {
    void customerMail(Inquiry q, Mail mail) {
        switch (q.status()) {
            case NEW -> q.append(mail.body(), mail.receivedAt());
            case IN_PROGRESS -> {
                q.append(mail.body(), mail.receivedAt());
                notifier.toAssignee(q, "お客さんから追加の連絡");
            }
            case WAITING_CUSTOMER -> {
                q.append(mail.body(), mail.receivedAt());
                q.setStatus(Status.IN_PROGRESS);
                notifier.toAssignee(q, "お客さんから返信");
            }
            case ON_HOLD -> {                                             // ← 保留で足す（1か所目）
                q.append(mail.body(), mail.receivedAt());
                notifier.toAssignee(q, "保留中にお客さんから連絡");
            }
            case CLOSED -> { /* 7日以内なら再開、過ぎていたら新しい問い合わせ */ }
        }
    }

    void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        switch (q.status()) {
            // 未対応・対応中・お客さんの返信待ちの case は省略
            case ON_HOLD -> {                                             // ← 保留で足す（2か所目）
                outbox.send(q, text);
                q.append(text, now);
                q.setStatus(Status.WAITING_CUSTOMER);
            }
            case CLOSED -> throw new IllegalStateException("完了した問い合わせには返信できません");
        }
    }

    void timePassed(Inquiry q, LocalDateTime now) {
        switch (q.status()) {
            // 未対応・対応中・お客さんの返信待ちの case は省略
            case ON_HOLD -> {                                             // ← 保留で足す（3か所目）
                if (!q.holdReminderSent() && !now.isBefore(q.heldAt().plusDays(3))) {
                    notifier.toAssignee(q, "保留にしてから3日たった");
                    q.markHoldReminderSent();
                }
            }
            case CLOSED -> { }
        }
    }
}
```

### 変更後の形（状態ごとにまとめる）
```java
interface InquiryState {
    void customerMail(Inquiry q, Mail mail, Tools t);
    void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now, Tools t);
    void timePassed(Inquiry q, LocalDateTime now, Tools t);
}

class OnHold implements InquiryState {                  // 保留（社内で確認中）。足すのはこのクラスと、下の対応づけの1行。3つの動作は、上の3つの case と同じ
    public void customerMail(Inquiry q, Mail mail, Tools t) {
        q.append(mail.body(), mail.receivedAt());
        t.notifier().toAssignee(q, "保留中にお客さんから連絡");
    }
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now, Tools t) {
        t.outbox().send(q, text);
        q.append(text, now);
        q.setStatus(Status.WAITING_CUSTOMER);
    }
    public void timePassed(Inquiry q, LocalDateTime now, Tools t) {
        if (!q.holdReminderSent() && !now.isBefore(q.heldAt().plusDays(3))) {
            t.notifier().toAssignee(q, "保留にしてから3日たった");
            q.markHoldReminderSent();
        }
    }
}

class InquiryService {
    private InquiryState stateOf(Inquiry q) {
        return switch (q.status()) {
            case NEW -> new NewInquiry();
            case IN_PROGRESS -> new InProgress();
            case WAITING_CUSTOMER -> new WaitingCustomer();
            case ON_HOLD -> new OnHold();
            case CLOSED -> new Closed();
        };
    }
    void customerMail(Inquiry q, Mail mail) { stateOf(q).customerMail(q, mail, tools); }
    // staffReply・timePassed も同じ形
}
```

保留にする・保留を解く操作は、この例では状態の部品に入れず、サービスのメソッドに置く（どちらの形でも同じ書き方）。理由は、この二つが「許される状態かを確かめて、決まった状態に切り替える」だけだから（保留にするときは、保留に入った日時も記録する）。これはこの例での判断で、決まりではない。特定の状態でしか起きない操作でも、その状態に固有の仕事があるなら、状態のクラスに置いてよい。

### 変更後に減る手間（コードで確認済み）

| 読みたいこと・やりたいこと | 入力ごとの形 | 状態ごとの形 |
|---|---|---|
| 保留を足す | メールの受信・スタッフの返信・時間の経過の3か所を開く | `OnHold` に3つの動作をまとめ、対応づけに1行足す |
| 保留中に何が起きるか | 3つのメソッドから拾う | `OnHold` を読めば分かる |
| メールを受信したら、状態ごとにどうなるか | `customerMail` を読めば分かる | 状態の数だけクラスを見る |

3行目は、入力ごとの形のほうが読みやすい。どちらの読み方が多いかで選ぶ。

### コンパイルでの検出（今回のコードの書き方で得られた利点）
- 状態ごとの形で、状態を足して対応づけを忘れるとコンパイルエラーになり、`OnHold` で入力の一つを書き忘れてもコンパイルエラーになる。これは、状態と部品の対応を、全ケースを扱う必要がある `switch` 式にし、インターフェースの各入力に既定の実装を置いていないから
- 入力ごとの形は、上のコード（値を返さない `switch` 文）だと、状態だけ足して `case` を書かなくてもコンパイルが通り、保留中に届いたメールが追記されずに消える
- ただし、入力ごとの形でも、各入力を全ケースを扱う必要がある `switch` 式（たとえば次の状態を返す式）で書けば、分岐の漏れはコンパイルで検出できる（確かめた）
- つまり、検出は形そのものの利点ではなく、書き方で得られる利点。書き方をそろえても残る差は、「保留中の動作をどこで読むか」

### 元の形で十分な条件
- 表のマスの多くが「できない」になる（操作のほとんどが、特定の状態でしか起きない）なら、状態の列と、操作ごとの確認で足りる
- 状態ごとの違いが、一つの決まりにまとめられるなら、共通のメソッド一つで足りる（清掃の手配がこの例。Day 4 の最後で振り返る）
- 入力の種類が増えていく見込みなら、入力ごとの形のほうが足しやすい（Day 1 の「操作が増えるとき」と同じ）

### 対比は Day 3 に置かない
Day 3 は、問い合わせ対応だけで比較が成り立つ。清掃の手配との対比は、清掃の仕事を知ったあとの Day 4 の最後で、短く振り返る（Day 4 の「最後に短く振り返る」を参照）。

### 本文にするときの注意
- 日数（1日・2日・3日・7日）は、架空の業務ルールとして置く
- 未対応（1日で責任者に知らせる）と対応中（2日動きがなければ担当に催促）の知らせも、保留と同じ問題がある。本文にするときに、境界（ちょうどを含むか）と回数（一度だけか、動きがあるたびに数え直すか）を決め、両方の形で同じ書き方にそろえる。上の表とコードの省略した部分は、まだ `isAfter` で毎回知らせる形のまま
- 時間の経過は、今の日時を引数で受け取っている。本文では「時刻を固定して試せる」と説明するところまでにする。これは処理に使う値を渡しているだけなので、「依存を外から渡す」の例としては出さない

### State の題材を選ぶまでに比べたもの（どれもコードで確認）

| 候補 | 状態で中身が変わるところ | 結果 |
|---|---|---|
| 予約（仮予約・確定） | 取消と変更が2通りずつ。ほかは「できる・できない」だけ | 操作ごとの `if` で十分。状態ごとの形は、クラスと行が増え、取消を状態ごとに追うのに3か所を見る |
| 予約に「承認待ち」を足す（営業時間外はスタッフの承認） | 変更と取消の前に「審査を取り下げて仮予約に戻す」が入るだけ | 結果は変わらず。前置きが3行増えただけ |
| 清掃の手配（外注・点検） | 取消・日時の変更・再手配で、止め方が2通り。点検待ちは順番を示すだけ | 共通のメソッド一つと `enum` で十分 |
| 法人の利用申込み（月次請求の審査） | 内容を直す（3通り）、申し込む（2通り）、取りやめる（3通り） | 状態ごとに読める価値は出る。ただし、差し戻しを足すと新しい操作も増え、マスの多くは「できない」なので既定の実装が要る。直す手間の数は同じくらい |
| 問い合わせ対応 | 3つの入力が、どの状態にも届き、状態ごとに答えが違う | 本編に採用。状態を一つ足すと、入力ごとの形は3か所を開き、状態ごとの形は1クラスにまとまる |

分かれ目は二つ。同じ入力がどの状態にも届くかどうか（届かないなら、操作ごとに状態を確かめれば足りる）と、状態ごとの違いを一つの決まりにまとめられるかどうか。業務システムでは、操作の多くが特定の状態でしか起きないので、State の形が要る場面は多くない。受講者には「状態が増えたら State」ではないことも伝える。

## Day 4：Observer（確定のあとの手配と通知）

### 最初にあるもの
予約を確定すると、支払いの処理をして、予約を確定にして保存し、確定のメールを送る。確定した予約を取り消すと、取消料と支払いの処理をして、予約を取消にして枠を空け、保存し、取消のメールを送る。

### 変更の依頼
「確定したら、清掃の手配と、受付スタッフへの通知もしてほしい。取り消されたら、清掃の手配も取り消し、受付スタッフにも知らせてほしい」

### 確定・取消と、そのあとの処理の境目（両方の形で同じ）
- 予約の変更を保存する（`reservations.save(r)`）ところまでが、確定・取消そのもの。保存に失敗したら例外で止まり、そのあとの処理（メール・清掃・受付スタッフへの通知）は一つも動かない
- そのあとの処理は、保存できてから動かす。そのあとの処理だけが失敗しても、予約の確定・取消はそのままにし、失敗を記録して次の処理に進む
- 支払いの処理が済んだあとで保存に失敗したときに、支払いをどう戻すかは、この教材では扱わない（データベースのトランザクションと、外部サービスとのずれの話になるため）

### 変更前の素直な形（確定・取消の処理から、順に呼ぶ）
```java
class ReservationService {
    // フィールド：payments, cancelFees, slots, reservations, mailer, cleaning, frontDesk, failures（コンストラクタで8つ受け取る）

    void confirm(Reservation r) {
        if (r.status() != Status.TENTATIVE) throw new IllegalStateException("仮予約だけ確定できます");
        payments.forMethod(r.paymentMethod()).onConfirm(r);
        r.setStatus(Status.CONFIRMED);
        reservations.save(r);                                                    // ここまでが確定。保存できてから、あとの処理に進む
        afterwards("確定のメール", r, () -> mailer.sendConfirmed(r));
        afterwards("清掃の手配", r, () -> cleaning.arrange(r));                  // ← 足す
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyConfirmed(r));   // ← 足す
    }

    void cancel(Reservation r, LocalDate today) {
        if (r.status() != Status.CONFIRMED) throw new IllegalStateException("確定した予約だけ、ここで取り消せます");
        payments.forMethod(r.paymentMethod()).onCancel(r, cancelFees.feeFor(r, today));
        r.setStatus(Status.CANCELLED);
        slots.release(r);
        reservations.save(r);                                                    // ここまでが取消
        afterwards("取消のメール", r, () -> mailer.sendCancelled(r));
        afterwards("清掃の取消", r, () -> cleaning.cancelFor(r));                 // ← 足す
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyCancelled(r));   // ← 足す
    }

    // 確定・取消は保存まで済んでいるので、あとの処理が失敗しても止めず、記録だけ残す
    private void afterwards(String what, Reservation r, Runnable task) {
        try { task.run(); } catch (RuntimeException e) { failures.record(what, r, e); }
    }
}
```

### 変更後の形（確定・取消を知らせ、受け手がそれぞれ動く）
```java
interface ReservationListener {
    void confirmed(Reservation r);
    void cancelled(Reservation r);
}

class ReservationService {
    // フィールド：payments, cancelFees, slots, reservations, listeners, failures

    void confirm(Reservation r) {
        if (r.status() != Status.TENTATIVE) throw new IllegalStateException("仮予約だけ確定できます");
        payments.forMethod(r.paymentMethod()).onConfirm(r);
        r.setStatus(Status.CONFIRMED);
        reservations.save(r);                                                    // ここまでが確定。保存できてから知らせる
        for (ReservationListener l : listeners) afterwards(l, r, () -> l.confirmed(r));
    }

    void cancel(Reservation r, LocalDate today) {
        if (r.status() != Status.CONFIRMED) throw new IllegalStateException("確定した予約だけ、ここで取り消せます");
        payments.forMethod(r.paymentMethod()).onCancel(r, cancelFees.feeFor(r, today));
        r.setStatus(Status.CANCELLED);
        slots.release(r);
        reservations.save(r);                                                    // ここまでが取消。保存できてから知らせる
        for (ReservationListener l : listeners) afterwards(l, r, () -> l.cancelled(r));
    }

    // 順に呼ぶ形と同じ。受け手の一つが失敗しても止めず、記録して次の受け手に進む
    private void afterwards(ReservationListener l, Reservation r, Runnable task) {
        try { task.run(); } catch (RuntimeException e) { failures.record(l.getClass().getSimpleName(), r, e); }
    }
}

class CleaningArranger implements ReservationListener {          // ← 足す
    public void confirmed(Reservation r) { cleaning.arrange(r); }
    public void cancelled(Reservation r) { cleaning.cancelFor(r); }
}

class FrontDeskNotifier implements ReservationListener {         // ← 足す
    public void confirmed(Reservation r) { frontDesk.notifyConfirmed(r); }
    public void cancelled(Reservation r) { frontDesk.notifyCancelled(r); }
}

// 組み立てる場所（受け手の一覧は、ここで分かる）
new ReservationService(payments, cancelFees, slots, reservations,
        List.of(new MailSender(mailer), new CleaningArranger(cleaning), new FrontDeskNotifier(frontDesk)), failures);
```

支払いの処理は、受け手にしない。失敗したら確定そのものをやめるべき処理なので、確定の中で直接呼ぶ。受け手にするのは、失敗しても確定を取り消さない処理だけ。

### 変更後に減る手間（コードで確認済み）

| 読みたいこと・やりたいこと | 順に呼ぶ形 | 知らせる形 |
|---|---|---|
| 受け手を一つ足す | `ReservationService` を開き、フィールドとコンストラクタ、確定と取消の2か所に足す | 受け手のクラスを一つ作り、組み立てる場所に足す。`ReservationService` は開かない |
| 清掃について、確定と取消で何をするか | 確定と取消の2つのメソッドから拾う | `CleaningArranger` を読めば、対で分かる |
| 確定の処理だけを試す | メール・清掃・受付の代わりを全部用意する | 受け手なしで試せる |
| 確定したら、何がどの順で起きるか | `confirm` を読めば、順番も含めて分かる | `confirm` には「知らせる」としか書かれていない。組み立てる場所と、受け手のクラスを見る |

4行目は、順に呼ぶ形のほうが読みやすい。行数は、順に呼ぶ形が30行、知らせる形が56行（受け手のクラスと組み立てを含む）。

### コンパイルでの検出（今回のコードの書き方で得られた利点）
- 順に呼ぶ形で、確定に清掃の手配を足し、取消に清掃の取消を足し忘れても、コンパイルは通る（取り消した予約の清掃が手配されたまま残る）
- 知らせる形は、受け手のインターフェースに確定と取消の両方があり、既定の実装を置いていないので、取消の側を書き忘れるとコンパイルエラーになる（確かめた）
- これは書き方で得られる利点。出来事（確定・取消）の種類が増えると、すべての受け手に足すことになる。既定の実装（何もしない）を置けば足さずに済むが、書き忘れは検出されなくなる

### 元の形で十分な条件・判断が逆になる変更
- 受け手が2〜3個で、増える見込みがなければ、順に呼ぶ形で十分。確定したら何が起きるかを、1つのメソッドで読める
- 受け手の間で順番に意味があるとき（たとえば、鍵の暗証番号を発行してから、それを確定のメールに載せる）は、順に呼ぶ形のほうが素直。知らせる形は、受け手どうしが互いの結果を使う処理に向かない
- 失敗したら確定をやめるべき処理は、どちらの形でも直接呼ぶ
- 受け手ではなく、出来事の種類が増えていく（日時の変更、延長など）なら、知らせる形はインターフェースとすべての受け手を開く。Day 1 の「操作が増えるとき」と同じ

### 失敗の扱い（両方の形で同じ）
保存までが確定・取消で、そのあとの処理が失敗しても、確定・取消は取り消さず、失敗を記録して次の処理に進む（上の「境目」のとおり）。どちらの形でも、保存のあとに1つのメソッド（`afterwards`）を通して呼ぶ書き方にできたので、ここには差がない。

### 最後に短く振り返る（Day 3 との対比。コードで確認済み）
清掃を外部の業者に頼むようになると、「業者の返答待ち」「受諾済み」という状態が増える。取消・日時の変更・再手配は、どれも状態で中身が変わるが、違いは「今の依頼をどう止めるか」（返答待ちは取り下げる、受諾済みは取消を連絡する）の一点だった。この決まりを一つのメソッドにまとめれば足り、状態ごとのクラスは要らなかった。状態が増えたことは、状態ごとにまとめる理由にならない。

### 本文にするときの注意
- 今の例では、メール・清掃・受付スタッフへの通知の3つが受け手になっている。さらに「鍵の暗証番号の発行」を足すなら4つ目になり、Day 5 の入口に使える。ただし、確定のメールに暗証番号を載せるなら、発行がメールより先である必要があり、順番に意味が出る。Day 5 では、受け手にせず、確定の処理から直接呼ぶ形にした（Day 5 の「最初にあるもの」を参照）
- 受け手の一覧が `confirm` から見えなくなることは、欠点として本文にも書く
- 本文では、`reservations.save(r)` が、この例では保存の確定まで（失敗したら例外で止まり、戻ってきたら保存できている）を表す、と一言添える。通知を始める境目が伝わるようにするため

## Day 5：Adapter（鍵のメーカーが増える）

### 最初にあるもの
1拠点目では、入室用の暗証番号を、鍵のメーカー A社の部品（メーカーが配っているもので、こちらでは変えられない）で発行している。確定のときに発行し、確定のメールに暗証番号を載せる。取り消されたら、暗証番号を無効にする。

暗証番号の発行は、Day 4 の受け手にはせず、確定の処理から直接呼ぶ。確定のメールに暗証番号を載せるので、発行がメールより先である必要があり、順番に意味があるため（Day 4 の「元の形で十分な条件」のとおり）。

### 変更の依頼
「2拠点目を開く。そこの鍵は B社のものを使う」

A社と B社では、部品の呼び方が違う。

| | A社の部品 | B社の部品 |
|---|---|---|
| 扉の指定 | 文字の ID | 数字の機器番号 |
| 使える時間 | 1970年からの秒数 | `2026-12-12T13:00` の形の文字 |
| 結果 | 暗証番号（4桁）をそのまま返す | 暗証番号（6桁）と、発行の番号を入れた結果を返す |
| 無効にするとき | 扉の ID と、暗証番号そのものを渡す | 発行の番号を渡す |
| 失敗したとき | 例外を投げる | 例外は投げず、結果の中の成否と理由で知らせる |

メーカーの名前と部品の形は、この教材のための架空のもの。

### 変更前の素直な形（予約の処理の中で、メーカーごとに分ける）
```java
class ReservationService {
    void confirm(Reservation r) {
        // …支払い・状態の変更・保存は省略…
        Room room = r.room();
        String pin;
        if (room.site().lockMaker() == LockMaker.ALPHA) {
            try {
                ZoneId zone = room.site().zone();
                pin = alpha.createPin(room.lockDeviceId(),
                        r.slot().start().atZone(zone).toEpochSecond(), r.slot().end().atZone(zone).toEpochSecond());
                r.setKeyRef(pin);                              // A社は、無効にするときに暗証番号そのものが要る
            } catch (AlphaLockException e) {
                throw new KeyException("暗証番号を発行できませんでした", e);
            }
        } else {                                               // ← 2拠点目（B社）で足す
            BetaResult result = beta.issue(new BetaRequest(Integer.parseInt(room.lockDeviceId()),
                    r.slot().start().format(BETA_TIME), r.slot().end().format(BETA_TIME)));
            if (!result.ok()) throw new KeyException("暗証番号を発行できませんでした：" + result.message());
            pin = result.code();
            r.setKeyRef(result.ticketId());                    // B社は、無効にするときに発行の番号が要る
        }
        mailer.sendConfirmed(r, pin);
    }

    void cancel(Reservation r) {
        // …取消料・支払い・状態の変更・保存は省略…
        // 確定と同じように、A社なら deletePin と例外の変換、B社なら revoke と結果の確認（← B社の分を足す）
    }
}
```

予約の確定を読みたいだけなのに、秒数への変換、時刻の書式、例外と結果の扱いを読むことになる。予約に記録する `keyRef` の意味も、メーカーによって違う（暗証番号そのものか、発行の番号か）。

### 変更後の形（予約の側の言葉で呼び方を決め、メーカーの部品をそれに合わせる）
```java
record IssuedKey(String pin, String ref) {}   // ref：無効にするときに要るもの。中身はメーカーの部品だけが知っている

interface RoomKey {                             // 予約の側の言葉で決めた呼び方
    IssuedKey issue(Room room, TimeSlot slot);
    void revoke(Room room, String ref);
}

class BetaKeyKey implements RoomKey {           // B社の部品を、こちらの呼び方に合わせる（← 2拠点目で足す）
    public IssuedKey issue(Room room, TimeSlot slot) {
        BetaResult result = beta.issue(new BetaRequest(Integer.parseInt(room.lockDeviceId()),
                slot.start().format(TIME), slot.end().format(TIME)));
        if (!result.ok()) throw new KeyException("暗証番号を発行できませんでした：" + result.message());
        return new IssuedKey(result.code(), result.ticketId());
    }
    public void revoke(Room room, String ref) {
        BetaResult result = beta.revoke(ref);
        if (!result.ok()) throw new KeyException("暗証番号を無効にできませんでした：" + result.message());
    }
}
// AlphaLockKey も同じ形で、秒数への変換と、例外の変換を持つ

class ReservationService {
    void confirm(Reservation r) {
        // …支払い・状態の変更・保存は省略…
        IssuedKey key = keys.issue(r.room(), r.slot());
        r.setKeyRef(key.ref());
        mailer.sendConfirmed(r, key.pin());
    }
    void cancel(Reservation r) {
        // …取消料・支払い・状態の変更・保存は省略…
        keys.revoke(r.room(), r.keyRef());
    }
}
```

拠点のメーカーから部品を選ぶところ（`keys`）は、Day 1 の `forMethod` と同じ形で、1か所に置く。

### 比べた形は3つ（どれもコードで確認）

| | 予約の処理の中で分ける | 共通のクラス1つにまとめ、中で `switch` | メーカーごとの部品に分ける |
|---|---|---|---|
| 行数 | 40行 | 55行 | 67行 |
| 予約の処理に出てくるメーカーの形 | 秒数、時刻の書式、例外、結果の型が全部出る | 出ない（確定3行、取消1行） | 出ない（確定3行、取消1行） |
| 予約に記録するものの意味 | メーカーで違うことを、予約の処理が知っている | 予約の処理は知らない | 予約の処理は知らない |
| 3社目を足す | 確定と取消の `if` に足す | 共通のクラスの、発行と無効化の2か所に足す | 部品を1つ作り、選ぶところに1行 |
| A社の部品だけを試す | 予約の処理ごと動かす | B社の部品も用意する | A社の部品だけ用意する |

- **この回で一番大きい差は、左の列と、右の2列の間にある。** 呼び方を予約の側の言葉（部屋、時間帯、暗証番号）でそろえ、メーカーの形への変換をその向こうに置くと、予約の処理からメーカーの形が消える。これは、共通のクラス1つにまとめるだけでも得られる
- **右の2列の差は、Day 1 と同じ種類。** メーカーが増えるたびに共通のクラスの2か所を開くか、部品を1つ足すか。試すときに、使わないメーカーの部品まで用意するか
- 3社目を `enum` に足しただけの場合：共通のクラスは、発行（値を返す `switch` 式）ではコンパイルエラーになるが、無効化（値を返さない `switch` 文）は通ってしまう。メーカーごとの部品は、選ぶところ（`switch` 式）でコンパイルエラーになる。Day 3・4 と同じく、書き方で得られる利点

### 元の形で十分な条件
- メーカーが1社のうちは、インターフェースは要らない。ただし1社でも、秒数への変換や例外の変換を、予約の処理の外の小さなクラスに出しておく価値はある（予約の処理が読みやすくなる。2社目が来たときに、そのクラスが最初の部品になる）
- メーカーが2社で、この先増えないなら、共通のクラス1つにまとめる形でも足りる
- 部品の呼び方（発行・無効化）のほうが増えていく（有効な時間の変更、一時的な解錠など）なら、メーカーごとの部品は、インターフェースと全部の部品を開く。Day 1 の「操作が増えるとき」と同じ

### 本文にするときの注意
- 本編の比較は、「予約の処理の中で分ける形」と「メーカーごとの部品に分ける形」の二つにする。共通のクラス1つにまとめる形は、「これでも予約の処理はきれいになる。メーカーごとに分ける理由は Day 1 と同じ」と短く添える
- Strategy（Day 1）と形は同じ（インターフェースと、種類ごとの実装）。違いは目的で、Day 1 は自分たちの処理を種類ごとにまとめ、Day 5 は、こちらで変えられない外の部品を、こちらの呼び方に合わせる。本文でも、形が同じであることを隠さない
- 発行に失敗したときの扱いは未決（確定は保存まで済んでいる。確定はそのままにし、メールの文面を変えてスタッフに知らせる、などが考えられる）。上のコードは、例外を投げるところまで
- 部屋の機器の指定（`lockDeviceId`）を、B社の部品が数字に直している。拠点の設定の持ち方は、本文にするときに決める

## Day 6・7 と Day 5 の発展（未検証。コードでの公平な比較はこれから）
どれも、Day 1〜5 と同じように、素直な形と分けた形を短いコードで比べてから本文にする。下は現時点の見立て。

### Day 6：Decorator
- 変更前の素直な形：メーカーごとの部品の中に記録を書く（メーカーの数だけ書く）か、呼ぶ側に拠点の `if` を書く
- 減る手間（見立て）：呼ぶ側もメーカーごとの部品も開かず、拠点の部品を組み立てる場所で包むだけで済む
- 元の形で十分な条件（見立て）：全拠点で記録するなら部品の中に書けば済む。呼び出しが1か所だけなら、呼ぶ側に書けば済む

### Day 5 の発展：鍵のサービスがない拠点（Null Object。候補）
- 場面：有人受付の拠点には、鍵のサービスがない。素直に書くと「鍵があるか」の `if` が、暗証番号の発行・取消・日時の変更に入る
- 分けた形：Day 5 でそろえた呼び方のまま、「有人受付」の部品を足す。取消と変更は何もしない。発行は、暗証番号の代わりに「受付でお声がけください」のような入室の案内を返す
- Null Object と呼べる範囲：この部品には、何もしなくてよい操作（取消・変更）と、別の振る舞いが要る操作（発行のときの入室の案内）の両方がある。Null Object に当たるのは前者だけで、後者は「有人受付という別の入室方法」の実装。全部を「何もしない部品」に寄せない。本文では、まず入室方法の一つとして足し、何もしない操作について Null Object の名前を紹介する程度にする
- 減る手間（見立て）：呼ぶ側が拠点の種類を調べずに済む
- 元の形で十分な条件（見立て）：鍵を使う操作が1か所だけなら、`if` 1つで済む
- 確かめること：発行の戻り値（暗証番号）を、メールの文面が直接使っていると、何もしない部品では済まない。戻り値を「入室の案内」にそろえられるか

### Day 7：Template Method（候補）
- 場面：月次の処理は、最初は法人への請求書だけ。清掃業者への支払明細などが加わり、どれも「対象を集める → 1件ずつ作って送る → 結果をまとめる」の流れになる。そこへ「1社の宛先の不備で全体が止まった。失敗した相手は飛ばして、最後に一覧で知らせてほしい」という依頼が来る
- 変更前の素直な形：処理ごとに、同じ流れを写して書いてある。依頼のたびに、全部の処理を同じように直す
- 比べる形は2つ。どちらも流れは1か所にあり、同じ依頼（失敗した相手を飛ばして、最後に一覧で知らせる）で比べる
  - (1) 共通の実行処理が流れを持ち、処理ごとの手順（対象を集める・1件処理する・結果をまとめる）を、部品として受け取る形
  - (2) 親クラスが流れを持ち、処理ごとのサブクラスが、同じ3つの手順を埋める形（Template Method）
- 見るところ：今回の依頼では、どちらも直すのは流れの1か所で、変更箇所の数では差が出ないはず。比べるのは、処理ごとの手順をどこに置くか（渡す部品か、サブクラスか）で、読む範囲・試すときに用意するもの・手順どうしが値を受け渡すときの書き方がどう変わるか
- 元の形で十分な条件：比べてから書く。手順が1つしか違わないなら、関数を1つ渡せば足りる、という見立てはある。ただし「違う手順が複数ある」だけでは、(1) でも受け取れるので、Template Method を選ぶ理由にならない
- 発展の候補：親クラスの流れの中で「作るもの（請求書か、支払明細か）」をサブクラスが決める形が、GoF の Factory Method。Day 2 の「予約を組み立てる」とは別物であることを、ここで見せられる
- 弱いところ：予約の本体ではなく、月次の処理で出る。コードで比べて (1) との差が見えなければ、本編には入れない（「Template Method の形と、部品を渡す形は、この場面では同じ手間で済む」と示す短い補足にとどめる手もある）

## 扱うパターン・扱わないパターン（仮決め）

| パターン | 扱い | 理由・場面 |
|---|---|---|
| Strategy | 本編 Day 1 | 支払い方法 |
| 生成の知識を1か所に集める（単純な Factory） | 本編 Day 2 | 予約を組み立てる |
| State | 本編 Day 3 | 問い合わせ対応（保留を足す）。予約・清掃・申込みでは、操作ごとの形で足りた |
| Observer | 本編 Day 4 | 確定後の清掃の手配と受付スタッフへの通知 |
| Adapter | 本編 Day 5 | 2拠点目の鍵のメーカー |
| Decorator | 本編 Day 6 | 一部の拠点だけ、鍵サービスの記録 |
| Null Object | Day 5 の発展（候補） | 鍵のサービスがない拠点。コードで確かめてから入れる |
| Template Method | Day 7（候補） | 月次の処理。コードで確かめ、差が出なければ外す |
| Factory Method | Day 7 の発展（候補） | Day 7 が成り立つ場合だけ。単独の回にはしない |
| 依存を外から渡す（DI） | 独立した回にしない | 業務の依頼ではなく、「試すときに何を用意するか」として各回に出る（Day 1：月次請求だけを試す。Day 3：時間の経過を、時刻を固定して試す。Day 4：確定の処理を、清掃や通知の部品なしで試す）。名前を紹介するなら、処理に使う値を引数で渡す例（Day 3 の今の日時）ではなく、時刻を取得する側が `Clock` を受け取る例で示す（通常の引数との違いが伝わるため）。どの回に置くかは未決。DI コンテナ（Spring）は、Java・SQL・Spring の教材に任せる |
| Builder | この教材では扱わない | 予約は必須の項目が中心で、省略できる項目が少ない。項目が増えても、入力をまとめた型を渡せば足りる |
| Facade | この教材では扱わない | 「いくつかの処理をまとめた窓口」は、層の分け方の話に近い。扱うなら、アーキテクチャの教材（レイヤー構成）で |
| Singleton | この教材では扱わない | 「オブジェクトとメモリ」で、1つしかないことの性質と事故として扱っている |
| 予約の受付チェックを部品の列にする | この教材では扱わない | チェックを1つ足すだけなら `if` 1行で済む。入口ごとに適用するチェックが大きく違う、という依頼が自然には出ない |
| Composite・Command・Iterator・Visitor・ほか | この題材では扱わない | 貸会議室の予約には、自然な依頼が見当たらない。扱うなら別の題材が要る（Composite は組織や部品表のような階層、Command は操作の取り消しややり直し、など）。別の題材で作る予定は、今は決めていない |

受講者向けには、TOP に「この教材で扱うパターンと、扱わないパターン」を短く載せる（扱わない理由も一言ずつ）。GoF の全23個を網羅する教材ではないことを、最初に伝える。

## 決めること（未決）と、決める時期

### 決まったこと
- 確定は、利用者が行う
- 予約が持つのは、予約したときの料金だけ。延長は別の追加料金
（どちらも「受付と確定の境目」に書いた）

### 比較を進めながら決める
1. **言葉とクラス名**：`reserve`（予約の受付）・`confirm`（確定）・`cancel`（取消）・`extend`（延長）と、状態の名前。回をまたいで食い違わないように、比較を作りながらこのメモに足す

### 本文に着手する前に決める
比較のコードには要らない。本編6回の比較がそろうまでに決めればよい。

2. **Day 1 の3つ目の支払い方法**：回数券（取消のときに戻す条件を決める）か、現地払いか
3. **データで済ませる依頼の置き場所**：Day 1 の前の導入にするか、各回の中に置くか
4. **教材の形**：コードを読んで比べるだけにするか（1回30分ほど）、手元で動かす演習とテストを付けるか。CI で確かめる範囲もこれで決まる
5. **今の `code_design/` の扱い**：公開停止中の本文と旧版を、置き換えるか、参考として残すか。関係する issue・PR（#239、#250、#252、#253 など）をどう閉じるか

## 検討して外した題材（経緯）
- 送料の `switch`（通販）：1行で直せるので、Strategy にするとクラスと読む場所が増えるだけに見える。`forMethod` が最初から部品を作っているので、Factory の回が引数の比較で終わる
- 取引先ごとの注文ファイルの取り込み：取引先ごとのクラス（Template Method）で足りる。「読み方は B 社、品番は C 社」のような組み合わせの会社は作り話になり、あっても D 社用のクラスを用意すれば済む
- 一覧の出力形式（CSV・Excel・PDF）：共通の `DownloadService` に `switch` を1つ置けば、形式を足しても画面は開かない。形式ごとの設定が育ったあとに減るのは「読む範囲」と「作るときに渡すもの」だけで、`switch` を残したまま形式ごとのクラスに分けても同じ利点が得られる。操作が「書き出す」の1つしかないので、Strategy の題材としては弱い
- 経費精算（第二候補）：Template Method と State は自然だが、Observer の受け手が少なく、Adapter は会計ソフトの乗り換えが来るまで出ない

## 次にやること

### 進め方（本文に着手するのは、本編6回の比較がそろってから）
- 比較の段階：1回ごとに、素直な形と分けた形の短いコードを作って比べる。差が見えたら、このメモの「状況」とその回の節を直す。差が見えなければ、題材を変えるか、その回を外す。この段階では、`code_design/` の本文には手を付けない
- 本文の段階：本編6回（Day 1〜6）の比較がそろい、「本文に着手する前に決める」の2〜5が決まってから、本文に着手する。回をまたぐ前提（受付と確定の境目、言葉とクラス名）が、あとの回の比較で変わることがあるため、差が見えた回から順に本文にすることはしない
- 本文は、Day 1 を先に仕上げ、受講者の目線で読んでから、残りの回に展開する
- 候補（Day 5 の発展・Day 7）の比較は、本編6回のあとに行う。本文の着手は、候補の結果を待たない。候補は、入れると決まってから本文にする

### 順番
1. Day 6（Decorator）を比べる
2. 「本文に着手する前に決める」の2〜5を決める
3. `code_design/` の本文（Day 1 から）と、地図（`curriculum-map.md`）の「各教材の範囲」を作り直す（別の issue で行う）
4. Day 5 の発展（Null Object）と Day 7（Template Method）を同じやり方で比べ、入れるか外すかを決める（1 のあとなら、2・3 と並行でよい）
