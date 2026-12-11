# コードの設計とデザインパターン カリキュラム 設計メモ（題材から作り直し）

最終更新: 2026-12-11（題材を「貸会議室の予約システム」に仮決め。6回の順番を仮決め。Day 1・Day 2 はコードで比較を確かめた。Day 3〜6 は未検証。レビューを受けて、受付と確定の境目と、Day 2 の比較相手を明記）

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

## 全回の順番（仮決め・6回）

| 回 | 題材 | 受講者が考えること | 状況 |
|---|---|---|---|
| Day 1 Strategy | 月次請求にカードを追加し、さらに回数券を検討する | 確定・取消・延長に散らばる処理を、支払い方法ごとにまとめると何が変わるか | コードで確認済み |
| Day 2 予約を組み立てる | Web 予約に加え、定期予約を受け付ける | 料金・取消期限・初期状態の決め方を共有しながら、空き枠の判断やメールの送り方を入口ごとに保てるか | コードで確認済み |
| Day 3 State | 仮予約の失効と、確定後の変更・取消を扱う | 操作のたびに状態を調べる形と、状態ごとにできる操作をまとめる形を比べる | 未検証 |
| Day 4 Observer | 予約の確定後に、清掃の手配と受付スタッフへの通知が加わる | 確定処理から直接呼ぶ形と、確定を知らせて各処理が受け取る形を比べる | 未検証 |
| Day 5 Adapter | 2拠点目で別メーカーの鍵を使う | 暗証番号の発行・取消の呼び方をどこでそろえるか | 未検証 |
| Day 6 Decorator | 一部の拠点でだけ、鍵サービスの所要時間と失敗を記録する | Day 5 でそろえた呼び方のまま、記録を追加できるか | 未検証 |

回どうしのつながり：
- Day 2 の最後の比較は「仮予約の自動失効（予約に失効日時を持たせる）」で行う。これが Day 3 の入口になる
- Day 6 は Day 5 でそろえた呼び方が前提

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

## Day 3〜6（未検証。コードでの公平な比較はこれから）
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

## 追加の候補（未検証。場面が自然かをコードで確かめてから日程に入れる）

| 候補 | 同じシステムでの場面 | 見立て |
|---|---|---|
| Null Object | 鍵のサービスがない拠点（有人受付）。「鍵があるか」の `if` が発行・取消・変更に散らばる → 何もしない部品を渡す | 自然。小さいので、Day 5 か Day 6 の発展、または短い1回 |
| Template Method | 月次の処理が3本に増える（請求書、利用実績、清掃業者への支払明細）。全部に「失敗した取引先は飛ばして最後に一覧」を入れる | 自然だが、予約の本体ではなく月次の処理で出る。保留（必要になる場面が見つかってから配置） |
| 依存を外から渡す（DI） | 失効や取消料を、日付を変えて確かめたい。鍵やカードの API を呼ばずに試したい | 業務の依頼ではなく、開発側の「確かめられない」から出る。独立した回にするか、Day 3 の中で扱うかは未決 |
| 予約の受付チェックを部品の列にする | 休業日、最低利用時間、何か月先まで、などのチェックが増え、入口ごとに適用するものが違う | 1つ足すだけなら `if` 1行で済む。入口ごとの違いが増えたときだけ成り立つ。弱い |
| Factory Method・Builder・Facade | ― | 保留。同じシステムで必要になる場面が見つかってから配置を決める |
| Composite・Command・ほか | ― | 今のところ、自然な依頼が見当たらない。足さない |

## 検討して外した題材（経緯）
- 送料の `switch`（通販）：1行で直せるので、Strategy にするとクラスと読む場所が増えるだけに見える。`forMethod` が最初から部品を作っているので、Factory の回が引数の比較で終わる
- 取引先ごとの注文ファイルの取り込み：取引先ごとのクラス（Template Method）で足りる。「読み方は B 社、品番は C 社」のような組み合わせの会社は作り話になり、あっても D 社用のクラスを用意すれば済む
- 一覧の出力形式（CSV・Excel・PDF）：共通の `DownloadService` に `switch` を1つ置けば、形式を足しても画面は開かない。形式ごとの設定が育ったあとに減るのは「読む範囲」と「作るときに渡すもの」だけで、`switch` を残したまま形式ごとのクラスに分けても同じ利点が得られる。操作が「書き出す」の1つしかないので、Strategy の題材としては弱い
- 経費精算（第二候補）：Template Method と State は自然だが、Observer の受け手が少なく、Adapter は会計ソフトの乗り換えが来るまで出ない

## 次にやること
1. Day 3（State）を、素直な形と分けた形の短いコードで比べる。以降 Day 4〜6 も同じ
2. 追加の候補のうち、Null Object と Template Method を同じやり方で確かめ、日程に入れるか決める
3. 未決を決める：データで済ませる依頼の置き場所、DI の置き場所、回数券の取消時に戻す条件、予約が持つ金額の意味（延長分を含むか）
4. 6回の比較がそろってから、`code_design/` の本文と、地図（`curriculum-map.md`）の「各教材の範囲」を作り直す（別の issue で行う）
