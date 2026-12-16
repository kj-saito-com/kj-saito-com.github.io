---
layout: default
title: "Day 3: 社内で確認している間、問い合わせを保留にする"
---
# Day 3: 社内で確認している間、問い合わせを保留にする

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 同じ入力でも、今の状態によって、することが変わる。状態と入力の表にすると、全体が見える
2. 表を、入力ごとにまとめるか、状態ごとにまとめるかで、変更のときに開く場所と、読みやすいところが変わる
3. どちらを選ぶかは、何を調べることが多いかと、これから何が増えそうかで考える
</div>

## この日のゴール

- 状態を一つ増やす依頼を読んで、どのファイルのどこを直すかを指せる
- 2つの形のどちらを選ぶかを、調べたいことや、これから増えそうなものを理由にして説明できる

コードは、読むだけで進められます。答えを書くための紙かメモ帳を、用意してください。

## 1. 最初にあるもの：問い合わせ対応

貸会議室では、予約についての問い合わせをメールで受けて、スタッフが返信しています。問い合わせには、4つの状態があります。

<!-- code-check: examples/day3/1-four-states/rental/InquiryStatus.java -->
```java
public enum InquiryStatus {
    // 未対応：まだ、だれも返信していない
    NOT_STARTED,
    // 対応中：スタッフが、返信の用意をしている
    IN_PROGRESS,
    // お客さんの返信待ち：スタッフが返信して、お客さんの返事を待っている
    WAITING_CUSTOMER,
    // 完了：対応が終わった
    CLOSED
}
```

問い合わせに対して起きること（入力）は、3つです。

- お客さんのメールが届く
- スタッフが返信する
- 時間がたつ

どの入力も、問い合わせがどの状態のときにも届きます。何をするかは、今の状態によって変わります。

| 状態 | お客さんのメールが届く | スタッフが返信する | 時間がたつ |
|---|---|---|---|
| 未対応 | 追記するだけ | 担当を自分にして送り、返信待ちへ | 1日で、責任者に一度だけ知らせる |
| 対応中 | 追記して、担当に知らせる | 送って、返信待ちへ | 2日で、担当に一度だけ催促する |
| お客さんの返信待ち | 追記して対応中に戻し、担当に知らせる | 送る（追伸。返信待ちのまま） | 7日で、完了にする |
| 完了 | 完了から7日たつ前なら、追記して再開（対応中へ）し、担当に知らせる。7日ちょうどからは、新しい問い合わせを起こす | できない（例外） | 何もしない |

「追記する」は、問い合わせの記録に、やり取りを書き加えることです。「担当」は、その問い合わせを受け持つスタッフです。未対応の間は、担当がいません。

### 日数の数え方

日数の数え方は、どの状態も同じです。**その状態になってから** 数え、ちょうどの時刻を含みます。たとえば、4月1日の10時に未対応になった問い合わせは、4月2日の10時から「1日たった」ことになります。知らせるのは、その状態にいる間に一度だけです。

そのために、問い合わせ（`Inquiry`）は、「今の状態になった日時」（`statusSince`）と、「この状態で知らせたか」（`notified`）を持っています。

<!-- code-check: examples/day3/1-four-states/rental/Inquiry.java -->
```java
// 状態を変える。日時を覚え直し、「知らせたか」を戻す
public void changeStatus(InquiryStatus next, LocalDateTime at) {
    status = next;
    statusSince = at;
    notified = false;
}
```

<!-- code-check: examples/day3/1-four-states/rental/Inquiry.java -->
```java
// 今の状態になってから、days 日（ちょうどを含む）たったか
public boolean hasPassed(int days, LocalDateTime now) {
    return !now.isBefore(statusSince.plusDays(days));
}
```

状態を変えるときは、いつも `changeStatus` を使います。だから、状態が変わるたびに、日数は初めから数え直しになります。

`now` は今の日時です。定期的な見回りの処理が、今の日時を渡して呼び出します。Day 2 では、部品の中で `LocalDateTime.now()` を呼びました。今回は「7日たったか」などを確かめたいので、日時を外から渡して、決まった日時で試せるようにしています。お客さんのメールには、メールを受信した日時を使います。

## 2. 同じ仕様を、2つの形で読む

1節「最初にあるもの：問い合わせ対応」の表を、2つの形で書きました。どちらも、同じ入力には同じ結果になります。それぞれ、コードの一部を載せます。**お客さんの返信待ちのときに、メールが届いたときの処理** は、両方のコードに出てくるので、見比べてみてください。

### 入力ごとに、switch で分ける形

`InquiryService` に、入力ごとのメソッドが3つあります。それぞれの中で、状態を `switch` で分けます。お客さんのメールが届いたときのメソッド `customerMail` は、次のとおりです。

<!-- code-check: examples/day3/1-four-states/rental/switchform/InquiryService.java -->
```java
// お客さんのメールが届いたとき
public void customerMail(Inquiry q, Mail mail) {
    switch (q.status()) {
        // メールが届く：追記するだけ
        case NOT_STARTED -> q.append(mail.body(), mail.receivedAt());
        // メールが届く：追記して、担当に知らせる
        case IN_PROGRESS -> {
            q.append(mail.body(), mail.receivedAt());
            notifier.toAssignee(q, "お客さんから追加の連絡");
        }
        // メールが届く：追記して対応中に戻し、担当に知らせる
        case WAITING_CUSTOMER -> {
            q.append(mail.body(), mail.receivedAt());
            q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
            notifier.toAssignee(q, "お客さんから返信");
        }
        // メールが届く：7日たつ前なら再開し、7日からは新しい問い合わせを起こす
        case CLOSED -> {
            if (q.hasPassed(7, mail.receivedAt())) {
                inquiries.save(new Inquiry(mail));
            } else {
                q.append(mail.body(), mail.receivedAt());
                q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
                notifier.toAssignee(q, "完了した問い合わせに、お客さんから連絡");
            }
        }
    }
}
```

| 名前 | 何を表すか |
|---|---|
| `q` | 問い合わせ |
| `mail` | 届いたメール。`body()` は本文、`receivedAt()` は受信した日時 |
| `notifier` | 社内に知らせる部品。`toAssignee` は、担当に知らせる |
| `inquiries` | 問い合わせの保存先 |

残りの2つのメソッドも、同じように状態を `switch` で分けています。

- `staffReply`：スタッフが返信するとき
- `timePassed`：時間がたったとき

全部を読みたいときは、[`switchform` の `InquiryService.java`]({{ site.examples_url }}/day3/1-four-states/rental/switchform/InquiryService.java) を開いてください。

### 状態ごとに、クラスにまとめる形

こちらは、状態ごとにクラスを作り、その状態のときの動作を、3つともそこに書きます。お客さんの返信待ちのクラス `WaitingCustomer` は、次のとおりです。

<!-- code-check: examples/day3/1-four-states/rental/state/WaitingCustomer.java -->
```java
public class WaitingCustomer implements InquiryState {
    // 社内に知らせる部品
    private final Notifier notifier;
    // お客さんにメールを送る部品
    private final Outbox outbox;

    public WaitingCustomer(Notifier notifier, Outbox outbox) {
        this.notifier = notifier;
        this.outbox = outbox;
    }

    // メールが届く：追記して対応中に戻し、担当に知らせる
    @Override
    public void customerMail(Inquiry q, Mail mail) {
        q.append(mail.body(), mail.receivedAt());
        q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
        notifier.toAssignee(q, "お客さんから返信");
    }

    // 返信する：追伸として送る。返信待ちのまま
    @Override
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        outbox.send(q, text);
        q.append(text, now);
    }

    // 時間がたつ：7日で、完了にする
    @Override
    public void timePassed(Inquiry q, LocalDateTime now) {
        if (q.hasPassed(7, now)) {
            q.changeStatus(InquiryStatus.CLOSED, now);
        }
    }
}
```

`implements InquiryState` の `InquiryState` は、3つの入力に答えるメソッドを決めたインターフェースです。どの状態のクラスも、この3つのメソッドを持ちます。`outbox` は、お客さんにメールを送る部品です。

部品は、`AppSetup` で組み立てます。

<!-- code-check: examples/day3/1-four-states/rental/state/AppSetup.java -->
```java
// 部品を組み立てる
public static InquiryService create(Notifier notifier, Outbox outbox, InquiryRepository inquiries) {
    // 状態と、その状態の動作をまとめた部品の対応
    return new InquiryService(Map.of(
            InquiryStatus.NOT_STARTED, new NotStarted(notifier, outbox),
            InquiryStatus.IN_PROGRESS, new InProgress(notifier, outbox),
            InquiryStatus.WAITING_CUSTOMER, new WaitingCustomer(notifier, outbox),
            InquiryStatus.CLOSED, new Closed(notifier, inquiries)));
}
```

状態と、その状態のクラスの対応は、この組み立てる場所に **一度だけ** 書きます。

残りのコードは、次のとおりです。

| ファイル | 中身 |
|---|---|
| [`NotStarted`]({{ site.examples_url }}/day3/1-four-states/rental/state/NotStarted.java)・[`InProgress`]({{ site.examples_url }}/day3/1-four-states/rental/state/InProgress.java)・[`Closed`]({{ site.examples_url }}/day3/1-four-states/rental/state/Closed.java) | 未対応・対応中・完了のときの動作。`WaitingCustomer` と同じように、3つのメソッドを持つ |
| [`InquiryService`]({{ site.examples_url }}/day3/1-four-states/rental/state/InquiryService.java) | 入力を受け取る場所。今の状態のクラスを `Map` から取り出して、処理を任せる |

`InquiryService` の `customerMail` ですることは、`states.get(q.status()).customerMail(q, mail)` の1行だけです。`states` が、`AppSetup` で書いた `Map` です。Day 1 で、支払い方法から部品を選んだのと同じ書き方です。

## 3. 依頼：社内で確認している間は、保留にしたい

次の依頼が来ました。

> 社内で確認している間は、問い合わせを保留にしたい。保留中にも、お客さんのメールは届く。

保留にできるのは、対応中のときだけです。保留を解くと、対応中に戻ります。保留中の動作は、次のように決まりました。

| 状態 | お客さんのメールが届く | スタッフが返信する | 時間がたつ |
|---|---|---|---|
| 保留 | 追記して、担当に知らせる。保留のまま | 送って、返信待ちへ | 3日で、担当に一度だけ知らせる |

入力は3つのままで、状態が一つ増えます。

## 4. 問い1：「保留」を足すとき、どこを直すか

保留を足すとします。`switch` の形と、クラスにまとめる形の **それぞれについて**、次の2つを書いてください。コードを正しく書く必要はありません。

- どのファイルを開くか。新しく作るファイルはあるか
- そのファイルの、どこを直すか

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、保留を足したあとのコード</summary>

**どちらの形でも要る変更**

- `InquiryStatus` に、`ON_HOLD` を足す
- `InquiryService` に、保留にする操作 `hold` と、保留を解く操作 `release` を足す

<!-- code-check: examples/day3/2-on-hold/rental/state/InquiryService.java -->
```java
// 対応中の問い合わせを、保留にする
public void hold(Inquiry q, LocalDateTime now) {
    // 対応中でなければ、例外を投げて止まる
    requireStatus(q, InquiryStatus.IN_PROGRESS);
    q.changeStatus(InquiryStatus.ON_HOLD, now);
}
```

<!-- code-check: examples/day3/2-on-hold/rental/state/InquiryService.java -->
```java
// 保留を解いて、対応中に戻す
public void release(Inquiry q, LocalDateTime now) {
    // 保留でなければ、例外を投げて止まる
    requireStatus(q, InquiryStatus.ON_HOLD);
    q.changeStatus(InquiryStatus.IN_PROGRESS, now);
}
```

`requireStatus` は、状態が違えば例外を投げるメソッドで、これも一緒に足します。3つのメソッドは、2つの形でまったく同じです。

保留にする・解く操作は、状態ごとのクラスには入れませんでした。状態を確かめて切り替えるだけで、状態ごとに違う動作がないからです。これはこの例での判断で、決まりではありません。

保留を解くと、対応中の「2日で催促」は、**保留を解いた日時から** 数え直します。「その状態になってから」という数え方を、そのまま当てはめています。

**`switch` の形で直すところ**

`InquiryService` の3つのメソッドに、`case` を1つずつ足します。

お客さんのメールが届いたとき（`customerMail`）：

<!-- code-check: examples/day3/2-on-hold/rental/switchform/InquiryService.java -->
```java
// 足す
// メールが届く：追記して、担当に知らせる。保留のまま
case ON_HOLD -> {
    q.append(mail.body(), mail.receivedAt());
    notifier.toAssignee(q, "保留中にお客さんから連絡");
}
```

スタッフが返信するとき（`staffReply`）：

<!-- code-check: examples/day3/2-on-hold/rental/switchform/InquiryService.java -->
```java
// 足す
// 返信する：送って、返信待ちへ
case ON_HOLD -> {
    outbox.send(q, text);
    q.append(text, now);
    q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
}
```

時間がたったとき（`timePassed`）：

<!-- code-check: examples/day3/2-on-hold/rental/switchform/InquiryService.java -->
```java
// 足す
// 時間がたつ：3日で、担当に一度だけ知らせる
case ON_HOLD -> {
    if (!q.notified() && q.hasPassed(3, now)) {
        notifier.toAssignee(q, "保留にしてから3日たった");
        q.markNotified();
    }
}
```

**クラスにまとめる形で直すところ**

保留のクラス `OnHold` を、新しく作ります。

<!-- code-check: examples/day3/2-on-hold/rental/state/OnHold.java -->
```java
public class OnHold implements InquiryState {
    // 社内に知らせる部品
    private final Notifier notifier;
    // お客さんにメールを送る部品
    private final Outbox outbox;

    public OnHold(Notifier notifier, Outbox outbox) {
        this.notifier = notifier;
        this.outbox = outbox;
    }

    // メールが届く：追記して、担当に知らせる。保留のまま
    @Override
    public void customerMail(Inquiry q, Mail mail) {
        q.append(mail.body(), mail.receivedAt());
        notifier.toAssignee(q, "保留中にお客さんから連絡");
    }

    // 返信する：送って、返信待ちへ
    @Override
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        outbox.send(q, text);
        q.append(text, now);
        q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
    }

    // 時間がたつ：3日で、担当に一度だけ知らせる
    @Override
    public void timePassed(Inquiry q, LocalDateTime now) {
        if (!q.notified() && q.hasPassed(3, now)) {
            notifier.toAssignee(q, "保留にしてから3日たった");
            q.markNotified();
        }
    }
}
```

そして `AppSetup` を開き、登録の1行を足します。

<!-- code-check: examples/day3/2-on-hold/rental/state/AppSetup.java -->
```java
// 部品を組み立てる
public static InquiryService create(Notifier notifier, Outbox outbox, InquiryRepository inquiries) {
    // 状態と、その状態の動作をまとめた部品の対応
    return new InquiryService(Map.of(
            InquiryStatus.NOT_STARTED, new NotStarted(notifier, outbox),
            InquiryStatus.IN_PROGRESS, new InProgress(notifier, outbox),
            InquiryStatus.WAITING_CUSTOMER, new WaitingCustomer(notifier, outbox),
            // 足す（登録の1行）
            InquiryStatus.ON_HOLD, new OnHold(notifier, outbox),
            InquiryStatus.CLOSED, new Closed(notifier, inquiries)));
}
```

**並べて比べる**

| | `switch` の形 | クラスにまとめる形 |
|---|---|---|
| 保留中の動作 | `InquiryService` の3つのメソッドに、`case` を1つずつ（3か所） | `OnHold` を新しく作る |
| 部品の登録 | なし（`case` がそのまま登録になる） | `AppSetup` の1行 |
| 保留にする・解く操作 | `InquiryService` に足す | `InquiryService` に足す |
| ほかの状態の動作 | 同じメソッドの中に足すので、3つのメソッドを開く | 開かない |
| 保留中に何が起きるかを読む場所 | 3つのメソッドの `case ON_HOLD` | `OnHold` の1か所 |

書く処理の中身は、どちらも同じです。違うのは、それが3つのメソッドに分かれるか、1つのクラスにまとまるかです。

**足し忘れたときは、どうなるか**

- `switch` の形：`customerMail` の `case` を足し忘れると、コンパイルも実行も通り、保留中に届いたメールが、追記されずに消えます
- クラスにまとめる形：`AppSetup` の登録を忘れると、コンパイルは通り、保留中の問い合わせに最初の入力が来たところで、例外になります

</details>

## 5. 問い2：お客さんのメールが届いたときの動きを、どこで読むか

今度は、コードを直すのではなく、調べる場合を考えます。お客さんのメールの扱いを見直すことになり、**「お客さんのメールが届いたら、状態ごとにどうなるか」** を、全部の状態について調べたいとします。

次の2つを書いてください。

- `switch` の形と、クラスにまとめる形で、それぞれどこを読むか
- このシステムを受け持つとしたら、自分ならどちらの形を選ぶか。その理由は何か

<details markdown="1">
<summary>自分の答えを書いたら開く：解答例と、選び方の例</summary>

**読むところ**

| 調べたいこと | `switch` の形 | クラスにまとめる形 |
|---|---|---|
| お客さんのメールが届いたら、状態ごとにどうなるか | `customerMail` の1か所 | 状態の数だけ、クラスを開く（保留を足したあとなら、5つ） |
| 保留中に、何が起きるか（問い1） | 3つのメソッドから `case ON_HOLD` を拾う | `OnHold` の1か所 |

問い1とは、読みやすさが **逆になりました**。

1節「最初にあるもの：問い合わせ対応」の表で考えると、`switch` の形は、表の **列**（入力）ごとにまとめています。クラスにまとめる形は、表の **行**（状態）ごとにまとめています。列を読みたいときは `switch` の形が、行を読みたいときはクラスにまとめる形が、1か所で済みます。

**どちらを選ぶか**

正解は一つではありません。次のどれかを理由にできていれば十分です。

- 「状態ごとに何が起きるか」と「入力ごとに何が起きるか」の、どちらを調べることが多いか
- これから、状態と入力のどちらが増えそうか

たとえば、次のように書けます。

- 「保留中に届いたメールは、どうなるのか」のように、状態を決めて聞かれることが多い。状態は、これからも増えそうだ。だから、クラスにまとめる形を選ぶ
- 状態は、この5つで当分変わらない。「電話を受けた」のような入力のほうが増えそうだ。だから、`switch` の形のままにする

「`switch` が長くなるから」だけでは、理由として足りません。何を調べるとき、何を足すときに楽になるのかまで書けているか、見直してください。

</details>

## 6. この形の名前

状態ごとにクラスにまとめた形は、**State**（ステート）と呼ばれるデザインパターンです。State は「状態」という意味の英語です。次の3つの役でできています。

| 役 | 今回のコード |
|---|---|
| どの状態も答える入力を決めるもの | `InquiryState` インターフェース |
| 状態ごとの動作を持つもの | `NotStarted`・`InProgress`・`WaitingCustomer` など |
| 今の状態のクラスに、処理を任せるもの | `InquiryService` |

コードの形は、Day 1 の Strategy とよく似ています。どちらも、共通の呼び方を決めて、選ばれたクラスに処理を任せます。違うのは、何のために差し替えるかです。

- Day 1 の支払い方法は、受付のときに選んだら、その予約では変わらない
- 今回の状態は、入力が来るたびに変わることがある。次の状態に変えるのも、状態ごとのクラスの仕事に入っている。たとえば `WaitingCustomer` は、メールが届くと、問い合わせを対応中に変える

## 7. 元の形で十分な条件

**「状態が増えたら、この形にする」ではありません。** 次のような場合は、状態ごとのクラスに分けなくても十分です。

- **操作のほとんどが、特定の状態でしか起きない**：状態と入力の表を作ると、マスの多くが「できない」になる場合です。予約の状態（仮予約・確定・取消）が、この例です。確定できるのは仮予約だけ、延長できるのは確定した予約だけです。状態の列と、操作ごとの確認で足りるので、Day 1 の `ReservationService` は、操作ごとに状態を確かめる形のままにします
- **入力の種類が増えていく見込みがある**：`switch` の形なら、メソッドを一つ足せば済みます

問い合わせ対応では、3つの入力が、ほぼどの状態にも届き、状態ごとにすることが違いました。だから、状態ごとにまとめる意味がありました。

分ける前に、**データの扱いだけで済まないか** も考えます。たとえば、次の依頼が来たとします。

> 問い合わせの一覧で、保留中の問い合わせは、下のほうに出したい。

これは、一覧を取り出す SQL の並べ替え（`ORDER BY`）を直せば済みます。どちらの形でも、状態ごとの動作のコードには関わりません。状態の名前が出てくる依頼でも、状態ごとの **動作** が変わるとは限りません。

## 8. 完了チェックとまとめ

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 問い1：2つの形のそれぞれについて、開くファイルと直すところを書いた
- 問い2：2つの形で読むところと、自分が選ぶ形を、理由と一緒に書いた
- 解答例と違っていたところを見直した
</div>

- State の形だと、ある状態での動作が、1つのクラスにまとまる。状態を増やすときは、動作をそのクラスに書き、状態の名前と部品の登録を足す
- `switch` の形だと、ある入力での動作が、1つのメソッドにまとまる。入力を増やすときは、メソッドを一つ足せば済む
- 操作のほとんどが特定の状態でしか起きないなら、操作ごとに状態を確かめるだけで足りる

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

<div class="callout" markdown="1">
**手元で動かしたい人へ（任意）**：このページのコードは、[GitHub の `code_design/examples/day3`]({{ site.examples_url }}/day3) に、動く形で置いてあります。JDK 21（Java の開発に使うソフト）があれば、そのフォルダで次を実行できます。

```
cd 2-on-hold
javac -encoding UTF-8 -d out Day3Check.java
java -cp out Day3Check
```

2つの形に同じ入力を渡して、知らせた記録や問い合わせの状態が仕様どおりになるかを確かめます。日数の境目は、ちょうどの時刻と、その1分前の両方で確かめます。最後に「すべて OK」と出れば成功です。
</div>
