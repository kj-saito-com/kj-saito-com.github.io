---
layout: default
title: "Day 6: いくつあり、誰と共有しているか：シングルトンと状態 - 解答例"
---
# Day 6: いくつあり、誰と共有しているか：シングルトンと状態 - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：ほかの会員の情報が出ないようにする

### 予想と実行結果

1. 3行目は `佐藤さんの画面：鈴木さんの注文（ノート）を、大阪へお届けします`、4行目は `鈴木さんの画面：鈴木さんの注文（ペン）を、大阪へお届けします` です。
2. `OrderScreen` は **2つ**、`OrderService` は **1つ**、`Member` は **2つ** です。

**書けていればよいこと**：予想は外れていてかまいません。「画面が2つあるので、サービスも別々だと思っていた」「サービスが1つなのは分かっていたが、`member` も1つになるとは思わなかった」のように、**いくつあると思っていたか** と、図6-1 のどこが違ったかが書けていれば完了です。

### 4節の `ThreadMain`

1. 「同時に」は、ふつうは間違った案内が出ます。「1人ずつ順に」は、0回です。佐藤さんの処理がすべて終わってから鈴木さんの処理を始めるので、`start` と `finish` の間に、ほかの人が入らないからです。
2. 「同時に」の回数は、ふつう、動かすたびに変わります。どこまで進んだところで、ほかのスレッドが割り込むかが変わるからです。3回とも0回だった人も、コードが正しいとは言えません。割り込まれても、`finish` が終わったあとなら、間違いにはなりません。0回は、「今回は、間違った案内が出なかった」ことしか表していません。

### 書き換える前の問い

1. 1人で使っている間は、`member` に入っているのが、**いつも自分** だからです。2人目が、1人目の「画面を開く」と「注文ボタンを押す」の間に画面を開いたときに、初めて混ざります。
2. **正しくなりません。** `synchronized` で待たせるのは、1つのメソッドが動いている間だけです。佐藤さんの `start` が終わってから、佐藤さんの `finish` が始まるまでの間は、誰でも `start` を呼べます。`Exercise1Main` は、もともとメソッドを1つずつ順に呼んでいるので、結果は変わりません。

### `OrderService.java` の `start` と `finish`

`member` フィールドは消します。

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/OrderService.java -->
```java
    /** 会員の注文の受付を始め、画面の見出しを返す。 */
    public String start(Member member) {
        return member.name() + "さんの注文画面";
    }

    /** 注文を受け付け、お届けの案内を返す。 */
    public String finish(Member member, String productName) {
        return member.name() + "さんの注文（" + productName + "）を、" + member.address() + "へお届けします";
    }
```

### `OrderScreen.java` の `order`

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/OrderScreen.java -->
```java
    /** 注文ボタンを押す（先に画面を開いているものとする）。お届けの案内を返す。 */
    public String order(String productName) {
        return service.finish(member, productName);
    }
```

直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
佐藤さんの画面：佐藤さんの注文画面
鈴木さんの画面：鈴木さんの注文画面
佐藤さんの画面：佐藤さんの注文（ノート）を、東京へお届けします
鈴木さんの画面：鈴木さんの注文（ペン）を、大阪へお届けします
```

`ThreadMain` は、何度動かしても、「同時に」も「1人ずつ順に」も0回になります。

### 最後の問い

**`OrderService` から、会員を入れるフィールドがなくなったこと** を確かめたからです。会員は引数で受け取るので、`finish` を呼んでいる間、ほかのスレッドが付け替えられる矢印がありません。どこで割り込まれても、結果は変わりません。「0回だった」だけでは、今回たまたま間違いが出なかったのか、どこで割り込まれても間違わないのかを、区別できません。

**解説**

- 雛形でも、`1人だけが使うなら、その会員の案内が出る` と `1人ずつ順に使うなら、それぞれの会員の案内が出る` は、最初から緑でした。共有の間違いを見つけるには、**2人が交互に使うテスト** が必要です。
- `order` の中で、`finish` の直前にもう一度 `start(member)` を呼ぶと、`Exercise1Main` の結果は正しくなります。しかし、同時に呼ばれると、その2行の間に、ほかの人の `start` が入ることがあります。`OrderService のフィールドは、INSTANCE だけ` のテストは、この直し方では赤のままです。
- `getInstance` で毎回 `new` しても、会員は混ざらなくなります。この演習では、1つのものを安全に使う練習のために、実体は1つのままにしました。会員をフィールドに持たないようにすれば、`OrderService` は、1つでも、たくさんあっても、同じように動きます。

## 演習2：Spring の Bean でも確かめる

### 予想と実行結果

<!-- code-check: skip 実行結果 -->
```
佐藤さんの画面：佐藤さん、この内容で送りますか：ノートはいつ届きますか
鈴木さんの画面：鈴木さん、この内容で送りますか：ペンを返品したいです
佐藤さんの画面：鈴木さんの問い合わせを受け付けました：ペンを返品したいです
鈴木さんの画面：鈴木さんの問い合わせを受け付けました：ペンを返品したいです
```

`InquiryService` の実体は **1つ** です。`getBean` を2回呼んでいますが、Spring は、何も指定しなければ、Bean の定義ごとに1つを使い回すので、どちらも同じ実体が返ります。`static` も `getInstance` もないので、`InquiryService` のクラスだけを見ても、1つを使い回していることは分かりません。

佐藤さんの問い合わせは、どこにも受け付けられず、鈴木さんの問い合わせが2回受け付けられています。

### 書き換える前の問い

**`InquiryScreen`** に置きます。確認した内容は、確認ボタンから送信ボタンまで、利用者ごとに覚えておくものだからです。`InquiryScreen` は、会員が画面を開くたびに1つ作るので、ほかの人と共有しません。

### `InquiryService.java`

2つのフィールドは消します。

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/InquiryService.java -->
```java
    /** 確認画面に出す文を返す。 */
    public String confirm(Member member, String text) {
        return member.name() + "さん、この内容で送りますか：" + text;
    }

    /** 問い合わせを受け付け、受付の結果を返す。 */
    public String send(Member member, String text) {
        return member.name() + "さんの問い合わせを受け付けました：" + text;
    }
```

### `InquiryScreen.java`

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/InquiryScreen.java -->
```java
    private final InquiryService service;
    private final Member member;
    private String text;   // この画面で最後に確認した内容

    public InquiryScreen(InquiryService service, Member member) {
        this.service = service;
        this.member = member;
    }

    /** 確認ボタンを押す。確認画面に出す文を返す。 */
    public String confirm(String text) {
        this.text = text;
        return service.confirm(member, text);
    }

    /** 送信ボタンを押す（先に確認ボタンを押しているものとする）。受付の結果を返す。 */
    public String send() {
        return service.send(member, text);
    }
```

**解説**

- 演習1では、会員はもともと画面が持っていたので、渡すだけで直りました。演習2の `text` は、サービスだけが持っていたので、**置く場所を、サービスから画面へ移しました**。
- `InquiryScreen` の `text` は、あとから変わるフィールドです。それでも困らないのは、画面が利用者ごとに1つだからです。フィールドに状態を持つことが悪いのではなく、**みんなで使うものに、利用者ごとの状態を持つこと** が問題です。
- `text` を `static` にすると、クラスに1つになるので、`2人が続けて確認しても、それぞれの問い合わせを受け付ける` が赤になります。

## 演習3：どこまで共有しているかを読む

| | 表示される値 | 理由 |
|---|---|---|
| (a) | `1` | `count` は、実体ごとに1つ。`a1` で2人数えても、`a2` の `count` は 0 のまま |
| (b) | `3` | `static` の `count` は、クラスに1つ。`b1` と `b2` は別の実体だが、同じ `count` に足している |
| (c) | `2` | `EnumDesk.MAIN` は、いつも同じ1つの実体。`c1` と `c2` は、同じ実体を指しているので、`count` も1つ |
| (d) | `600` | `prices` は、実体 `d` に1つ。1回目に入れた 100 と 200 が残っていて、300 と一緒に足される。`final` でも、リストの中身は増える |
| (e) | `300` | `prices` は、`sum` を呼ぶたびに新しく作る。1回目のリストは、2回目では使わない |
| (f) | `15` | 東の窓口も西の窓口も、10 を読んでいる。西が書いた 15 が、東の書いた 13 を上書きし、東の3人が消える。正しくは 18 |

(c) の最後の行まで実行したときの図は、次のとおりです。

<!-- code-check: skip 図を文字で書いたもの -->
```
c1 → EnumDesk.MAIN（count は 2）
c2 → EnumDesk.MAIN（c1 と同じ実体）
```

**最後の問い**：使ってよいのは `LocalCalculator` です。フィールドがなく、`prices` も `total` も、呼び出しごとに別々だからです。`FieldCalculator` は、前に計算した金額が残るので、次の計算の合計に混ざります。

**解説**

- (d) は、同じ実体で2回目の計算をしたときに、初めて間違います。1回だけ呼ぶテストでは、正しく見えます。
- (a) と (c) は、どちらもふつうのフィールドで数えています。結果が違うのは、実体の数が違うからです。フィールドを誰と共有しているかは、**実体がいくつあるか** で決まります。
