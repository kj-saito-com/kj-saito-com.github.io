# コードの設計とデザインパターン カリキュラム 設計メモ（題材から作り直し）

最終更新: 2026-12-11（題材を「貸会議室の予約システム」に仮決め。6回の順番を仮決め。Day 1・Day 2 はコードで比較を確かめた。Day 3〜6 は未検証。レビューを受けて、受付と確定の境目と、Day 2 の比較相手を明記。追加の候補を検討し、扱う・扱わないを仮決め）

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
選んだ理由：同じシステムの別々の箇所に、自然に変更が来る（支払い方法が増える → Strategy、予約の入口が増える → 組み立て、変更や失効が増える → State、確定後に清掃や受付スタッフが関わる → Observer、拠点が増えて鍵のメーカーが変わる → Adapter）。料金表やキャンセル料のように、データの変更で済ませる依頼もある。

### 最初に動いている範囲（案）
- Web から部屋と日時を選んで予約する。料金は時間単価 × 時間
- 予約を受け付けたら、予約受付のメールを送る（確定の知らせとは別）。スタッフは予約一覧の画面を見る
- 支払いは、法人への月次請求だけ（月末に請求書を送る）
- 確定・取消・延長の操作がある（Day 1 のコードがこの3つを前提にするため、最初の範囲に含める。状態による可否は Day 3 で扱う）

### 受付と確定の境目（仮決め。全回でそろえる）
このメモでは、「予約の受付」は予約を受け付ける操作、「受付スタッフ」は拠点の受付にいる人を指す。

予約の受付（`reserve`）は、枠を押さえて仮予約（`TENTATIVE`）を作り、予約受付のメールを送るところまで。確定（`confirm`）は、利用者が失効の日時までに行う別の操作で、ここで支払いの処理が走り、予約が確定（`CONFIRMED`）になる。

- Day 1：支払いの処理（`onConfirm`）が走るのは、確定の操作のとき。受付のときには走らない。支払い方法は、受付のときに選んで予約に記録する
- Day 2：組み立てるのは仮予約。入口ごとに送るメールは予約受付のメール（`sendReceipt`）で、確定の知らせではない
- Day 3：確定されないまま失効の日時を過ぎた仮予約は、失効する
- Day 4：清掃の手配と受付スタッフへの通知のきっかけは、確定の操作。仮予約の受付では動かない
- 確定の操作を利用者が行う、という点は仮決め。スタッフの承認で確定する形にするなら、ここを直す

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
| Day 3 State | 仮予約の失効と、確定後の変更・取消を扱う | 操作のたびに状態を調べる形と、状態ごとにできる操作をまとめる形を比べる | 未検証 |
| Day 4 Observer | 予約の確定後に、清掃の手配と受付スタッフへの通知が加わる | 確定処理から直接呼ぶ形と、確定を知らせて各処理が受け取る形を比べる | 未検証 |
| Day 5 Adapter | 2拠点目で別メーカーの鍵を使う | 暗証番号の発行・取消の呼び方をどこでそろえるか | 未検証 |
| Day 6 Decorator | 一部の拠点でだけ、鍵サービスの所要時間と失敗を記録する | Day 5 でそろえた呼び方のまま、記録を追加できるか | 未検証 |
| Day 7 Template Method（候補） | 月次の処理が、請求書に加えて清掃業者への支払明細などに増える。全部に「失敗した相手は飛ばして、最後に一覧で知らせる」を入れる | 同じ流れを処理ごとに写す形、共通のメソッドに処理を渡す形、親クラスが流れを持つ形を比べる | 未検証。差が出なければ外す |

回どうしのつながり：
- Day 2 の最後の比較は「仮予約の自動失効（予約に失効日時を持たせる）」で行う。これが Day 3 の入口になる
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
- 延長後に取り消した場合の返金額は、両案でそろえる。今の抜粋では、延長分が `r.price()` に含まれるかが読み手に分からない。本文化のときに、予約が持つ金額の意味（延長分を含む合計か、当初の料金か）を決めて明記する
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

## Day 3〜7（未検証。コードでの公平な比較はこれから）
どの回も、Day 1・2 と同じように、素直な形と分けた形を短いコードで比べてから本文にする。下は現時点の見立て。

### Day 3：State
- 変更前の素直な形：予約に状態の列を持ち、変更・取消・延長・失効の各操作が `if` で状態を調べる
- 減る手間（見立て）：「仮予約では何ができるか」を一つのクラスで読める。状態を足すとき（無断キャンセルなど）、各操作を開かずに済む
- 元の形で十分な条件（見立て）：状態で変わるのが「できる・できない」だけなら、状態と操作の表（データ）で済む。State が要るのは、状態ごとに処理の中身が違うとき（仮予約の取消は枠を空けるだけ、確定後の取消は取消料と支払いの処理がある、など）
- 確かめること：操作が増える依頼では、Day 1 と同じく手間が逆になるはず。失効の判定を日付を変えて確かめる方法（時計を外から渡す）をここで扱うか

### Day 4：Observer
- 変更前の素直な形：確定の処理が、確定のメール・清掃の手配・受付スタッフへの通知を順に呼ぶ
- 減る手間（見立て）：受け手を足すとき、確定の処理を開かない。確定の処理を試すときに、清掃や通知の部品が要らない
- 元の形で十分な条件（見立て）：受け手が1〜2個のうちは、順に呼ぶほうが読める。失敗したら確定を取り消すべき処理（支払いなど）は、受け手にせず直接呼ぶ
- 確かめること：鍵の暗証番号の発行を受け手にするか、直接呼ぶか。キャンセル時の取り消し（清掃の手配の取り消しなど）をどう対にするか

### Day 5：Adapter
- 変更前の素直な形：1拠点目はメーカーの API を直接呼ぶ。2拠点目で、メーカーの `if` が発行・取消（と日時の変更）に入る
- 減る手間（見立て）：予約の側が、メーカーごとの API の形（日時の形式、桁数、エラーの返し方）を知らずに済む。3社目は部品を1つ足す
- 元の形で十分な条件（見立て）：メーカーが1社のうちは、直接呼べば済む

### Day 6：Decorator
- 変更前の素直な形：メーカーごとの部品の中に記録を書く（メーカーの数だけ書く）か、呼ぶ側に拠点の `if` を書く
- 減る手間（見立て）：呼ぶ側もメーカーごとの部品も開かず、拠点の部品を組み立てる場所で包むだけで済む
- 元の形で十分な条件（見立て）：全拠点で記録するなら部品の中に書けば済む。呼び出しが1か所だけなら、呼ぶ側に書けば済む

### Day 5 の発展：鍵のサービスがない拠点（Null Object。候補）
- 場面：有人受付の拠点には、鍵のサービスがない。素直に書くと「鍵があるか」の `if` が、暗証番号の発行・取消・日時の変更に入る
- 分けた形：Day 5 でそろえた呼び方のまま、「有人受付」の部品を足す。取消と変更は何もしない。発行は、暗証番号の代わりに「受付でお声がけください」のような入室の案内を返す
- 減る手間（見立て）：呼ぶ側が拠点の種類を調べずに済む
- 元の形で十分な条件（見立て）：鍵を使う操作が1か所だけなら、`if` 1つで済む
- 確かめること：発行の戻り値（暗証番号）を、メールの文面が直接使っていると、何もしない部品では済まない。戻り値を「入室の案内」にそろえられるか

### Day 7：Template Method（候補）
- 場面：月次の処理は、最初は法人への請求書だけ。清掃業者への支払明細などが加わり、どれも「対象を集める → 1件ずつ作って送る → 記録する」の流れになる。そこへ「1社の宛先の不備で全体が止まった。失敗した相手は飛ばして、最後に一覧で知らせてほしい」という依頼が来る
- 変更前の素直な形：処理ごとに、同じ流れを写して書いてある。依頼のたびに、全部の処理を同じように直す
- 比べる形は2つ：(1) 共通のメソッドに「1件ぶんの処理」を渡す形、(2) 親クラスが流れを持ち、処理ごとのサブクラスが手順を埋める形（Template Method）
- 元の形で十分な条件（見立て）：処理ごとに違うのが「1件ぶんの処理」だけなら、(1) で足りる。Template Method が合うのは、対象の集め方・1件ぶんの処理・結果のまとめ方のように、いくつかの手順がまとまって処理ごとに違うとき
- 発展の候補：親クラスの流れの中で「作るもの（請求書か、支払明細か）」をサブクラスが決める形が、GoF の Factory Method。Day 2 の「予約を組み立てる」とは別物であることを、ここで見せられる
- 弱いところ：予約の本体ではなく、月次の処理で出る。コードで比べて (1) との差が見えなければ、本編には入れない

## 扱うパターン・扱わないパターン（仮決め）

| パターン | 扱い | 理由・場面 |
|---|---|---|
| Strategy | 本編 Day 1 | 支払い方法 |
| 生成の知識を1か所に集める（単純な Factory） | 本編 Day 2 | 予約を組み立てる |
| State | 本編 Day 3 | 仮予約の失効、確定後の変更・取消 |
| Observer | 本編 Day 4 | 確定後の清掃の手配と受付スタッフへの通知 |
| Adapter | 本編 Day 5 | 2拠点目の鍵のメーカー |
| Decorator | 本編 Day 6 | 一部の拠点だけ、鍵サービスの記録 |
| Null Object | Day 5 の発展（候補） | 鍵のサービスがない拠点。コードで確かめてから入れる |
| Template Method | Day 7（候補） | 月次の処理。コードで確かめ、差が出なければ外す |
| Factory Method | Day 7 の発展（候補） | Day 7 が成り立つ場合だけ。単独の回にはしない |
| 依存を外から渡す（DI） | 独立した回にしない | 業務の依頼ではなく、「試すときに何を用意するか」として各回に出る（Day 1：月次請求だけを試す。Day 3：失効を、日付を変えて確かめるために時計を渡す。Day 4：確定の処理を、清掃や通知の部品なしで試す）。名前は Day 3 で紹介する。DI コンテナ（Spring）は、Java・SQL・Spring の教材に任せる |
| Builder | この教材では扱わない | 予約は必須の項目が中心で、省略できる項目が少ない。項目が増えても、入力をまとめた型を渡せば足りる |
| Facade | この教材では扱わない | 「いくつかの処理をまとめた窓口」は、層の分け方の話に近い。扱うなら、アーキテクチャの教材（レイヤー構成）で |
| Singleton | この教材では扱わない | 「オブジェクトとメモリ」で、1つしかないことの性質と事故として扱っている |
| 予約の受付チェックを部品の列にする | この教材では扱わない | チェックを1つ足すだけなら `if` 1行で済む。入口ごとに適用するチェックが大きく違う、という依頼が自然には出ない |
| Composite・Command・Iterator・Visitor・ほか | この題材では扱わない | 貸会議室の予約には、自然な依頼が見当たらない。扱うなら別の題材が要る（Composite は組織や部品表のような階層、Command は操作の取り消しややり直し、など）。別の題材で作る予定は、今は決めていない |

受講者向けには、TOP に「この教材で扱うパターンと、扱わないパターン」を短く載せる（扱わない理由も一言ずつ）。GoF の全23個を網羅する教材ではないことを、最初に伝える。

## CLI で進める前に決めること（未決）
1. **確定を誰が行うか**：利用者の操作か、スタッフの承認か（今は利用者の操作で仮決め）。Day 1・3・4 の意味が変わる
2. **予約が持つ金額の意味**：延長分を含む合計か、当初の料金か（Day 1 の返金額が決まる）
3. **Day 1 の3つ目の支払い方法**：回数券（取消のときに戻す条件を決める）か、現地払いか
4. **データで済ませる依頼の置き場所**：Day 1 の前の導入にするか、各回の中に置くか
5. **教材の形**：コードを読んで比べるだけにするか（1回30分ほど）、手元で動かす演習とテストを付けるか。CI で確かめる範囲もこれで決まる
6. **今の `code_design/` の扱い**：公開停止中の本文と旧版を、置き換えるか、参考として残すか。関係する issue・PR（#239、#250、#252、#253 など）をどう閉じるか
7. **言葉とクラス名の一覧**：`reserve`（受付）・`confirm`（確定）・`cancel`（取消）・`extend`（延長）、状態の名前など。回をまたいで食い違わないように、Day 3 の比較を作るときにこのメモへ足す

## 検討して外した題材（経緯）
- 送料の `switch`（通販）：1行で直せるので、Strategy にするとクラスと読む場所が増えるだけに見える。`forMethod` が最初から部品を作っているので、Factory の回が引数の比較で終わる
- 取引先ごとの注文ファイルの取り込み：取引先ごとのクラス（Template Method）で足りる。「読み方は B 社、品番は C 社」のような組み合わせの会社は作り話になり、あっても D 社用のクラスを用意すれば済む
- 一覧の出力形式（CSV・Excel・PDF）：共通の `DownloadService` に `switch` を1つ置けば、形式を足しても画面は開かない。形式ごとの設定が育ったあとに減るのは「読む範囲」と「作るときに渡すもの」だけで、`switch` を残したまま形式ごとのクラスに分けても同じ利点が得られる。操作が「書き出す」の1つしかないので、Strategy の題材としては弱い
- 経費精算（第二候補）：Template Method と State は自然だが、Observer の受け手が少なく、Adapter は会計ソフトの乗り換えが来るまで出ない

## 次にやること
進め方：1回ごとに、(1) 素直な形と分けた形の短いコードを作って比べる → (2) 差が見えたら、このメモの「状況」と各回の節を直す → (3) 本文にする。(1) で差が見えなければ、題材を変えるか、その回を外す。

1. 「CLI で進める前に決めること」の 1〜6 を決める
2. Day 3（State）を比べる。以降 Day 4〜6 も同じ
3. Day 5 の発展（Null Object）と Day 7（Template Method）を同じやり方で確かめ、入れるか外すかを決める
4. 6回（か7回）の比較がそろってから、`code_design/` の本文と、地図（`curriculum-map.md`）の「各教材の範囲」を作り直す（別の issue で行う）
