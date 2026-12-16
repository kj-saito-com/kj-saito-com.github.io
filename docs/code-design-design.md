# コードの設計とデザインパターン カリキュラム 設計メモ（題材から作り直し）

最終更新: 2026-12-17（Day 4 の本文を作り、次の依頼（共有カレンダー）・2つの問い・取消料の受け取り方を決めた。候補（Day 5 の発展・Day 7・Facade）は未検証）

`code_design/` には、このメモに沿って作った TOP と Day 1（[Issue #274](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/274)）、Day 2（[Issue #276](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/276)）、Day 3（[Issue #287](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/287)）、Day 4（[Issue #293](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/293)）がある。Day 5・6 の本文は、まだない。公開は停止のまま。旧版（備品申請の Day 1〜6・最終課題、送料の Strategy・Factory の試作）は消した（git の履歴には残る）。旧版の全体設計は [Issue #239](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/239)。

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
コードの形を変えずに、表や SQL を直せば済む依頼。パターンの回だけを並べると「変更が来たら、クラスに分ける」と受け取られかねないので、分けずに済ませた例も見せる。

置き場所は、各回の中（決定）。Day 1 の前に、導入としてまとめては置かない。その回のコードがすでに使っているものに合わせて割り当て、「これはデータで済んだ。これは済まなかった」を、同じ回の中で比べられるようにする。

| 回 | 置く例 | その回とのつながり |
|---|---|---|
| Day 1 | 取消料の料率を変える（3日前まで無料、以降は料率）→ 部屋ごとの料率の表 | Day 1 のコードは、取消料を受け取って使う。「料率の変更は、表を直すだけ。支払い方法の追加は、表では済まない」と並べる |
| Day 2 | 部屋の時間単価を変える（例：会議室Aの時間単価を、3,000 円から 3,300 円にする）→ 料金表 | 予約を組み立てるコードが、料金表から料金を引いている。「金額の変更は、料金表を直すだけ。予約の組み立ては、そのまま」。半日パックの金額を変える例はやめた。半日パックは、最初に動いている範囲（料金は時間単価 × 時間）になく、例のために機能を足すことになるため |
| Day 3 | 一覧の並べ替え（「保留中の問い合わせは、一覧の下に出したい」）→ SQL | 問い合わせの一覧の話にする。並べ替えで済み、状態ごとのクラスには関わらない |
| Day 4〜6 | 新しくは足さない | どの回にも、分けずに済んだ例がすでにある。Day 4：清掃の手配は、止め方を一つのメソッドにまとめれば足りた。Day 5：返すものがほとんど同じなら、合わせるクラスは素通しになる。Day 6：鍵サービスの計測は、共通の通り道に書けば足りた |

- Day 1 だけは、最初の依頼より前に取消料が出てくる。そこで、例を回の最後ではなく、冒頭の「最初にあるもの」の説明の中に置く。取消料の決まりを一文で紹介し、「この数字を変えるのは、表の変更で済む」と添える
- Day 2・Day 3 は、その回の比較のあとに、短く置く

## 全回の順番（仮決め・本編6回＋候補1回）

| 回 | 題材 | 受講者が考えること | 状況 |
|---|---|---|---|
| Day 1 Strategy | 月次請求にカードを追加し、さらに前払い（先に入金した残高から払う）を足す | 確定・取消・延長に散らばる処理を、支払い方法ごとにまとめると何が変わるか | コードで確認済み |
| Day 2 予約を組み立てる | Web 予約に加え、定期予約を受け付ける | 料金・取消期限・初期状態の決め方を共有しながら、空き枠の判断やメールの送り方を入口ごとに保てるか。次の依頼（仮予約に失効の日時を持たせる）で、どこを開くか | 本文を作成済み |
| Day 3 State | 問い合わせ対応で、「社内で確認している間は保留にしたい」という依頼が来る | 入力ごとのメソッドで状態を調べる形と、状態ごとに動作をまとめる形を比べる。保留中に何が起きるかを、どこで読むか | 本文を作成済み |
| Day 4 Observer | 予約の確定後に、清掃の手配と受付スタッフへの通知が加わる。取り消されたら、それも取り消す | 確定・取消の処理から順に呼ぶ形と、確定・取消を知らせて受け手がそれぞれ動く形を比べる。次の依頼（共有カレンダーに載せる）で、どこを開くか。順番や受け渡しがある処理（暗証番号の発行とメール）では、どうなるか | 本文を作成済み |
| Day 5 Adapter | 2号店で、ビル指定の B社製の鍵を使う。確定メールで暗証番号を案内し、キャンセルされたら使えなくする | 外部の部品が返したもの（お客さんに渡す暗証番号、取消に要る発行の番号、失敗の知らせ方）を、予約のどこまで持ち込むか | コードで確認済み |
| Day 6 Decorator | 形は Java の入出力で読み、HTTP の Interceptor で現場での出会い方を知る。最後に、「鍵は発行されたのに、予約の側には失敗に見える」障害を再現するテストで判断する | 前後に処理を足すとき、どこに書くか。元の部品と同じ呼び方を保って、使う場所ごとに、振る舞いを足したり外したりしたいか | コードで確認済み。依頼から比べる回ではなく、読む・出会う・判断する回 |
| Day 7 Template Method（候補） | 月次の処理が、請求書に加えて清掃業者への支払明細などに増える。全部に「失敗した相手は飛ばして、最後に一覧で知らせる」を入れる | 共通の流れに、処理ごとの手順（対象を集める・1件処理する・結果をまとめる）を渡す形と、親クラスが流れを持ち、サブクラスが手順を埋める形を、同じ依頼で比べる | 未検証。差が出なければ外す |

回どうしのつながり：
- Day 2 の最後の比較は「仮予約に、失効の日時を持たせる」で行う。Day 2 では、失効の日時を予約に持たせるところまで（組み立てる場所が、写す形は2か所、組み立てを出す形は1か所）。期限切れになった仮予約を失効させる処理は、本編では扱わない
- Day 4 の最後で、清掃の手配を例に、Day 3 を短く振り返る（状態が増えても、止め方を一つにまとめれば足りた）
- Day 6 の最後の判断問題は、Day 5 でそろえた呼び方（`RoomKey`）が前提。入出力の例は、Day 1 の月次請求の CSV を使う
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

class ReservationService {
    private final Map<PaymentMethod, Payment> payments;   // 支払い方法と部品の対応

    void cancel(Reservation r, int cancelFee) {
        requireStatus(r, ReservationStatus.CONFIRMED);
        payments.get(r.paymentMethod()).onCancel(r, cancelFee);   // 予約に記録した支払い方法で選ぶ
        r.setStatus(ReservationStatus.CANCELLED);                 // 支払いの処理が成功してから、予約を変える
    }
    // confirm（確定）と extend（延長）も同じ順番
}

// 組み立てる場所（AppSetup）
new ReservationService(Map.of(
        PaymentMethod.MONTHLY_BILLING, new MonthlyBilling(billing),
        PaymentMethod.CARD, new CardPayment(cards)));
```

そろえること：取消や延長でも、その予約で選んだ支払い方法を使う。予約に支払い方法を記録し、操作のときに対応する部品を選ぶ。支払い方法と部品の対応は、組み立てる場所に一度だけ書く。支払い基盤の全体は説明しない。

`Map` から選ぶ形にした理由（決定）：はじめは、`Payments` というクラスの `forMethod`（`switch` 式）で部品を選んでいたが、やめた。選ぶためだけのクラスは Strategy の役ではなく、浮いて見える。現場では、`Map` や、フレームワークが部品を集める形が多い。

### 変更後に減る手間（コードで確認済み）

| 読みたいこと・やりたいこと | `switch` の形 | まとめる形 |
|---|---|---|
| カードの予約は、確定・取消・延長でどう扱われるか | 3つのメソッドから `case CARD` を拾う | `CardPayment` を読めば一通り分かる |
| 月次請求だけを試したい | カード会社の API も持つ共通クラスを組み立てる | `MonthlyBilling` と、請求に必要な部品だけを用意する |

支払い方法を一つ足すときの比較は、次の「3つ目の支払い方法」で行う。

### 3つ目の支払い方法：前払い（円建ての残高。決定）
依頼：「よく使うお客さん向けに、先にまとめて入金してもらい、そこから払える前払いを始めたい」

| 操作 | 前払いですること |
|---|---|
| 確定 | 残高から、予約の料金を引く |
| 取消 | 「予約の料金 − 取消料」を、残高に戻す（カードの返金と同じ式） |
| 延長 | 残高から、追加料金を引く |

- 業務のルールは一つだけ：**残高が足りなければ、確定も延長も成立せず、残高も変わらない**。このルールは、残高の台帳（`PrepaidLedger` の `withdraw`。足りなければ、何も変えずに、専用の例外 `InsufficientBalanceException` を投げる）に置く。専用にしたのは、「この操作ができる状態ではない」（`IllegalStateException`）と区別するため。どちらの形でも同じ台帳を使うので、形による差はない
- 単位は円。確定・取消・延長の引数は、月次請求・カードのときのまま使える
- 選んだ理由：3つの操作すべてに中身のある処理があり、既存の引数を変えない。引く・戻す・引くの流れがカードと似ているので、「分岐を3か所に足す」と「クラスを一つ足す」の違いだけを比べられる
- 採らなかった案：回数券（時間や枚数で払う）は、取消料が円なので戻す条件を決める必要があり、延長では時間も渡すので引数が増える。現地払いは、確定のときにすることが薄く、空のメソッドが並ぶ

```java
// switch の形：PaymentService に足す
case PREPAID -> prepaid.withdraw(r.customer(), r.price());                   // onConfirm
case PREPAID -> prepaid.deposit(r.customer(), r.price() - cancelFee);        // onCancel
case PREPAID -> prepaid.withdraw(r.customer(), extraPrice);                  // onExtend

// まとめる形：クラスを一つ足す
class PrepaidPayment implements Payment {
    private final PrepaidLedger prepaid;
    public void onConfirm(Reservation r) { prepaid.withdraw(r.customer(), r.price()); }
    public void onCancel(Reservation r, int cancelFee) { prepaid.deposit(r.customer(), r.price() - cancelFee); }
    public void onExtend(Reservation r, int extraPrice) { prepaid.withdraw(r.customer(), extraPrice); }
}
```

前払いを足すときに開く場所（変更前と変更後のコードを両方書き、差分で数えた）：

| | `switch` の形 | まとめる形 |
|---|---|---|
| 両方の形で要る変更 | 支払い方法の列挙値に `PREPAID` を足す（1行）。残高の台帳（`PrepaidLedger`）と、残高不足の例外（`InsufficientBalanceException`）を作る。組み立てる場所（`AppSetup`）で、台帳を渡す | 同じ |
| 支払いの処理 | `PaymentService` の6か所：フィールド、コンストラクタ（引数と代入）、確定・取消・延長の各分岐 | `PrepaidPayment` を新しく作る（10行）。3つの操作を、この1クラスに書く |
| 登録 | ―（分岐がそのまま登録になっている） | `AppSetup` の1行（`PaymentMethod.PREPAID, new PrepaidPayment(prepaid)`） |
| 月次請求・カードのコード | 同じメソッドの中に足すので、3つのメソッドを開く | 開かない（`MonthlyBilling`・`CardPayment` は変わらない） |
| 前払いの処理を読む場所 | 3つのメソッドの `case PREPAID` | `PrepaidPayment` の1か所 |

- 差は、そのまま書く。どちらの形でも要る変更を、先に出す
- まとめる形で登録の1行を忘れると、その支払い方法の予約を確定したところで例外（`NullPointerException`）になる。予約は仮予約のままで、残高も変わらない（CI で確かめる）。本文では、問い1の解答例に一文で書く

実行して確かめたこと：

両方の形の結果が一致するだけでは、足りない。どちらも同じ台帳を使い、同じ式を書くので、共通の誤りがあっても結果は一致する（取消料を引かずに戻す誤りを両方の形に入れたところ、一致の確認は通り、下の期待値の確認で検出できた）。そこで、仕様から決めた数字でも確かめる。

| 場面 | 期待する結果（両方の形で確かめた） |
|---|---|
| 残高 10,000 円。6,000 円の予約を確定し、取消料 1,000 円で取り消す | 確定のあとの残高は 4,000 円。取消のあとの残高は 9,000 円。予約は取消 |
| 残高 10,000 円。6,000 円の予約を確定し、2,000 円の延長をする（終了を 12:00 から 13:00 へ） | 残高は 2,000 円。追加料金 2,000 円が1件。終了は 13:00 |
| 残高 5,000 円で、6,000 円の予約を確定する | 成立しない。予約は仮予約のまま。残高は 5,000 円のまま |
| 残高 1,000 円（5,000 円から 4,000 円の予約を確定したあと）で、2,000 円の延長をする | 成立しない。残高は 1,000 円のまま。追加料金は記録されない。**終了は 12:00 のまま**。予約は確定のまま |

- 「成立しない」まで確かめるために、残高と追加料金に加えて、予約の状態と終了時刻も見る
- 呼び出し側は、両方の形で同じ。支払いの処理を先に呼び、成功してから、予約の状態・追加料金・終了時刻を変える。この順番が、残高不足のときに何も変わらないことを支えている
- あわせて、月次請求・カード・前払いのそれぞれで「確定して取り消す」「確定して延長する」を行い、支払いの処理の結果（請求の明細・カード会社への呼び出し・残高の出し入れ）と予約の状態が、両方の形で一致することも確かめた

### 本文には入れなかったこと：現地払いと、書き忘れの検出
Day 1 の問い（どこを開くか、どちらの形を選ぶか）と別の話で、Java の文法の説明になるので、本文には入れない。

- 現地払い：当日に受付スタッフに払う方法。確定のときには、支払いの処理をしない
- 支払い方法を列挙値に足して、処理や登録を書き忘れたときの結果（どれも確かめた）

| 書き方 | 書き忘れたとき |
|---|---|
| `switch` 文（今回の `PaymentService`） | コンパイルは通り、確定しても何も起きない |
| `Map`（今回のまとめる形） | 確定のところで例外になる |
| `Map` に、全部の支払い方法がそろっているかの確認を、起動時に足す | 起動で止まる |
| `switch` 式 | コンパイルエラーになる |

- 書き忘れを検出できるかは、パターンではなく、コードの書き方で決まる

### 元の形で十分な条件・判断が逆になる変更
- Day 1 の最後に、「支払い方法が増えるとき」と「全方式に新しい操作が増えるとき」で、直しやすさが逆になる比較を残す。新しい操作の実装は両方の形で必要だが、`switch` の形はメソッドを1つ足すだけで、Strategy の形はインターフェースと各実装を編集する
- 前者の比較に、前払いを使う
- 支払い方法が増えず、操作のほうが増えていく見込みなら、`switch` の形で十分

### 受講者への問い（Day 1 の演習。決定）
本文では、同じ仕様の `switch` の形とまとめる形を見せて、次の2問を解いてもらう。読むだけでも、変更箇所を自分で指して、理由を言うところまでが演習。解答例は折りたたみに置く。

1. 支払い方法を一つ増やすとき、どのファイルを開いて、どこを直すか
2. 全方式に共通の操作を一つ増やすとき、どこを直すか。自分ならどちらの形を選ぶか
   - 操作の例は「予約の日時を変更して料金が変わったときの、差額の精算」。名前を挙げるだけにし、精算のルールとコードは書かない。解答例は、どこを開くかという構造の話にとどめる

見たいのは、Strategy を書けるかではなく、変更の依頼を読んで、二つの形でどこを開くかを説明できるか。

### 本文にするときの注意
- データで済ませる例（取消料の料率）は、冒頭の「最初にあるもの」の説明の中に置く（「データの変更で済ませる依頼」を参照）
- 比較のコードのコメントは、業務の言葉で、行の上に書く。2つの形で、同じ処理には同じコメントを付ける。問いの答えになることは、折りたたみの外のコードに書かない
- `switch` 文の書き忘れの話は、本文に入れない（「本文には入れなかったこと：現地払いと、書き忘れの検出」を参照）
- 延長は、利用の当日に起きる別の追加料金として扱う（「受付と確定の境目」を参照）。`onExtend` が受け取るのは追加料金で、予約の料金（`r.price()`）は変わらない。取消は利用の前にしか起きないので、取消の返金は「予約の料金 − 取消料」で、延長分は関わらない。本文では、この前提を一文で書く
- 前払いの残高が足りないときに、利用者に何を見せるか（入金を案内する、など）は、本文では扱わない。「確定・延長が成立せず、残高も変わらない」までを書く
- 前払いの入金（残高を増やす操作）は、支払いの処理とは別の機能として、あるものとする

## Day 2：予約を組み立てる

本文は [Issue #276](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/276) で作った（`code_design/day2.md`、比較のコードは `code_design/examples/day2/`）。下の「本文を作るときに変えたこと」に、比較の段階の案から変えた点と理由を書いた。

### 変更前の素直な形
Web 予約の `reserve` に、空きの確認・組み立て・保存・予約受付のメールが一つにある。定期予約は、埋まっている週を飛ばして、取れる週だけ取る。この判断は定期予約の仕事で、予約受付のメールも1通にまとめたい。`reserve` を呼ぶと、週ごとに保存と予約受付のメールの送信まで行ってしまうので、呼べない。素直に作ると、組み立て（料金・無料取消の期限・最初の状態・支払い方法の記録）を写す。

```java
class WebReservationService {
    Reservation reserve(Room room, Customer customer, TimeSlot slot, PaymentMethod paymentMethod) {
        if (reservations.existsOverlap(room, slot)) throw new SlotTakenException(slot);
        int price = priceTable.priceFor(room, slot);
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
        Reservation reservation = new Reservation(
                room,
                customer,
                slot,
                paymentMethod,
                price,
                freeCancelUntil,
                ReservationStatus.TENTATIVE);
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
    Reservation create(Room room, Customer customer, TimeSlot slot, PaymentMethod paymentMethod) {
        int price = priceTable.priceFor(room, slot);
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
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

class RecurringReservationService {
    RecurringResult reserveWeekly(Room room, Customer customer, List<TimeSlot> slots, PaymentMethod paymentMethod) {
        List<Reservation> created = new ArrayList<>();
        List<TimeSlot> taken = new ArrayList<>();
        for (TimeSlot slot : slots) {
            if (reservations.existsOverlap(room, slot)) {
                taken.add(slot);
                continue;
            }
            created.add(factory.create(room, customer, slot, paymentMethod));
        }
        reservations.saveAll(created);
        mailer.sendRecurringReceipt(customer, created, taken);
        return new RecurringResult(created, taken);
    }
}
```

### 変更後に減る手間（コードで確認済み）
次の依頼「仮予約に、失効の日時を持たせる（受付の日時の3日後）」で比べる。予約（`Reservation`）に項目を足すのは、どの形でも要る。

| 形 | 組み立てで開く場所 |
|---|---|
| 写す形 | Web と定期の2ファイル。それぞれに1行 |
| 組み立てを出す形（`ReservationFactory`） | `ReservationFactory` に1行 |
| Web のクラスに、組み立てるだけのメソッド（`buildTentative`）を作って公開する形 | Web のクラスに1行 |

- 入口は2つなので、差は「2か所と1か所」。大きく見せない。入口が増えるほど、差が開く
- 組み立てを出す形と、公開する形は、開く場所の数が同じ。違いは、定期予約が Web 予約用のクラスに依存するかどうか
- **コンパイルで気づけること**：写す形でも、予約に項目を足した時点で、2か所ともコンパイルエラーになる。直し忘れには気づける
- **コンパイルで気づけないこと**：あとでルールを変えるとき。「3日」を「5日」にする変更を片方だけ直しても、コンパイルは通り、入口によって失効の日時が食い違う
- 定期予約を足すときは、写す形は Web のコードを変えない。組み立てを出す形と公開する形は、動いている Web のコードから組み立てを移す。この手間も本文に書く

### 受講者への問い（Day 2 の演習。決定）
1. 仮予約に失効の日時を持たせるとき、どのファイルを開いて、どこを直すか（写す形と、組み立てを出す形のそれぞれ）
2. Web のクラスに「組み立てるだけ」のメソッドを作って公開し、定期予約から呼ぶ方法もある。組み立てを出す形と比べて、自分ならどちらを選ぶか

### 元の形で十分な条件
- 予約の入口が Web の1つだけのうちは、`reserve` の中に書いたままで十分
- 入口が2つで、これ以上増えない見込みなら、公開する形（問い2）でも足りる。ただしこの形では、Web 予約だけの事情（画面からの入力の確認、予約受付のメールの送り方など）で Web のクラスを直すたびに、定期予約への影響を確かめることになる。組み立てを `ReservationFactory` に出す理由はそこ

### 本文を作るときに変えたこと
- **入口は、Web と定期の2つ**（電話予約をやめた）。電話予約は、最初に動いている範囲にも、依頼にも出てこない。差を大きく見せるために、入口を足さない。写す形で直す場所は「3か所」ではなく「2か所」
- **失効の日時の決め方**：組み立てる場所で `LocalDateTime.now().plusDays(3)` と書く。`Clock` は使わない（下の「本文にするときの注意」）
- **データで済ませる例は、時間単価の変更**（半日パックをやめた）。半日パックは、最初に動いている範囲（料金は時間単価 × 時間）にない。例のために機能を足さない

### 本文にするときの注意
- 今の日時を、入口のメソッドの引数で渡さない。渡すと、組み立てを出す形でも、2つの入口のメソッドと `ReservationFactory` の3ファイルを開くことになる（動かして確かめた）
- データで済ませる例（会議室Aの時間単価を、3,000 円から 3,300 円にする）を、比較のあとに短く置く（「データの変更で済ませる依頼」を参照）
- Day 1 のあとなので、予約を作るときに支払い方法も記録する（組み立てに渡す）
- 定期予約の判断（埋まっている週を飛ばす）は、組み立てに混ぜない
- 比較のコードは、Day ごとに、その回で使う項目だけを持つ（Day 2 の `Reservation` には、予約番号と延長の追加料金がなく、部屋・枠・無料取消の期限がある）。両方の Day にある項目（お客さん・料金・支払い方法・状態）は、名前と呼び方をそろえる。予約番号は、保存するときに付くものとする
- 公開する形のメソッドは、`ReservationFactory` の `create` と違う名前（`buildTentative`）にする。問い2で2つを比べるときに、紛らわしくならないように
- クラス名の `ReservationFactory` は、比べる前から本文に出る。「単純な Factory」「Factory Method」「作り方を1か所に集める」は、名前の節で初めて出す

## Day 3：State（問い合わせ対応）

本文は `code_design/day3.md`、比較のコードは `code_design/examples/day3/`（[Issue #287](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/287)）。下のコードは、そこからの抜粋。

### 最初にあるもの
予約についての問い合わせを、メールで受けている。問い合わせには状態があり、入力は3つ。どの入力も、問い合わせがどの状態のときにも届く。

| 状態 | お客さんのメールが届く | スタッフが返信する | 時間がたつ |
|---|---|---|---|
| 未対応 | 追記するだけ | 担当を自分にして送り、返信待ちへ | 1日で、責任者に一度だけ知らせる |
| 対応中 | 追記して、担当に知らせる | 送って、返信待ちへ | 2日で、担当に一度だけ催促する |
| お客さんの返信待ち | 追記して対応中に戻し、担当に知らせる | 送る（追伸。返信待ちのまま） | 7日で、完了にする |
| 完了 | 完了になって7日たつ前なら、追記して再開（対応中へ）し、担当に知らせる。7日ちょうどからは、新しい問い合わせを起こす | できない（例外） | 何もしない |

時間の経過は、どの状態も同じ数え方にする（決定）：**その状態になってから N 日（ちょうどを含む）たったら、その状態にいる間に一度だけ**。メールが届いたり追伸を送ったりしても、状態が変わらなければ、数え直さない。完了した問い合わせにメールが届いたときも、同じ数え方にする。日数は、架空の業務ルール。

問い合わせが持つのは、「今の状態になった日時」（`statusSince`）と「この状態で知らせたか」（`notified`）。状態を変えるメソッド `changeStatus` が、日時を覚え直し、「知らせたか」を戻す。保留専用の項目は作らない。

### 変更の依頼（本編で置くのは、この一つ）
「社内で確認している間は、問い合わせを保留にしたい。保留中にも、お客さんのメールは届く」

入力の種類はそのままで、状態が一つ増える。増えた状態は、3つの入力すべてに答えを持つ必要がある。

| 状態 | お客さんのメールが届く | スタッフが返信する | 時間がたつ |
|---|---|---|---|
| 保留 | 追記して、担当に知らせる。保留のまま | 送って、返信待ちへ | 3日で、担当に一度だけ知らせる |

- 保留にできるのは、対応中のときだけ。保留を解くと、対応中に戻る
- 保留を解いたあと、対応中の2日は、保留を解いた日時から数え直す（「その状態になってから」の決まりを、そのまま当てはめる）。保留にし直すと、また一度知らせる

### 変更前の素直な形（入力ごとのメソッドに `switch`）
保留を足すには、`InquiryService` の3つのメソッドに、`case` を1つずつ足す。下は、保留を足したあとの形。保留の `case` は3つとも載せ、ほかの状態の `case` は一部を省いている。

```java
public class InquiryService {
    public void customerMail(Inquiry q, Mail mail) {
        switch (q.status()) {
            case NOT_STARTED -> q.append(mail.body(), mail.receivedAt());
            case IN_PROGRESS -> {
                q.append(mail.body(), mail.receivedAt());
                notifier.toAssignee(q, "お客さんから追加の連絡");
            }
            case WAITING_CUSTOMER -> {
                q.append(mail.body(), mail.receivedAt());
                q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
                notifier.toAssignee(q, "お客さんから返信");
            }
            case ON_HOLD -> {                                             // ← 保留で足す（1か所目）
                q.append(mail.body(), mail.receivedAt());
                notifier.toAssignee(q, "保留中にお客さんから連絡");
            }
            case CLOSED -> { /* 7日たつ前なら再開、7日ちょうどからは新しい問い合わせ */ }
        }
    }

    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        switch (q.status()) {
            // 未対応・対応中・お客さんの返信待ちの case は省略
            case ON_HOLD -> {                                             // ← 保留で足す（2か所目）
                outbox.send(q, text);
                q.append(text, now);
                q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
            }
            case CLOSED -> throw new IllegalStateException("完了した問い合わせには返信できません");
        }
    }

    public void timePassed(Inquiry q, LocalDateTime now) {
        switch (q.status()) {
            // 未対応・対応中・お客さんの返信待ちの case は省略
            case ON_HOLD -> {                                             // ← 保留で足す（3か所目）
                if (!q.notified() && q.hasPassed(3, now)) {
                    notifier.toAssignee(q, "保留にしてから3日たった");
                    q.markNotified();
                }
            }
            case CLOSED -> { }
        }
    }
}
```

### 変更後の形（状態ごとにまとめる）
状態と部品の対応は、組み立てる場所（`AppSetup`）の `Map` に一度だけ書く（Day 1 と同じ形）。状態の部品は、通知やメール送信の部品を、コンストラクタで受け取る。

```java
public interface InquiryState {
    void customerMail(Inquiry q, Mail mail);
    void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now);
    void timePassed(Inquiry q, LocalDateTime now);
}

// 足すのはこのクラスと、AppSetup の1行。3つの動作は、上の3つの case と同じ
public class OnHold implements InquiryState {
    private final Notifier notifier;
    private final Outbox outbox;
    // コンストラクタは省略

    public void customerMail(Inquiry q, Mail mail) {
        q.append(mail.body(), mail.receivedAt());
        notifier.toAssignee(q, "保留中にお客さんから連絡");
    }
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        outbox.send(q, text);
        q.append(text, now);
        q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
    }
    public void timePassed(Inquiry q, LocalDateTime now) {
        if (!q.notified() && q.hasPassed(3, now)) {
            notifier.toAssignee(q, "保留にしてから3日たった");
            q.markNotified();
        }
    }
}

public class InquiryService {
    private final Map<InquiryStatus, InquiryState> states;

    public void customerMail(Inquiry q, Mail mail) { states.get(q.status()).customerMail(q, mail); }
    // staffReply・timePassed も同じ形
}

// AppSetup
return new InquiryService(Map.of(
        InquiryStatus.NOT_STARTED, new NotStarted(notifier, outbox),
        InquiryStatus.IN_PROGRESS, new InProgress(notifier, outbox),
        InquiryStatus.WAITING_CUSTOMER, new WaitingCustomer(notifier, outbox),
        InquiryStatus.ON_HOLD, new OnHold(notifier, outbox),          // ← 保留で足す
        InquiryStatus.CLOSED, new Closed(notifier, inquiries)));
```

保留にする・保留を解く操作は、この例では状態の部品に入れず、サービスのメソッドに置く（どちらの形でも同じ書き方）。理由は、この二つが「許される状態かを確かめて、決まった状態に切り替える」だけだから。これはこの例での判断で、決まりではない。特定の状態でしか起きない操作でも、その状態に固有の仕事があるなら、状態のクラスに置いてよい。

### 変更後に減る手間（コードで確認済み）
状態の列挙値と、保留にする・解く操作は、どちらの形でも要る。

| 読みたいこと・やりたいこと | 入力ごとの形 | 状態ごとの形 |
|---|---|---|
| 保留を足す | `InquiryService` の3つのメソッドに、`case` を1つずつ（3か所） | `OnHold` を新しく作り、`AppSetup` に登録を1行足す |
| 保留中に何が起きるか | 3つのメソッドから拾う | `OnHold` を読めば分かる |
| メールを受信したら、状態ごとにどうなるか | `customerMail` を読めば分かる | 状態の数だけクラスを見る |

3行目は、入力ごとの形のほうが読みやすい。どちらの読み方が多いかで選ぶ。

### 受講者への問い（Day 3 の演習。決定）
1. 「保留」を足すとき、どのファイルを開いて、どこを直すか（2つの形それぞれについて）
2. 「お客さんのメールが届いたら、状態ごとにどうなるか」を調べたい。2つの形で、それぞれどこを読むか。このシステムを受け持つとしたら、自分ならどちらの形を選ぶか

### 本文には入れなかったこと：コンパイルでの検出
Day 1 と同じ判断で、Java の `switch` 文と `switch` 式の違いの話は、本文に入れない。本文には、足し忘れたときに実際に起きることだけを、2つの形とも一文ずつ書く（どちらも CI で確かめる）。

- 入力ごとの形（`switch` 文）：`customerMail` の `case` を足し忘れると、コンパイルも実行も通り、保留中に届いたメールが追記されずに消える
- 状態ごとの形（`Map`）：登録を忘れると、コンパイルは通り、保留中の問い合わせに最初の入力が来たところで例外になる
- どちらの形でも、全ケースを扱う必要がある `switch` 式で書けば、漏れはコンパイルで検出できる。検出できるかは、形ではなく、書き方で決まる

### 元の形で十分な条件
- 表のマスの多くが「できない」になる（操作のほとんどが、特定の状態でしか起きない）なら、状態の列と、操作ごとの確認で足りる。予約の状態（仮予約・確定・取消）が、この例
- 状態ごとの違いが、一つの決まりにまとめられるなら、共通のメソッド一つで足りる（清掃の手配がこの例。Day 4 の最後で振り返る。Day 3 の本文には書かない）
- 入力の種類が増えていく見込みなら、入力ごとの形のほうが足しやすい（Day 1 の「操作が増えるとき」と同じ）

### 対比は Day 3 に置かない
Day 3 は、問い合わせ対応だけで比較が成り立つ。清掃の手配との対比は、清掃の仕事を知ったあとの Day 4 の最後で、短く振り返る（Day 4 の「最後に短く振り返る」を参照）。

### 本文を作るときに変えたこと
- **時間の経過の決まりを、一つにそろえた**。前は、未対応と対応中の知らせの境界と回数が決まっておらず、「2日動きがなければ」「7日返信がなければ」と、数え始めも状態ごとに違って読めた
- **問い合わせが持つ項目**：`heldAt`・`holdReminderSent` を、`statusSince`・`notified` に置き換えた。数え方が同じなので、保留専用の項目は要らない
- **状態から部品を選ぶところは、`Map`**（前は `switch` 式）。部品は、`Tools` をメソッドの引数で渡すのをやめ、コンストラクタで受け取る。Day 1 と同じ形にして、新しく覚えることを増やさないため
- **保留にできるのは対応中のときだけ**で、解くと対応中に戻る、と決めた
- **問い2は、読む向きの問い**にした。Day 1 の「操作が増えるとき」と同じ形の問いを、繰り返さないため
- **未対応の名前**は、`NEW`・`NewInquiry` から `NOT_STARTED`・`NotStarted` に変えた。`NewInquiry` だと、「新しい問い合わせを起こす」処理のクラスに見えるため。状態の型は、`ReservationStatus` に合わせて `InquiryStatus` にした

### 本文にするときの注意
- データで済ませる例（問い合わせの一覧の並べ替え）を、比較のあとに短く置く（「データの変更で済ませる依頼」を参照）
- 時間の経過は、今の日時を引数で受け取る。Day 2 は部品の中で `LocalDateTime.now()` を呼んだが、Day 3 は「3日たったか」を確かめる回なので、決まった日時で試せるようにする。これは処理に使う値を渡しているだけなので、「依存を外から渡す」の例としては出さない
- 折りたたみの外に載せるコードの量を、2つの形でそろえる。`switch` の形は `customerMail` の全文、状態ごとの形は `WaitingCustomer` の全文と、`AppSetup` の組み立てにし、残りは短い説明と `examples` へのリンクで済ませる。`AppSetup` は、問い1で開く場所なので、答える前に見せておく
- 読む場所の違いの表は、問い2の答えになるので、折りたたみの外に置かない
- クラス名の `InquiryState` は、比べる前から本文に出る。「State」は題名と見出しに出さず、「ステート」は名前の節で初めて出す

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
- 保存に失敗したら、お客さんには、確定（取消）できなかったことが画面に出る。保存先の予約は前のまま（確定なら仮予約、取消なら確定）。本文には、起きることだけを書く。「もう一度確定できる」とは書かない（支払いが済んだあとの失敗なら、二重の請求になるため）
- そのあとの処理は、保存できてから動かす。そのあとの処理だけが失敗しても、予約の確定・取消はそのままにし、失敗を記録して次の処理に進む
- 支払いや、枠を空ける処理が済んだあとで保存に失敗したときに、支払いや枠をどう戻すかは、この教材では扱わない（データベースのトランザクションと、外部サービスとのずれの話になるため）

### 変更前の素直な形（確定・取消の処理から、順に呼ぶ）
コードの全体は `code_design/examples/day4/` にある（`1-mail` → `2-cleaning` → `3-calendar` → `4-entry-code`）。下は、共有カレンダーを足したあとの形。

```java
class ReservationService {
    // フィールド：payments, slots, reservations, mailer, cleaning, frontDesk, calendar, failures（コンストラクタで8つ受け取る）

    void confirm(Reservation r) {
        requireStatus(r, ReservationStatus.TENTATIVE);
        payments.get(r.paymentMethod()).onConfirm(r);
        r.setStatus(ReservationStatus.CONFIRMED);
        reservations.save(r);                                                    // ここまでが確定。保存できてから、あとの処理に進む
        afterwards("確定のメール", r, () -> mailer.sendConfirmed(r));
        afterwards("清掃の手配", r, () -> cleaning.arrange(r));
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyConfirmed(r));
        afterwards("カレンダーに載せる", r, () -> calendar.add(r));              // ← 次の依頼で足す
    }

    void cancel(Reservation r, int cancelFee) {
        requireStatus(r, ReservationStatus.CONFIRMED);
        payments.get(r.paymentMethod()).onCancel(r, cancelFee);
        r.setStatus(ReservationStatus.CANCELLED);
        slots.release(r);
        reservations.save(r);                                                    // ここまでが取消
        afterwards("取消のメール", r, () -> mailer.sendCancelled(r));
        afterwards("清掃の取消", r, () -> cleaning.cancelFor(r));
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyCancelled(r));
        afterwards("カレンダーから消す", r, () -> calendar.remove(r));           // ← 次の依頼で足す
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
    // フィールド：payments, slots, reservations, listeners, failures

    void confirm(Reservation r) {
        // …保存までは、順に呼ぶ形と同じ…
        for (ReservationListener listener : listeners) {
            afterwards(listener.getClass().getSimpleName(), r, () -> listener.confirmed(r));
        }
    }

    void cancel(Reservation r, int cancelFee) {
        // …保存までは、順に呼ぶ形と同じ…
        for (ReservationListener listener : listeners) {
            afterwards(listener.getClass().getSimpleName(), r, () -> listener.cancelled(r));
        }
    }

    // afterwards は、順に呼ぶ形と同じ
}

class CleaningArranger implements ReservationListener {
    public void confirmed(Reservation r) { cleaning.arrange(r); }
    public void cancelled(Reservation r) { cleaning.cancelFor(r); }
}
// MailSender・FrontDeskNotifier も同じ作り

class CalendarUpdater implements ReservationListener {           // ← 次の依頼で足す
    public void confirmed(Reservation r) { calendar.add(r); }
    public void cancelled(Reservation r) { calendar.remove(r); }
}

// 組み立てる場所（AppSetup。受け手の一覧は、ここで分かる）
new ReservationService(payments, slots, reservations,
        List.of(new MailSender(mailer), new CleaningArranger(cleaning), new FrontDeskNotifier(frontDesk),
                new CalendarUpdater(calendar)), failures);       // ← 次の依頼で足す
```

支払いの処理は、受け手にしない。失敗したら確定そのものをやめるべき処理なので、確定の中で直接呼ぶ。受け手にするのは、失敗しても確定を取り消さない処理だけ。

### 次の依頼：共有カレンダー
「社内の共有カレンダーに、確定した予約を載せたい。取り消されたら、消してほしい」。受け手を一つ足す。カレンダーにつなぐ部品を作ることと、組み立てる場所で渡すことは、どちらの形でも要る。

| | 順に呼ぶ形 | 知らせる形 |
|---|---|---|
| 受け手の処理 | `ReservationService` の5か所（フィールド、コンストラクタの引数と代入、確定の1行、取消の1行） | `CalendarUpdater` を新しく作る |
| 登録 | なし | 組み立てる場所に1行 |
| `ReservationService` | 開く | 開かない |

### 変更後に減る手間（コードで確認済み）

| 読みたいこと・やりたいこと | 順に呼ぶ形 | 知らせる形 |
|---|---|---|
| 受け手を一つ足す | `ReservationService` を開き、5か所に足す | 受け手のクラスを一つ作り、組み立てる場所に1行足す。`ReservationService` は開かない |
| 共有カレンダーについて、確定と取消で何をするか | 確定と取消の2つのメソッドから拾う | `CalendarUpdater` を読めば、対で分かる |
| 確定の処理だけを試す | メール・清掃・受付の代わりを全部用意する | 受け手なしで試せる（本文には入れていない） |
| 確定したら、何がどの順で起きるか | `confirm` を読めば、順番も含めて分かる | `confirm` には「知らせる」としか書かれていない。組み立てる場所と、受け手のクラスを見る |

4行目は、順に呼ぶ形のほうが読みやすい。知らせる形の弱いところとして、本文にはっきり書く。書く行数も、クラスを作る分、知らせる形のほうが多い。

### 受講者への問い（Day 4 の演習。決定）
1. 共有カレンダーを足すとき、どのファイルを開いて、どこを直すか（2つの形それぞれについて）
2. 確定のメールに、入室用の暗証番号を載せたい。暗証番号は鍵のサービスで発行し、発行はメールより先でなければならない。2つの形で、それぞれどう足すか。問い1で見た、知らせる形の利点は、ここでも効くか。自分ならどちらを選ぶか

### 問い2：暗証番号の発行とメール（2つの形の差は小さい。コードで確認済み）
- **どちらの形でも、発行とメールを一つのまとまりにし、その中で順に呼ぶ**。順に呼ぶ形でも、発行とメールを別々の `afterwards` に分けると、暗証番号をメールの処理に渡せない。「順に呼ぶ形は、発行の1行をメールの前に足すだけ」ではなかった
- 直す量は同じくらい。順に呼ぶ形は `ReservationService`、知らせる形は `MailSender` の、どちらも4か所（フィールド、コンストラクタの引数と代入、確定のメール）。鍵の部品を作る・組み立てる場所で渡す・`Mailer` に引数を足すことは、どちらの形でも要る
- 発行に失敗すると、同じまとまりの中のメールも送られない。予約は確定のままで、清掃の手配からあとは動く
- 順に呼ぶ形のほうが素直、という結論の理由は2つ。順番が `confirm` にそのまま見える。知らせる形の「今ある処理を開かずに足せる」利点が、ここでは効かない（今ある `MailSender` を開く）
- 知らせる形では、`MailSender` がメールだけの受け手ではなくなる。本文では、名前は変えずに、そのことに触れる
- 取り消されたときに暗証番号を使えなくする処理は、Day 5 で扱うと断る

### 本文には入れなかったこと：コンパイルでの検出
Day 1・3 と同じ判断で、既定の実装と検出の関係の話は、本文に入れない。本文には、足し忘れたときに実際に起きることだけを書く（どれも CI で確かめる）。

- 順に呼ぶ形：確定の1行だけを足し、取消の1行を忘れると、コンパイルも実行も通り、取り消した予約がカレンダーに残る
- 知らせる形：受け手のインターフェースに確定と取消の両方があるので、片方を書かないとコンパイルエラーになる
- 知らせる形：組み立てる場所の登録を忘れると、コンパイルも実行も通り、カレンダーには何も載らない。Day 1・3 の `Map` と違って例外も起きない（取消の書き忘れだけを書くと、知らせる形に有利に見えるので、並べて書く）

本文に入れなかったこと：片方の書き忘れが見つかるのは、既定の実装を置いていないから。既定の実装（何もしない）を置けば、出来事の種類が増えたときに受け手を全部開かずに済むが、書き忘れは検出されなくなる。

### 元の形で十分な条件・判断が逆になる変更
- 受け手が2〜3個で、増える見込みがなければ、順に呼ぶ形で十分。確定したら何が起きるかを、1つのメソッドで読める
- 受け手の間で順番に意味があるとき（問い2）は、順に呼ぶ形のほうが素直。知らせる形は、受け手どうしが互いの結果を使う処理に向かない
- 失敗したら確定をやめるべき処理は、どちらの形でも直接呼ぶ
- 受け手ではなく、出来事の種類が増えていく（日時の変更、延長など）なら、知らせる形はインターフェースとすべての受け手を開く。Day 1 の「操作が増えるとき」と同じ

### 失敗の扱い（両方の形で同じ）
保存までが確定・取消で、そのあとの処理が失敗しても、確定・取消は取り消さず、失敗を記録して次の処理に進む（上の「境目」のとおり）。どちらの形でも、保存のあとに1つのメソッド（`afterwards`）を通して呼ぶ書き方にできたので、ここには差がない。

### 最後に短く振り返る（Day 3 との対比。コードで確認済み）
清掃を外部の業者に頼むようになると、「業者の返答待ち」「受諾済み」という状態が増える。取消・日時の変更・再手配は、どれも状態で中身が変わるが、違いは「今の依頼をどう止めるか」（返答待ちは取り下げる、受諾済みは取消を連絡する）の一点だった。この決まりを一つのメソッドにまとめれば足り、状態ごとのクラスは要らなかった。状態が増えたことは、状態ごとにまとめる理由にならない。

### 本文を作るときに変えたこと
- **取消料の受け取り方**を、Day 1 に合わせて `cancel(r, cancelFee)` にした（前は `cancel(r, today)` で、中で料率の表を引いていた）。この回の比較に関係のない部品が1つ減る
- **最初のコードでは、保存のあとにメールを直接呼ぶ**。失敗を記録して進む `afterwards` は、処理が増えて境目を決めるところで、両方の形に入れる
- 延長は、この回では変わらないので、比較のコードに置いていない

### 本文にするときの注意
- 鍵の暗証番号の発行は、4つ目の受け手としては足さず、問い2に使った。確定のメールに暗証番号を載せるなら、発行がメールより先である必要があり、順番と受け渡しに意味が出るため。Day 5 の入口にもなる。Day 5 では、「発行 → 無効にするときに要るものの記録 → メール」を一つの処理にまとめ、その中で順に実行する（Day 5 の「確定・取消の流れ」を参照）。このまとまりは、順に呼ぶ形にも、知らせる形の受け手の一つにも置ける
- 受け手の一覧が `confirm` から見えなくなることは、欠点として本文にも書く
- 本文では、`reservations.save(r)` が、この例では保存の確定まで（失敗したら例外で止まり、戻ってきたら保存できている）を表す、と一言添える。通知を始める境目が伝わるようにするため

## Day 5：Adapter（外部の部品が返したものを、予約のどこまで持ち込むか）

### この回の問い
Day 1 で考えたのは「カード払いの処理を、どこに置くか」。Day 5 で考えるのは「外部の部品が返したものを、予約のどこまで持ち込むか」。クラスの形は Day 1 と似ているが、コードから読み取るものが違う。

### 最初にあるもの
1拠点目（1号店）では、入室用の暗証番号を、鍵のメーカー A社の部品で発行している。メーカーが配っている部品で、こちらでは変えられない。確定したら暗証番号を発行して確定のメールで案内し、取り消されたら、その暗証番号を使えなくする。A社では、使えなくするときにも、暗証番号そのものを渡す。

### 変更の依頼
「2号店は、ビル指定の B社製の鍵を使います。お客さまには今までどおり、確定メールで暗証番号を案内し、キャンセルされたらその番号を使えなくしてください」

B社の部品は、A社と次の2点が違う。コードで見せるのは、この2点に絞る（扉の指定や時間の渡し方は、同じ形にしてある）。

| | A社の部品 | B社の部品 |
|---|---|---|
| 発行の結果 | 暗証番号を返す。使えなくするときも、この暗証番号を渡す | 暗証番号と、発行の番号を返す。**お客さんに渡すのは暗証番号、使えなくするときに要るのは発行の番号** |
| 失敗の知らせ方 | 例外を投げる | 例外は投げない。結果の中の成否と理由で知らせる |

メーカーの名前と部品の形は、この教材のための架空のもの。

受講者に先に聞く問い：「確定のときに、何をメールに載せ、翌日の取消のために何を残しますか」

### 確定・取消の流れ（両方の形で同じ。Day 4 の境目に合わせる）
```java
void confirm(Reservation r) {
    // …支払いの処理は省略…
    r.setStatus(Status.CONFIRMED);
    reservations.save(r);                                            // ここまでが確定
    afterwards("暗証番号の発行と確定のメール", r, () -> issueKeyAndMail(r));
    afterwards("清掃の手配", r, () -> cleaning.arrange(r));            // 発行に失敗しても、ここには進む
    afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyConfirmed(r));
}

void cancel(Reservation r) {
    // …取消料・支払いの処理・枠の解放は省略…
    r.setStatus(Status.CANCELLED);
    reservations.save(r);                                            // ここまでが取消
    afterwards("暗証番号を無効にする", r, () -> revokeKey(r));
    afterwards("清掃の取消", r, () -> cleaning.cancelFor(r));
    afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyCancelled(r));
}
```

- 「発行 → 使えなくするときに要るものの記録 → メール」は、順番に意味があるので、一つの処理（`issueKeyAndMail`）にまとめて順に実行する
- 発行に失敗したら、失敗を記録して、清掃の手配と受付スタッフへの通知に進む。確定は保存まで済んでいるので、取り消さない。利用者には、確定の操作が失敗したようには見せない
- 使えなくするときに要るものは、発行のあとに予約に記録して保存する（下のコードの `reservations.save(r)`）。翌日の取消は別の操作なので、保存しておかないと使えない
- 発行に失敗していて、使えなくするものが記録されていない予約も、取り消せる（`revokeKey` は何もせずに戻る）
- 「発行できなかった」と「発行はできたが、使えなくするときに要るものを保存できなかった」は別の失敗。前者は、鍵が作られていないので、取消で何もしなくてよい。後者は、鍵が使えるまま残り、予約には記録がないので、翌日の取消では無効にする処理を飛ばしてしまう。外部の処理が成功したあとで保存に失敗したときの復旧は、Day 4 の支払いと同じく、この教材では扱わない（どちらの形でも同じ問題で、この回の比較には関わらない）
- 上は Day 4 の「順に呼ぶ形」で書いた。「知らせる形」なら、`issueKeyAndMail` と `revokeKey` を一つの受け手にまとめる。どちらの形でも、この回の比較は変わらない

### 変更前の素直な形（B社の発行の結果を、確定・取消のコードで扱う）
予約に、A社用の暗証番号と、B社用の発行の番号の、両方の置き場所がある。

```java
private void issueKeyAndMail(Reservation r) {
    Room room = r.room();
    String pin;
    if (room.site().lockMaker() == LockMaker.ALPHA) {
        try {
            pin = alpha.createPin(room.lockDeviceId(), r.slot().start(), r.slot().end());
        } catch (AlphaLockException e) {                              // A社は、失敗を例外で知らせる
            throw new KeyException("暗証番号を発行できませんでした", e);
        }
        r.setPin(pin);                                               // A社は、無効にするときも暗証番号を使う
    } else {                                                         // ← 2号店（B社）で足す
        BetaResult result = beta.issue(room.lockDeviceId(), r.slot().start(), r.slot().end());
        if (!result.ok()) {                                          // B社は例外を投げない。成否を見る
            throw new KeyException("暗証番号を発行できませんでした：" + result.message());
        }
        pin = result.code();                                         // お客さんに渡すのは、暗証番号
        r.setBetaTicketId(result.ticketId());                        // 無効にするときに要るのは、発行の番号
    }
    reservations.save(r);                                            // 無効にするときに要るものを、保存する
    mailer.sendConfirmed(r, pin);
}

private void revokeKey(Reservation r) {
    Room room = r.room();
    if (room.site().lockMaker() == LockMaker.ALPHA) {
        if (r.pin() == null) return;                                 // 発行に失敗していたら、無効にするものがない
        try {
            alpha.deletePin(room.lockDeviceId(), r.pin());
        } catch (AlphaLockException e) {
            throw new KeyException("暗証番号を無効にできませんでした", e);
        }
    } else {                                                         // ← 2号店（B社）で足す
        if (r.betaTicketId() == null) return;
        BetaResult result = beta.revoke(r.betaTicketId());
        if (!result.ok()) throw new KeyException("暗証番号を無効にできませんでした：" + result.message());
    }
}
```

B社が返したもの（結果の型、成否の見方、発行の番号）が、予約の処理と、予約そのもの（`betaTicketId`）まで入り込んでいる。

### 変更後の形（B社の鍵を扱うクラスで、こちらの形に合わせる）
```java
record IssuedKey(String pin, String revokeRef) {}   // pin：お客さんに渡すもの。revokeRef：無効にするときに要るもの

class BetaRoomKey implements RoomKey {              // B社の鍵を扱うクラス（← 2号店で足す）
    public IssuedKey issue(Room room, TimeSlot slot) {
        BetaResult result = beta.issue(room.lockDeviceId(), slot.start(), slot.end());
        if (!result.ok()) throw new KeyException("暗証番号を発行できませんでした：" + result.message());
        return new IssuedKey(result.code(), result.ticketId());
    }
    public void revoke(Room room, String revokeRef) {
        BetaResult result = beta.revoke(revokeRef);
        if (!result.ok()) throw new KeyException("暗証番号を無効にできませんでした：" + result.message());
    }
}
// A社の鍵を扱うクラス（AlphaRoomKey）も同じ形。発行では new IssuedKey(pin, pin) を返し、例外を KeyException に直す

// 予約の側
private void issueKeyAndMail(Reservation r) {
    IssuedKey key = keys.issue(r.room(), r.slot());
    r.setRevokeRef(key.revokeRef());
    reservations.save(r);                                            // 無効にするときに要るものを、保存する
    mailer.sendConfirmed(r, key.pin());
}

private void revokeKey(Reservation r) {
    if (r.revokeRef() == null) return;                               // 発行に失敗していたら、無効にするものがない
    keys.revoke(r.room(), r.revokeRef());
}
```

予約が持つのは「無効にするときに要るもの」（`revokeRef`）一つで、その中身が暗証番号か発行の番号かは、メーカーの鍵を扱うクラスだけが知っている。失敗は、どちらのメーカーでも `KeyException` で届く。

### 拠点による振り分け（最後に数行だけ）
```java
interface RoomKey {
    IssuedKey issue(Room room, TimeSlot slot);
    void revoke(Room room, String revokeRef);
}

class RoomKeys {                                    // 拠点から、鍵を扱うクラスを選ぶ
    private RoomKey forSite(Site site) {
        return switch (site.lockMaker()) {
            case ALPHA -> alpha;
            case BETA -> beta;
        };
    }
    IssuedKey issue(Room room, TimeSlot slot) { return forSite(room.site()).issue(room, slot); }
    void revoke(Room room, String revokeRef) { forSite(room.site()).revoke(room, revokeRef); }
}
```

同じ呼び方（`issue` と `revoke`）は、共通のクラス1つの中で `switch` して出すこともできる。その形でも、予約の側のコードは上と一字も変わらない（確かめた）。メーカーごとのクラスに分けるか、共通のクラス1つにまとめるかは、Day 1 と同じ判断（メーカーが増えるたびに開く場所、試すときに用意するもの）。この回の主題ではないので、本文ではここで短く触れるだけにする。

### 変更後に減る手間（コードで確認済み）

| 読みたいこと・やりたいこと | B社の結果を確定・取消のコードで扱う形 | 鍵を扱うクラスで合わせる形 |
|---|---|---|
| 予約に、取消のために何を残しているか | メーカーごとに別の項目（`pin`・`betaTicketId`）。予約の処理が、どちらを使うか知っている | `revokeRef` 一つ。中身はメーカーのクラスだけが知っている |
| 発行に失敗したことを、どう知るか | A社は例外、B社は結果の成否。予約の処理が両方を書き分ける | どちらも `KeyException`。予約の処理は書き分けない |
| 確定のあと、鍵について何をするか | 20行ほどの分岐を読む | 4行（発行する、記録する、保存する、メールを送る） |
| B社が、失敗の知らせ方を変えた（結果の中の成否で知らせる方式から、失敗したら例外を投げる方式へ） | 予約の処理の中の、B社の成否を見ている2か所（発行と無効化）を直す。予約に保存する項目は変わらない | `BetaRoomKey` の2つのメソッドを直す。予約の処理も、予約に保存する項目も変わらない |

行数は、確定・取消の流れを含めて、左が60行、右が83行（メーカーごとのクラスに分けた場合。共通のクラス1つにまとめた場合は68行）。

### 元の形で十分な条件
- メーカーが1社のうちは、インターフェースも振り分けも要らない。ただし1社でも、例外の変換などを、予約の処理の外の小さなクラスに出しておく価値はある（2社目が来たときに、そのクラスが最初の「鍵を扱うクラス」になる）
- 外部の部品が返すものが、こちらの欲しい形とほとんど同じなら（暗証番号を返すだけ、失敗は例外）、合わせるクラスを挟んでも、中身は素通しになる。挟む理由が要るのは、今回のように、返すものの意味や失敗の知らせ方が違うとき
- 呼び方（発行・無効化）のほうが増えていく（有効な時間の変更、一時的な解錠など）なら、メーカーごとのクラスは、インターフェースと全部のクラスを開く。Day 1 の「操作が増えるとき」と同じ

### 本文にするときの注意
- Strategy（Day 1）と形は同じ（インターフェースと、種類ごとの実装）。本文でも、形が同じであることを隠さない。違いは問いで、Day 5 は「外部の部品が返したものを、予約のどこまで持ち込むか」
- 発行に失敗したときに、利用者に何を送るか（確定のメールを、暗証番号なしで送るか、スタッフが連絡するか）は未決。上のコードでは、失敗を記録して先に進み、確定のメールは送られない
- Day 6 の最後の判断問題は、この回でそろえた呼び方（`issue` と `revoke`）のまま、障害を再現するテストとして続ける

### 検討して採らなかった別の題材
ビル管理会社の設備点検の予定を、空き枠の判定に取り込む案（外部の点検予定を、予約の側の「利用できない時間帯」に直す）。メーカーを選ぶ話を外しても比較が成り立つ利点がある。採らなかった理由は、空き枠の判定の説明が増えることと、Day 6（鍵の障害を再現するテスト）とのつながりが薄くなること。鍵を残し、発行と取消の1往復で何が直されるかに絞った。

## Day 6：Decorator（同じ呼び方のまま、前後に処理を足す）

### この回の位置づけ（ほかの回との違い）
- Day 1〜5 は、変更の依頼が来て、素直な形と分けた形を比べ、採用を決める回。Day 6 は、**すでにある部品を読み、現場での出会い方を知り、最後に「自分ならどこに書くか」を判断する**回にする
- こうした理由：Decorator を自分で書いて採用する題材を、貸会議室の中と外で十数個比べた。今回の業務例では、共通メソッド・設定・フレームワークの差し込み口で済む場面が多かった（比べたものは「検討して外した題材」）
- 言えるのはここまで。「Decorator を自分で実装することは滅多にない」「ほかに方法がないときだけ包む」とは言い切らない。本文でも、今回の例で分かったこととして書く

### この回の問い
入口は、前後に処理を足したくなったときに、順に確かめる問い。当てはまったら決まり、ではなく、それで足りるかを確かめる。

1. 共通の通り道（呼び出しが必ず通る1か所）に書けば足りるか
2. フレームワークやライブラリの、既存の差し込み口でできるか
3. 同じ呼び方のまま包む形が合うか

採用の判断は、次の問いに置く。Java の入出力も、最後の障害のテストも、この問いで読む。

**「元の部品と同じ呼び方を保って、使う場所ごとに、振る舞いを足したり外したりしたいか」**

Decorator の形は3つ：同じ型として受け取れる・元の部品を中に持つ・元の部品を呼ぶ前後に処理を足す。

### 1. 形を読む：Java の入出力（基礎研修で書いたコードから）

```java
BufferedReader in = new BufferedReader(new InputStreamReader(new FileInputStream("invoice.csv"), StandardCharsets.UTF_8));
```

一度だけ、部品ごとに分けて読む。

| 部品 | していること | 形 |
|---|---|---|
| `InputStreamReader` | バイトを読む部品（`InputStream`）を受け取り、文字を読む部品（`Reader`）として使えるようにする | 呼び方を変えている。Day 5 の Adapter に近い |
| `BufferedReader` | `Reader` を受け取り、`Reader` のまま、まとめて読んで効率を上げる | 呼び方は変えずに、振る舞いを足している。これが Decorator |

次に、月次請求の CSV を書き出す処理（Day 1 の月次請求の続き）に、圧縮を足す。

```java
// そのまま書き出す
Writer w = new BufferedWriter(new OutputStreamWriter(new FileOutputStream("invoice.csv"), StandardCharsets.UTF_8));

// gzip で圧縮して書き出す：部品を一つ挟む。CSV を書く側のコードは変わらない
Writer w = new BufferedWriter(new OutputStreamWriter(
        new GZIPOutputStream(new FileOutputStream("invoice.csv.gz")), StandardCharsets.UTF_8));
```

最後に、書いたバイト数を数える標準の部品（`DataOutputStream` の `size()`）を、gzip の前と後ろに置く。

```java
DataOutputStream afterGzip = new DataOutputStream(dest);                            // gzip が書き出した先
DataOutputStream beforeGzip = new DataOutputStream(new GZIPOutputStream(afterGzip)); // gzip に渡す手前
beforeGzip.write(csv);
beforeGzip.close();
// beforeGzip.size() … 圧縮する前の大きさ    afterGzip.size() … 圧縮したあとの大きさ
```

- 受講者への問い：「同じ部品を2か所に置いた。それぞれ、何を数えているか」。数字の大きさではなく、**置いた場所で数える対象が変わる**ことを見る。順に呼ぶだけの形との違いは、ここで見える
- 圧縮したあとの値は、書き終えて閉じてから読む。閉じる前は、gzip がまだ書き出していない分がある
- 実行して確かめた（出力先はメモリ）：38,015 バイトの CSV で、閉じたあとは「前＝38,015、後＝170」。閉じる前に読むと「後＝10」だった
- 数える部品は自作しない。補足にとどめること：`FilterOutputStream` を継承して自作すると、1バイト用の書き込みだけを上書きした形は、中の部品を1バイトずつ 38,015 回呼ぶ。まとめ書きも上書きして親クラスに任せた形は、二重に数えて 76,030 になった（どちらも実行して確かめた）
- 素直な別の方法も書く：この大きさなら、メモリにためて `ByteArrayOutputStream` の `size()` を見る形でも、同じ2つの数字が取れる（実行して確かめた）。夜間の連携なら、送ったファイルを残して大きさを調べるのが普通。ここは「数え方の正解」ではなく、重ねた部品の読み方を見せる場面

### 2. 現場での出会い方：HTTP の Interceptor
- 「外部の API を呼ぶたびに、認証のヘッダーを付けたい」「通信のログを残したい」は、HTTP クライアントに Interceptor を一つ登録して済ませる。入口の問いの2（既存の差し込み口でできるか）に当たる
- 本編はここまで。Interceptor を「中も包む形でできている」と一括りには書かない
- 発展（実行して確かめた。Spring Framework 6.2.1、`RestClient`、`SimpleClientHttpRequestFactory`）：ログのために Interceptor で応答の本文を読むと、アプリの側で受け取る本文が空になった（`null`）。本文は一度しか読めないため。`new BufferingClientHttpRequestFactory(new SimpleClientHttpRequestFactory())` のように包むと、Interceptor でもアプリでも読めた
  - `BufferingClientHttpRequestFactory` は、元の部品を中に持ち、同じ型のまま、本文をメモリに持って何度も読めるようにする部品。1 の入出力の例と同じ形で、こちらは自分で包む一行を書く

### 3. 最後の判断問題：障害を再現するテスト

#### 運用からの連絡
「確定メールが届かなかったのに、鍵の管理画面には暗証番号が残っている」

手元で再現したい状態は2つ。呼び出し側には、どちらも同じエラーに見える。違いは、鍵サービスの側に発行の記録が残るかどうか。

| 再現したい状態 | テスト用の鍵の動き |
|---|---|
| 発行される前に通信が切れた | 発行の処理を呼ぶ前に、通信エラーを返す |
| 発行された直後に応答が失われた | 発行の処理を実行してから、通信エラーを返す |

#### 3つの形（どれも実行して、同じ2つを確かめた）
比べるのは `RoomKey.issue` だけ。呼び方（引数と `KeyException`）は Day 5 のまま。確かめたこと：

- (a) 呼び出し側に届くエラーは、どちらの状態でも同じ（同じ `KeyException`、同じメッセージ）
- (b) 発行後に応答を失った状態だけ、偽の鍵に発行の記録が残る

予約の側は、Day 5 の流れのまま。確定を保存してから鍵を発行するので、どちらの状態でも予約は確定済みのままで、失敗が記録され、確定のメールは送られない（運用からの連絡と合う）。予約の処理まで含めて試すなら、両方の状態で確定済みのままであることを確かめる。

```java
// (1) 偽の鍵に、失敗モードを持たせる
class FakeRoomKey implements RoomKey {
    enum Fail { NONE, BEFORE_ISSUE, AFTER_ISSUE }
    Fail fail = Fail.NONE;
    final List<String> issued = new ArrayList<>();   // 発行して、まだ有効な鍵（無効にするときに要るもの）

    public IssuedKey issue(Room room, TimeSlot slot) {
        if (fail == Fail.BEFORE_ISSUE) throw new KeyException("鍵サービスと通信できませんでした");
        String ref = "ref-" + (issued.size() + 1);
        issued.add(ref);
        if (fail == Fail.AFTER_ISSUE) throw new KeyException("鍵サービスと通信できませんでした");
        return new IssuedKey("1234", ref);
    }
    public void revoke(Room room, String revokeRef) { issued.remove(revokeRef); }
}
```

```java
// (2) Mockito で差し替える（偽の鍵は、発行を覚えるだけ）
FakeRoomKey key = spy(new FakeRoomKey());
doAnswer(inv -> { inv.callRealMethod(); throw new KeyException("鍵サービスと通信できませんでした"); })
        .when(key).issue(any(), any());
```

```java
// (3) 同じ呼び方のまま包む（偽の鍵は、発行を覚えるだけ）
class LoseResponseAfterIssue implements RoomKey {
    private final RoomKey inner;
    LoseResponseAfterIssue(RoomKey inner) { this.inner = inner; }

    public IssuedKey issue(Room room, TimeSlot slot) {
        inner.issue(room, slot);
        throw new KeyException("鍵サービスと通信できませんでした");
    }
    public void revoke(Room room, String revokeRef) { inner.revoke(room, revokeRef); }
}
// 発行される前に切れた状態は、FailBeforeIssue（inner.issue を呼ばずに投げる）
```

| | (1) 失敗モード | (2) Mockito | (3) 包む |
|---|---|---|---|
| 書く量 | 偽の鍵 13行 | 偽の鍵 9行＋テストごとに2行 | 偽の鍵 9行＋包むクラス2つ（8行と9行） |
| 障害の位置を決める場所 | 偽の鍵の中 | 各テストの中 | 包むクラス（名前が、再現したい状態を表す） |
| 偽の鍵に、障害の話が混ざるか | 混ざる | 混ざらない | 混ざらない |
| 偽の鍵ではない実装（メーカーの検証用のクライアントなど）にも付けられるか | 付けられない | 付けられる | 付けられる |

- 受講者への問い：「(3) の部品は、内側の `issue()` を呼ぶ前と後の、どちらで例外を投げているか。呼び出し側は同じ例外を受け取ったのに、なぜ後者だけ鍵が残るか」
- 判断：**偽の鍵一つで、この2つの状態を試すだけなら、(1) の失敗モードで十分**。包む形を選ぶ理由が出るのは、同じ障害を、別の実装にも組み合わせたいとき（採用の判断の問い：使う場所ごとに、足したり外したりしたいか）
- (2) は、Mockito を使っている現場なら先に考える。ただ、「本物を呼んでから投げる」書き方は、知らないと読みにくい。`spy` は元のオブジェクトの写しを作るので、記録は `spy` のほうで確かめる
- 締め：本番では、2つの状態はこう現れる。名前が引けない・接続できない・証明書で失敗した、は「届く前の失敗」で、発行されていない。応答待ちが時間切れになった、は「届いたかもしれない失敗」で、**発行済みかどうかは分からない**。この「分からない」をどう扱うかは、Day 5 の発展（候補）に置く
- 「依存を外から渡す」の名前は、ここで紹介する。偽の鍵に差し替えて試せるのは、呼び出し側が `RoomKey` を外から受け取っているから

### 入口の問いの1の例：鍵サービスの計測（比べた結果だけを残す）
- 依頼：「西拠点だけ、鍵サービスの呼び出しの所要時間と失敗を記録して、様子を見たい」
- Day 5 のあとは、鍵の呼び出しが `RoomKeys`（拠点で振り分けるクラス）を必ず通る。そこで計測する形（30行）で足りた。包む形（`MeasuredRoomKey`。36行）にしても、直す場所は減らない（どちらもコンパイルして確かめた）
- ある拠点だけやめるのは、どちらの形でも拠点の設定を変えるだけ。機能を全部取り除くときに、包む形はクラスを一つ消せば済む、という違いは残る
- 本文では、「共通の通り道に書けば足りた」例として短く使う。コードの全体は、このメモの以前の版（コミット `519bc06`）にある

### 包む形では済まなかった例（理由を一言ずつ）
| 例 | 理由 |
|---|---|
| 通知の送り先や、料金の加算を重ねる | リストに入れて順に呼べば済む。前後に足しているのではない |
| Excel 出力の書式（太字・罫線・色） | 属性をまとめて設定しているだけ。書式を入れたテンプレートに値を流し込めば、コードが減る |
| 通信の失敗の切り分け（証明書か、接続か）、メモリの調査 | 部品の中で起きていることは、外から包んでも見えない。例外を最後まで読む・ログやヒープダンプで調べる。調べ方は「Webアプリが動くしくみと調べ方」「オブジェクトとメモリ」の範囲 |

包む形で見えるのは、部品の入口と出口だけ。この一文は本文に入れる。

### この回の到達点
受講者が、最後の判断問題で「この2つの状態を試すだけなら、私は偽の鍵に失敗モードを持たせる。別の実装にも同じ障害を付けたくなったら、包む」と、理由を付けて説明できること。

### 本文にするときの注意
- 題名は、回の問い（前後に処理を足したいとき、どこに書くか）に合わせる
- 3つの見出し（読む・出会う・判断する）を、採用の判断の問い一つでつなぐ
- 1 の入出力は、基礎研修で書いた1行から入る。新しい API の説明を増やさない
- 2 の発展と、1 の自作の落とし穴は、「もっと知りたい人へ」に置く
- 部品を配る側（ライブラリや共通部品を作る立場）になると、使う人のコードを直せないので、重ねられる形を用意する意味が出る。最後に一言添える程度にする（ライセンスの都合で自作する、といった事情は足さない）

## 候補：Day 5 の発展と Day 7（未検証。コードでの公平な比較はこれから）
どちらも、Day 1〜6 と同じように、素直な形と分けた形を短いコードで比べてから、入れるか外すかを決める。下は現時点の見立て。

### Day 5 の発展：鍵のサービスがない拠点（Null Object。候補）
- 場面：有人受付の拠点には、鍵のサービスがない。素直に書くと「鍵があるか」の `if` が、暗証番号の発行・取消・日時の変更に入る
- 分けた形：Day 5 でそろえた呼び方のまま、「有人受付」の部品を足す。取消と変更は何もしない。発行は、暗証番号の代わりに「受付でお声がけください」のような入室の案内を返す
- Null Object と呼べる範囲：この部品には、何もしなくてよい操作（取消・変更）と、別の振る舞いが要る操作（発行のときの入室の案内）の両方がある。Null Object に当たるのは前者だけで、後者は「有人受付という別の入室方法」の実装。全部を「何もしない部品」に寄せない。本文では、まず入室方法の一つとして足し、何もしない操作について Null Object の名前を紹介する程度にする
- 減る手間（見立て）：呼ぶ側が拠点の種類を調べずに済む
- 元の形で十分な条件（見立て）：鍵を使う操作が1か所だけなら、`if` 1つで済む
- 確かめること：発行の戻り値（暗証番号）を、メールの文面が直接使っていると、何もしない部品では済まない。戻り値を「入室の案内」にそろえられるか

### Day 5 の発展：発行できたか分からない、という結果（候補）
- 場面：鍵の発行で、応答待ちが時間切れになった。発行済みかどうかは、予約の側からは分からない（Day 6 の最後の判断問題の締め）
- 考えること：メーカーの部品が投げる通信の例外を、「発行されていない」と「分からない」に言い換えるのは、Day 5 の Adapter の役目。「分からない」のあとに何をするか（鍵サービスに問い合わせる、スタッフに知らせる）は、鍵サービスの機能しだいなので、入れるなら範囲を決めてから
- 証明書・TLS・CA の切り分けそのものは、この教材では扱わない

### Day 7：Template Method（候補）
- 場面：月次の処理は、最初は法人への請求書だけ。清掃業者への支払明細などが加わり、どれも「対象を集める → 1件ずつ作って送る → 結果をまとめる」の流れになる。そこへ「1社の宛先の不備で全体が止まった。失敗した相手は飛ばして、最後に一覧で知らせてほしい」という依頼が来る
- 変更前の素直な形：処理ごとに、同じ流れを写して書いてある。依頼のたびに、全部の処理を同じように直す
- 比べる形は2つ。どちらも流れは1か所にあり、同じ依頼（失敗した相手を飛ばして、最後に一覧で知らせる）で比べる
  - (1) 共通の実行処理が流れを持ち、処理ごとの手順（対象を集める・1件処理する・結果をまとめる）を、部品として受け取る形
  - (2) 親クラスが流れを持ち、処理ごとのサブクラスが、同じ3つの手順を埋める形（Template Method）
- 見るところ：今回の依頼では、どちらも直すのは流れの1か所で、変更箇所の数では差が出ないはず。比べるのは、処理ごとの手順をどこに置くか（渡す部品か、サブクラスか）で、読む範囲・試すときに用意するもの・手順どうしが値を受け渡すときの書き方がどう変わるか
- 元の形で十分な条件：比べてから書く。手順が1つしか違わないなら、関数を1つ渡せば足りる、という見立てはある。ただし「違う手順が複数ある」だけでは、(1) でも受け取れるので、Template Method を選ぶ理由にならない
- 発展の候補：親クラスの流れの中で「作るもの（請求書か、支払明細か）」をサブクラスが決める形が、GoF の Factory Method。Day 2 の「予約を組み立てる」とは別物であることを、ここで見せられる
- 別の題材の候補（どちらも未検証）：共用部の清掃費や光熱費を、拠点や部屋に按分する（集める → 割合を出す → 配る → 端数を合わせる、の手順は同じで、割合の出し方だけが違う）。サイトごとに書式が違うページから、同じ項目を取り出す（貸会議室の外の題材）
- 弱いところ：予約の本体ではなく、月次の処理で出る。コードで比べて (1) との差が見えなければ、本編には入れない（「Template Method の形と、部品を渡す形は、この場面では同じ手間で済む」と示す短い補足にとどめる手もある）

## 扱うパターン・扱わないパターン（仮決め）

| パターン | 扱い | 理由・場面 |
|---|---|---|
| Strategy | 本編 Day 1 | 支払い方法 |
| 生成の知識を1か所に集める（単純な Factory） | 本編 Day 2 | 予約を組み立てる |
| State | 本編 Day 3 | 問い合わせ対応（保留を足す）。予約・清掃・申込みでは、操作ごとの形で足りた |
| Observer | 本編 Day 4 | 確定後の清掃の手配と受付スタッフへの通知 |
| Adapter | 本編 Day 5 | 2拠点目の鍵のメーカー |
| Decorator | 本編 Day 6 | Java の入出力で形を読み、HTTP の Interceptor で出会い方を知り、鍵の障害を再現するテストで判断する。今回の業務例では、共通メソッドや既存の仕組みで済む場面が多かったので、依頼から採用する回にはしていない |
| Null Object | Day 5 の発展（候補） | 鍵のサービスがない拠点。コードで確かめてから入れる |
| Template Method | Day 7（候補） | 月次の処理。コードで確かめ、差が出なければ外す |
| Factory Method | Day 7 の発展（候補） | Day 7 が成り立つ場合だけ。単独の回にはしない |
| 依存を外から渡す（DI） | 独立した回にしない | 業務の依頼ではなく、「試すときに何を用意するか」として各回に出る（Day 1：月次請求だけを試す。Day 3：時間の経過を、時刻を固定して試す。Day 4：確定の処理を、清掃や通知の部品なしで試す。Day 6：鍵の障害を、偽の鍵に差し替えて試す）。名前は Day 6 で紹介する。呼び出し側が `RoomKey` を外から受け取っているので、偽の鍵に差し替えられる、という例を使う。処理に使う値を引数で渡す例（Day 3 の今の日時）は、DI の例としては出さない。DI コンテナ（Spring）は、Java・SQL・Spring の教材に任せる |
| Builder | この教材では扱わない | 予約は必須の項目が中心で、省略できる項目が少ない。項目が増えても、入力をまとめた型を渡せば足りる |
| Facade | 候補（未検証） | 月次請求の Excel 出力（セル・書式・列幅の細かい設定を、窓口になるクラスにまとめる）。まずテンプレートに値を流し込む形を考え、次に共通メソッド。それで足りる見込みなので、比べて差が出なければ扱わない。「いくつかの処理をまとめた窓口」一般は、層の分け方の話に近く、アーキテクチャの教材（レイヤー構成）に任せる |
| Singleton | この教材では扱わない | 「オブジェクトとメモリ」で、1つしかないことの性質と事故として扱っている |
| 予約の受付チェックを部品の列にする | この教材では扱わない | チェックを1つ足すだけなら `if` 1行で済む。入口ごとに適用するチェックが大きく違う、という依頼が自然には出ない |
| Composite・Command・Iterator・Visitor・ほか | この題材では扱わない | 貸会議室の予約には、自然な依頼が見当たらない。扱うなら別の題材が要る（Composite は組織や部品表のような階層、Command は操作の取り消しややり直し、など）。別の題材で作る予定は、今は決めていない |

受講者向けには、TOP に「この教材で扱うパターンと、扱わないパターン」を短く載せる（扱わない理由も一言ずつ）。GoF の全23個を網羅する教材ではないことを、最初に伝える。

## 決めること（未決）と、決める時期

### 決まったこと
- 確定は、利用者が行う
- 予約が持つのは、予約したときの料金だけ。延長は別の追加料金
（どちらも「受付と確定の境目」に書いた）
- **Day 1 の3つ目の支払い方法**：円建ての前払い残高（Day 1 の「3つ目の支払い方法」に書いた）
- **教材の形**：本編は、コードを読んで判断する。比較のコードは、実行できる形で用意する
  - Day 1 の初版では、環境構築や実装の演習を、受講の必須手順にしない。演習は、変更箇所を指して理由を言うこと（Day 1 の「受講者への問い」）
  - CI では、比較の前提を確かめる。Day 1 から、両方の形のコードをコンパイルし、確定・取消・延長を同じ入力で呼ぶ
    - 両方の形の結果が一致することに加えて、**仕様から決めた期待値**と合うことを確かめる。両方の形は同じ台帳と同じ式を使うので、共通の誤りは、一致の確認だけでは見つからないため（例：残高 10,000 円から 6,000 円で確定し、取消料 1,000 円で取り消すと、残高は 9,000 円）
    - 前払いの残高不足も、両方の形で確かめる。確定は、予約が仮予約のままで、残高が変わらないこと。延長は、残高と追加料金に加えて、予約の終了時刻が延びていないこと
    - 確かめる場面と期待値は、Day 1 の「3つ目の支払い方法」の表のとおり
  - 本文に載せるコードの抜粋は、できるだけ、この確かめたコードから取り出す。手元で動かしたい人も、同じコードを使える
  - 受講者向けの穴埋めや自動採点は、Day 1 を新人の目線で読んでから判断する
- **データで済ませる依頼の置き場所**：各回の中（「データの変更で済ませる依頼」に書いた）
- **今の `code_design/` の扱い**：公開停止中の本文と旧版（備品申請の Day 1〜6・最終課題、送料の Strategy・Factory の試作）は、新しい本文で置き換える。参考としては残さない（git の履歴には残る）
  - 置き換えは、Day 1 の本文を作る PR で行う。旧版のページ・配布ファイル・演習を消し、新しい TOP と Day 1 を置く。旧版と新しい本文を、同じフォルダに混ぜない
  - **同じ PR で、旧版専用の CI の確認も切り替える**。今の CI は旧版の中身を確かめているので、旧版を消して新しい TOP と Day 1 を置くだけでは、その PR の CI が落ちる
    - 今、旧版を確かめているところ：`pages-build-check.yml` の「ページと図を確認する」（旧版の図 `approval-routing.svg`、Day 1 の折りたたみの文言）、「Java演習を確認する」（備品申請の演習ファイル `exercises/*.java` の実行結果。Java 17）、`.github/code-design-check/check_course.py`（Day 2〜6 と最終課題）
    - 切り替え先：新しい TOP と Day 1 がビルドされることの確認と、決めてある比較のコードの検証（両方の形のコンパイル、結果の一致、仕様から決めた期待値、前払いの残高不足。上の「教材の形」のとおり）。Java は、比較で使った 21 にそろえる
    - 維持するもの：公開停止の確認。`pages-build-check.yml` の「教材の一覧に含まれていない」こと、`jekyll-gh-pages.yml` のビルドの停止（`if: false`）と、成果物・公開後のページに `code_design` が出ていないことの確認
  - 公開は、停止のままにする
  - 旧版を前提にした、開いたままだった issue・PR は、作り直しのため取り下げた（マージしていない）。それぞれに、理由とこの設計メモへのリンクを書いて閉じた。対象は下の表
- **公開の再開**：全部の Day がそろってから（2026-12-16 に決定）

### 比較を進めながら決める
1. **言葉とクラス名**：`reserve`（予約の受付）・`confirm`（確定）・`cancel`（取消）・`extend`（延長）と、状態の名前。回をまたいで食い違わないように、比較を作りながらこのメモに足す
   - Day 1 で決めた名前：呼び出し側は `ReservationService`（`confirm`・`cancel`・`extend`）、部品を組み立てる場所は `AppSetup`、予約の状態は `ReservationStatus`（`TENTATIVE`・`CONFIRMED`・`CANCELLED`）。Day 4 も、この名前にそろえた。Day 5 の比較のコードにある `Status` は、本文にするときに `ReservationStatus` にそろえる
   - Day 3 で決めた名前：受け持つのは `InquiryService`（`customerMail`・`staffReply`・`timePassed`・`hold`・`release`）、問い合わせの状態は `InquiryStatus`（`NOT_STARTED`・`IN_PROGRESS`・`WAITING_CUSTOMER`・`ON_HOLD`・`CLOSED`）
   - Day 4 で決めた名前：受け手の決まりは `ReservationListener`（`confirmed`・`cancelled`）、受け手は `MailSender`・`CleaningArranger`・`FrontDeskNotifier`・`CalendarUpdater`、保存のあとの処理を動かすのは `afterwards`
   - Day 5 にある、コンパイルでの検出の話は、その回を作るときに、本文に入れるかを見直す（Day 3・Day 4 は、足し忘れたときに起きることだけを書いた）
   - Day 5 の `RoomKeys.forSite` は、Day 5 を作るときに見直す（Day 1 では、選ぶためだけのクラスをやめた）

### 本文に着手する前に決める
すべて決まった（上の「決まったこと」）。

### 旧版を前提にした issue・PR（2026-12-15 に取り下げて閉じた。PR のブランチは残してある）

| 番号 | 内容 | 扱い |
|---|---|---|
| PR #244／issue #243 | 配布手順を直し、JDK 21 にそろえる | 取り下げる。新しい本文は、環境構築を受講の必須手順にしない。比較のコードの動かし方は、Day 1 の本文の issue で決める |
| PR #248／issue #247 | Day 1 を「承認先を決めるメソッドを、どのクラスに置く？」に組み直す | 取り下げる（備品申請の旧版が前提） |
| issue #250 | Day 1「Strategy ― 送料の計算方法を差し替える」を試作する | 取り下げる（送料の題材は外した。「検討して外した題材」を参照） |
| PR #253／issue #252 | Day 2「Factory ― 送料の部品を、設定を使って組み立てる」を作る | 取り下げる（同上） |
| issue #249 | レイアウトを既存教材にそろえる | レイアウトの要件を、Day 1 の本文の issue（#274）に引き継いでから閉じた（新しい本文を、最初から既存教材のレイアウトで作る） |

旧版の全体設計の issue #239 は、すでに閉じている。

## 検討して外した題材（経緯）
- 送料の `switch`（通販）：1行で直せるので、Strategy にするとクラスと読む場所が増えるだけに見える。`forMethod` が最初から部品を作っているので、Factory の回が引数の比較で終わる
- 取引先ごとの注文ファイルの取り込み：取引先ごとのクラス（Template Method）で足りる。「読み方は B 社、品番は C 社」のような組み合わせの会社は作り話になり、あっても D 社用のクラスを用意すれば済む
- 一覧の出力形式（CSV・Excel・PDF）：共通の `DownloadService` に `switch` を1つ置けば、形式を足しても画面は開かない。形式ごとの設定が育ったあとに減るのは「読む範囲」と「作るときに渡すもの」だけで、`switch` を残したまま形式ごとのクラスに分けても同じ利点が得られる。操作が「書き出す」の1つしかないので、Strategy の題材としては弱い
- 経費精算（第二候補）：Template Method と State は自然だが、Observer の受け手が少なく、Adapter は会計ソフトの乗り換えが来るまで出ない

- Decorator を自分で書いて採用する題材（Day 6 を決めるまでに比べたもの）：鍵サービスの計測・失敗したらやり直す（通り道が1か所にあり、そこに書けば済む）、メールの宛先を環境で差し替える・ログインの失敗回数で止める・部署ごとに見えるマスタを変える（設定、認証の基盤、ビューで済む）、通知の送り先や料金の加算を重ねる（リストで順に呼べば済む）、API のトークンを付ける（共通メソッドか Interceptor で済む）、表のライブラリの入力部品（差し込み口に部品を入れる形で、Strategy と同じ側）、CSV のバイト数を数える部品の自作（標準の部品で数えられる。メモリにためる形でも済む）。残したのは、Java の入出力・HTTP の Interceptor・障害を再現するテストの3つ

## 次にやること

### 進め方（本文に着手するのは、本編6回の比較がそろってから）
- 比較の段階：1回ごとに、素直な形と分けた形の短いコードを作って比べる。差が見えたら、このメモの「状況」とその回の節を直す。差が見えなければ、題材を変えるか、その回を外す。この段階では、`code_design/` の本文には手を付けない
- 本文の段階：本編6回（Day 1〜6）の比較がそろい、本文に着手する前に決めることが決まってから、本文に着手する（2026-12-15 に、すべて決まった）。回をまたぐ前提（受付と確定の境目、言葉とクラス名）が、あとの回の比較で変わることがあるため、差が見えた回から順に本文にすることはしない
- 本文は、Day 1 を先に仕上げ、受講者の目線で読んでから、残りの回に展開する
- 候補（Day 5 の発展・Day 7）の比較は、本編6回のあとに行う。本文の着手は、候補の結果を待たない。候補は、入れると決まってから本文にする

### 順番
本編6回（Day 1〜6）の比較はそろった。

旧版の置き換えと、TOP・Day 1 の本文は作った（[Issue #274](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/274)）。

Day 2 の本文も作った（[Issue #276](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/276)）。公開を再開する条件は、「全部の Day がそろってから」に決まった。

Day 3 の本文も作った（[Issue #287](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/287)）。

Day 4 の本文も作った（[Issue #293](https://github.com/kj-saito-com/kj-saito-com.github.io/issues/293)）。

1. 受講者の目線で読み、直すところと、受講者向けの穴埋めや自動採点が要るかを決める（まだ決めていない）
2. 残りの回（Day 5・6）の本文に展開する
3. Day 5 の発展（Null Object、発行できたか分からない結果）、Day 7（Template Method）、Facade（月次請求の Excel 出力）を同じやり方で比べ、入れるか外すかを決める（1・2 と並行でよい）
