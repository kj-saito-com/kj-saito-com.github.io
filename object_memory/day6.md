---
layout: default
title: "Day 6: いくつあり、誰と共有しているか：シングルトンと状態"
---
# Day 6: いくつあり、誰と共有しているか：シングルトンと状態

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 1つのものをみんなで使うときは、**そのフィールドに何を入れてよいか** を先に考える
2. 状態は、使う範囲に合わせて置く。**1回の呼び出しの間だけ** なら引数とローカル変数、**利用者ごと** なら利用者ごとの実体、**みんなで使う** なら1つの実体
3. Web アプリでは、いくつもの **スレッド** が同時に動く。どこで割り込まれるかは選べないので、共有の間違いは、**再現を待たずに、コードを読んで** 探す
</div>

## この日のゴール

- シングルトンとは何かと、Java での書き方を説明できる
- フィールド・`static` フィールド・ローカル変数が、それぞれいくつあり、誰と共有しているかを、図で説明できる
- 1つのものをみんなで使うクラスを見て、フィールドに入れてはいけないものを見つけ、直せる
- スレッドが同時に動くと何が起きるかを説明し、共有の間違いを、コードを読んで探せる

**準備**：Day 6 の演習は `com.example.objmem.day6` パッケージにあります。短縮して受講している人も、先に [Day 5](day5) の「この日の要点」を読んでください。演習2では、Spring Framework（Java のフレームワーク）の DI コンテナだけを使います。必要なライブラリは、演習のプロジェクトに入っています。

## 1. どこもおかしく見えないコード <span class="sec-core">★重点</span>

会員が商品を注文する画面を作ります。会員（`Member`）は、名前とお届け先を持つ `record` です。

注文を受け付ける `OrderService` は、アプリに1つだけ作り、すべての画面で使います。

```java
/** 注文を受け付けるサービス。アプリに1つだけ作り、すべての画面で使う */
public class OrderService {

    private static final OrderService INSTANCE = new OrderService();

    private Member member;   // 受付中の会員

    private OrderService() {
    }

    /** アプリに1つだけの OrderService を返す。 */
    public static OrderService getInstance() {
        return INSTANCE;
    }

    /** 会員の注文の受付を始め、画面の見出しを返す。 */
    public String start(Member member) {
        this.member = member;
        return member.name() + "さんの注文画面";
    }

    /** 注文を受け付け、お届けの案内を返す。 */
    public String finish(String productName) {
        return member.name() + "さんの注文（" + productName + "）を、" + member.address() + "へお届けします";
    }
}
```

注文画面を表す `OrderScreen` は、会員が画面を開くたびに、1つ作ります。

```java
public class OrderScreen {

    private final OrderService service = OrderService.getInstance();
    private final Member member;

    public OrderScreen(Member member) {
        this.member = member;
    }

    /** 画面を開く。画面の見出しを返す。 */
    public String open() {
        return service.start(member);
    }

    /** 注文ボタンを押す（先に画面を開いているものとする）。お届けの案内を返す。 */
    public String order(String productName) {
        return service.finish(productName);
    }
}
```

佐藤さんと鈴木さんが、同じころに注文します。

```java
OrderScreen satoScreen = new OrderScreen(new Member("佐藤", "東京"));
OrderScreen suzukiScreen = new OrderScreen(new Member("鈴木", "大阪"));

// 2人が、続けて画面を開く
System.out.println("佐藤さんの画面：" + satoScreen.open());
System.out.println("鈴木さんの画面：" + suzukiScreen.open());

// そのあとで、それぞれが注文ボタンを押す
System.out.println("佐藤さんの画面：" + satoScreen.order("ノート"));
System.out.println("鈴木さんの画面：" + suzukiScreen.order("ペン"));
```

**動かす前に**、記録ファイル `notes/day6.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 3行目と4行目（注文ボタンを押したあと）には、何と表示されると思いますか
2. `OrderScreen`・`OrderService`・`Member` の実体は、それぞれいくつあると思いますか

## 2. 動かす <span class="sec-core">★重点</span>

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。

```
佐藤さんの画面：佐藤さんの注文画面
鈴木さんの画面：鈴木さんの注文画面
佐藤さんの画面：鈴木さんの注文（ノート）を、大阪へお届けします
鈴木さんの画面：鈴木さんの注文（ペン）を、大阪へお届けします
```

**佐藤さんの画面に、鈴木さんの名前とお届け先が出ました。** 佐藤さんが頼んだノートも、鈴木さんに届くことになります。例外は出ません。他人の情報が見えてしまう、業務ではとても重い事故です。

結果を `notes/day6.md` の「演習1：実行結果」に書いて、次の図に進んでください。

## 3. 矢印の図で見る <span class="sec-core">★重点</span>

{% include figure.html src="day6/shared.svg" alt="佐藤さんの画面と鈴木さんの画面は、別々の実体で、それぞれの会員を指している。しかし、サービスの欄から出る矢印は、どちらも同じ1つの OrderService を指す。OrderService の member の欄は1つしかない。はじめは佐藤さんを指していたが、鈴木さんの画面を開いたときに、鈴木さんへ付け替わった。" caption="図6-1　1つの OrderService を、2つの画面で使っている" %}

画面は2つ、会員も2人いますが、`OrderService` は1つです。1つしかない実体には、**`member` フィールドも1つしかありません**。

| 順番 | 動いたこと | `OrderService` の `member` が指す会員 |
|---|---|---|
| 1 | 佐藤さんが画面を開く | 佐藤さん |
| 2 | 鈴木さんが画面を開く | **鈴木さん**（矢印が付け替わる） |
| 3 | 佐藤さんが注文ボタンを押す | 鈴木さん |
| 4 | 鈴木さんが注文ボタンを押す | 鈴木さん |

会員の実体が書き換わったわけではありません。佐藤さんの画面も、ずっと佐藤さんを指しています。それなのに `finish` は、画面の会員ではなく、みんなで使っている `member` を見ています。

予想と違っていたところを、`notes/day6.md` に書いておきましょう。予想が当たった人は、順番2で付け替わった矢印を、コードのどの行が動かしたのかを確かめてください。

## 4. 仕組み：いくつあり、誰と共有しているか <span class="sec-core">★重点</span>

### シングルトン

アプリの中に1つだけ作り、みんなで使い回すオブジェクトを、**シングルトン**（singleton）と呼びます。1節「どこもおかしく見えないコード」の `OrderService` がそうです。Java では、主に次の3つの作り方があります。

| 作り方 | なぜ1つになるか |
|---|---|
| `static` フィールドに入れておき、`getInstance()` で返す | `static` フィールドはクラスに1つ。コンストラクタが `private` なので、外から `new` できない |
| `enum` で書く（`public enum TaxRule { INSTANCE; … }`） | `enum` の定数は、Java が1つだけ作る。外から `new` できない |
| DI コンテナに登録する | コンテナが1つ作って取っておき、みんなに同じものを渡す（Day 5） |

DI コンテナの場合は、「アプリに1つ」ではなく、「1つのコンテナの中で、登録した部品ごとに1つ」です。クラスそのものはふつうの書き方なので、**クラスだけを見ても、シングルトンとして使われるかどうかは分かりません**。

シングルトンそのものは、悪いものではありません。作るのが1回で済み、どこからでも同じものを使えます。困るのは、**人や処理によって違うものを、そのフィールドに入れたとき** です。

### 変数を書く場所で、いくつできるかが決まる

| 書く場所 | いくつできるか | 誰と共有するか |
|---|---|---|
| **ローカル変数・引数**（メソッドの中） | メソッドを呼ぶたびに1つ | 誰とも共有しない |
| **フィールド** | 実体1つにつき1つ | その実体を使う全員 |
| **`static` フィールド** | クラスに1つ | そのクラスを使う全員 |

シングルトンは実体が1つなので、ふつうのフィールドも、`static` フィールドと同じように、アプリに1つだけになります。

ローカル変数の箱は、呼び出しごとに別々です。ただし、共有しないのは **箱** だけです。箱の中の矢印が、みんなで使っている実体を指していれば、その実体は共有しています（Day 1）。

### 同時に呼ばれたとき：スレッド

Web アプリでは、何人もの利用者の処理が、1つのアプリの中で同時に進みます。処理を進める1本の流れを、**スレッド** と呼びます。

サーバーは、スレッドをいくつも用意しています。利用者からリクエスト（画面を開く、ボタンを押すなどの要求）が届くと、ふつうは、空いているスレッドの1つが、そのリクエストを受け持ちます。佐藤さんと鈴木さんのリクエストが同じころに届けば、2つのスレッドが同時に動きます。

スレッドがいくつあっても、シングルトンは1つです。ローカル変数はスレッドごとに別々ですが、シングルトンのフィールドは、すべてのスレッドが同じものを使います。

大切なのは、**どのスレッドが、いつ、どこまで進むかを、アプリを書く人は選べない** ことです。進み方は、OS と Java がそのつど決めます。

### 動かして確かめる：同時に動かすと、毎回同じになるか

1節「どこもおかしく見えないコード」では、割り込む順番を、コードに書いて決めていました。今度は、順番を決めずに、2つのスレッドを同時に動かします。`OrderTask` は、1人の会員が「画面を開いて、注文ボタンを押す」を10万回くり返し、間違った案内が出た回数を数えます。

```java
Thread satoThread = new Thread(sato1);       // sato1 は、佐藤さんの OrderTask
Thread suzukiThread = new Thread(suzuki1);   // suzuki1 は、鈴木さんの OrderTask
satoThread.start();    // 新しいスレッドで、sato1 の run を始める（終わるのを待たずに、次の行へ進む）
suzukiThread.start();
satoThread.join();     // スレッドが終わるまで待つ
suzukiThread.join();
```

`ThreadMain` は、これが終わったあとに、同じことを「1人ずつ順に」（佐藤さんの10万回がすべて終わってから、鈴木さんの10万回）でも動かし、間違った案内の回数を、それぞれ表示します。

**動かす前に**、`notes/day6.md` の「4節：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 「同時に」と「1人ずつ順に」で、間違った案内は、それぞれ出ると思いますか
2. もう一度実行したら、同じ回数になると思いますか

書いたら、**演習1のコードを直す前に**、`ThreadMain` を3回実行して、結果を書きます。

### 再現しない間違い

「1人ずつ順に」は、何度動かしても0回です。「同時に」の回数は、ふつう、動かすたびに変わります。スレッドの進み方が変わると、割り込む場所も変わるからです。次の表は、教材を作ったときに、同じコードを、使える CPU の数（同時に進められる処理の数）を変えて3回ずつ動かした結果です。

| 使える CPU の数 | 1回目 | 2回目 | 3回目 |
|---|---|---|---|
| 8個 | 29,597回 | 28,870回 | 33,436回 |
| 2個 | 5,464回 | 7,612回 | 18,057回 |
| 1個 | 3回 | 1回 | **0回** |

2人で合わせて20万回注文しています。CPU が1個のときの3回目は、間違いのあるコードなのに、**一度も間違いませんでした**。みなさんの結果がこの表と違っていても、3回とも0回でも、おかしくありません。

業務で困るのは、ここです。「ときどき、ほかの人の情報が出る」と連絡を受けて、自分のパソコンで1人で同じ操作をしても、まず起きません。パソコンと本番のサーバーでは、CPU の数も、同時に使う人数も違うからです。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>

**「ときどき起きる」「本番でだけ起きる」「再現しない」と言われたら**

- **再現しないことを、「問題がない」の証拠にしない**：割り込む順番が、たまたま合わなかっただけかもしれません
- **再現を待たずに、コードを読む**：その処理が通るシングルトンと `static` のフィールドを見て、人や処理によって違うものが入っていないかを確かめます
- **割り込む順番を、自分で決めて確かめる**：1節「どこもおかしく見えないコード」のように、「佐藤さんが開く → 鈴木さんが開く → 佐藤さんが注文する」の順に呼べば、スレッドを使わなくても、毎回同じように間違いを起こせます。そのままテストにできます
- **「起きなくなった」だけで、「直った」と言わない**：直したと言えるのは、共有していた状態がなくなったことを、コードで確かめたときです
</div>

### 1行の途中にも、割り込まれる

1節「どこもおかしく見えないコード」では、メソッドとメソッドの間に、ほかの人の処理が入りました。スレッドが同時に動いていると、**1つのメソッドの途中や、1行の途中** にも入ります。

たとえば、全員の受付件数を数える `count++` は、1行ですが、中では「読む」「1を足す」「書く」の順に動きます。2人の処理が同時に進むと、次のようになることがあります。

{% include figure.html src="day6/lost.svg" alt="時間の順に4つのことが起きる。count は、はじめ 10。1：佐藤さんの処理が 10 を読む。2：鈴木さんの処理も 10 を読む。3：佐藤さんの処理が、1を足した 11 を書く。4：鈴木さんの処理も、1を足した 11 を書く。2人分を数えたのに、count は 12 ではなく 11 になる。" caption="図6-2　count++ の途中に、ほかの処理が入る" %}

このずれも、スレッドの進み方しだいで、起きたり起きなかったりします。1人で試している間は気づかず、利用者が増えてから、ときどき数が合わなくなります。

受付件数のように、どうしてもみんなで1つを使いたい数には、「読む・足す・書く」を、ほかのスレッドからは **分けられない1回の更新** として行う部品を使います。同時に足しても、どちらの分も消えません。

```java
private final AtomicInteger count = new AtomicInteger();   // 0 から始まる

public int accept() {
    return count.incrementAndGet();   // 1を足して、足したあとの値を返す
}
```

`AtomicInteger` は、Java に標準で入っているクラスです（atomic は「それ以上分けられない」という意味）。

ほかに、`accept` のような、`static` の付いていないメソッドに `synchronized` と付ける方法もあります。1つの実体につき、`synchronized` の付いたメソッドを動かせるのは、一度に1つのスレッドだけになります。ほかのスレッドが、同じ実体の `synchronized` の付いたメソッドを呼ぶと、**動いているメソッドが終わるまで** 待ちます。付いていないメソッドは、待たずに動きます。

## 5. 直す：使う範囲に合わせて置く <span class="sec-core">★重点</span>

### 1回の呼び出しの間だけのものは、引数とローカル変数に

演習1とは別の例で見てみましょう。会員の割引率を使って見積もりを計算する、`EstimateService` です。アプリに1つだけ作り、みんなで使います。

```java
// 悪い例：みんなで使うのに、処理中の値をフィールドに持つ
public class EstimateService {

    private int discountRate;   // 処理中の会員の割引率（％）
    private int total;          // 計算中の合計

    public void setDiscountRate(int discountRate) {
        this.discountRate = discountRate;
    }

    public int calculate(List<Integer> prices) {
        total = 0;
        for (int price : prices) {
            total += price;
        }
        return total * (100 - discountRate) / 100;
    }
}
```

フィールドは2つとも、入れてはいけないものです。

- `discountRate`：`setDiscountRate` と `calculate` の間に、ほかの会員の `setDiscountRate` が入ると、ほかの会員の割引率で計算します
- `total`：はじめに 0 に戻しているので、1人ずつ順に使えば、正しく計算できます。しかし、同時に呼ばれると、足している途中で、ほかの人の計算が 0 に戻したり、金額を足したりします

どちらも、**1回の計算の間だけ** あればよいものです。割引率は引数で受け取り、合計はローカル変数にします。

```java
// 良い例：割引率は引数、合計はローカル変数。フィールドはなくなる
public class EstimateService {

    public int calculate(List<Integer> prices, int discountRate) {
        int total = 0;
        for (int price : prices) {
            total += price;
        }
        return total * (100 - discountRate) / 100;
    }
}
```

これで、何人が同時に呼んでも、割引率と合計の箱は、呼び出しごとに別々です。

### 呼び出しをまたいで覚えておくものは、利用者ごとの実体に

では、「この会員の割引率」は、誰が覚えておけばよいでしょうか。呼ぶ側にある、**利用者ごとに作る実体** です。1節「どこもおかしく見えないコード」なら、画面（`OrderScreen`）がそれに当たります。

画面が会員を持ち、`OrderService` を呼ぶたびに渡すと、図は次のように変わります。

{% include figure.html src="day6/passed.svg" alt="佐藤さんの画面と鈴木さんの画面は、どちらも同じ1つの OrderService を指す。OrderService には、会員を入れる欄がない。会員を指しているのは、それぞれの画面だけ。画面は、OrderService を呼ぶたびに、自分の会員を引数で渡す。" caption="図6-3　会員は画面が持ち、呼び出しごとに引数で渡す" %}

`OrderService` は1つのままです。実体を増やしたのではなく、**人によって違うものを、1つのものの中から外へ出しました**。

### どこに置くかの決め方

| そのデータを使う範囲 | 置く場所 | 例 |
|---|---|---|
| 1回の呼び出しの間だけ | 引数・ローカル変数 | 計算中の合計 |
| 利用者ごとに、呼び出しをまたいで | 画面など、利用者ごとの実体。みんなで使うものには、引数で渡す | 注文する会員、入力中の内容 |
| みんなで使い、**変わらない** | シングルトンのフィールド | ほかのサービス、起動時に読んだ設定 |
| みんなで使い、**変わる** | シングルトンのフィールド。同時に使える作りにする | 全員の受付件数（`AtomicInteger`） |

シングルトンのクラスを書いたり、レビューしたりするときは、フィールドを1つずつ見て、「**これは、誰が使っても同じものか**」と考えます。

Day 5 の `ErrorList` は、「1回の取り込み」の中で **共有すべき状態** だったので、1つ作って渡しました。この日の会員は、画面の間で **共有してはいけない状態** です。どちらも、使う範囲を先に決めれば、置く場所が決まります。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`final` を付けたから、共有しても安全だと思う**：`private final List<String> messages = new ArrayList<>();` は、矢印を付け替えられないだけで、リストには足せます（Day 3）。シングルトンのフィールドなら、全員のメッセージが1つのリストに混ざります
- **使い終わったら `null` や 0 に戻せばよいと思う**：戻す前に、ほかの人の処理が入れば混ざります。`EstimateService` の `total = 0` と同じです
- **便利だからと、`static` フィールドで値を渡す**：引数を増やしたくないときに、`static` フィールドに入れて別のクラスから読むと、動いているように見えます。クラスに1つしかないので、2人が使えば混ざります
</div>

## 6. フレームワークでは

使ったことがないものは、「そういう場面がある」と知っておけば十分です。

Spring では、Bean をいくつ作り、どの範囲で使い回すかを、**スコープ** と呼びます。

| スコープ | いくつ作るか |
|---|---|
| singleton（何も指定しないとき） | 1つのコンテナの中で、Bean の定義ごとに1つ |
| prototype | コンテナから受け取るたびに、新しく1つ |
| request・session（Web アプリで使う） | リクエストごと・HTTP セッション（同じブラウザからの一続きのリクエストを、サーバーがまとめて扱う単位）ごとに1つ。くわしくは Day 7 |

| 場面 | 誰と共有しているか | 気をつけること |
|---|---|---|
| `@Controller`・`@Service`・`@Repository` を付けたクラス | 何も指定しなければ singleton。すべての利用者のリクエストが、同じ1つを使う | フィールドには、ほかの Bean や設定など、誰が使っても同じものだけを入れる。会員や入力された値は、引数で受け取って引数で渡す |
| singleton の Bean が、prototype の Bean をコンストラクタで受け取る | 受け取るのは、singleton の Bean が作られるときの1回だけ。そのあとは、同じ1つを使い続ける | 「prototype にしたから、毎回新しい」とは限らない。1回の処理の間だけ使うものなら、メソッドの中で `new` する |
| サーブレット（Java で Web のリクエストを受け取るクラス） | ふつうは、1つの実体が、すべてのリクエストを受け持つ | Spring を使わない Web アプリでも、フィールドにリクエストごとの値を入れない |

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 実体ごとに持つ | フィールド | `this.count = 0`（コンストラクタの中） | `self.count = 0`（`__init__` の中） |
| クラスに1つ持つ | `static` フィールド | `static count = 0` | クラスの直下に `count = 0` |
| 1つを、みんなで使う | シングルトン | モジュールで作って `export` する | モジュールの変数に入れ、`import` して使う |
| 呼び出しごとに持つ | ローカル変数・引数 | ローカル変数・引数 | ローカル変数・引数 |

どの言語でも、決め方は同じです。人によって違うものは、1つしかない場所に置きません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript（Node.js）のサーバーで、モジュールの先頭に `let member;` と書き、リクエストごとに入れ替えると、1節「どこもおかしく見えないコード」と同じように混ざります。JavaScript のコードは、ふつう1つのスレッドで動きますが、`await` でデータベースなどの返事を待っている間に、**ほかのリクエストの処理が進む** からです
- Python で、クラスの直下に `errors = []` と書くと、Java の `static` フィールドと同じく、クラスに1つです。`self.errors.append(…)` で足すと、**すべての実体から見えます**。実体ごとに持つなら、`__init__` の中で `self.errors = []` と書きます
</div>

## 8. 演習

演習は3つです。演習1と演習2は<span class="sec-core">★重点</span>で、短縮して実施するときも必ずやります。予想や答えは、記録ファイル `notes/day6.md` に書きます。

### 演習1：ほかの会員の情報が出ないようにする <span class="sec-core">★重点</span>

1節「どこもおかしく見えないコード」の `OrderService` と `OrderScreen` を直します。

- **ファイル**：`src/main/java/com/example/objmem/day6/` の `OrderService.java` と `OrderScreen.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day6/OrderScreenTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果、4節「仕組み：いくつあり、誰と共有しているか」の `ThreadMain` の予想と結果を、`notes/day6.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day6.md` に書きます。
   - 開発中に、自分1人で画面を開いて注文する確認を何度しても、この間違いは見つかりません。なぜですか
   - `start` と `finish` の両方に `synchronized` を付けると、`Exercise1Main` の結果は正しくなりますか。なぜですか
3. `OrderScreenTest` を実行します。5件のうち2件が赤になることを確かめます。
4. `OrderService` と `OrderScreen` を直します。条件は次のとおりです。
   - どの順で呼ばれても、それぞれの画面の会員の名前とお届け先を返す
   - `OrderService` の実体は、1つのまま
   - `OrderService` のフィールドは、`INSTANCE` だけにする
   - 注文ボタンは、画面を開いたあとに押すものとする
5. もう一度 `OrderScreenTest` を実行し、5件すべて緑になれば完成です。
6. `Exercise1Main` をもう一度実行し、佐藤さんの画面に、佐藤さんの名前と東京が出ることを確かめます。
7. `ThreadMain` をもう一度、3回実行し、「同時に」も毎回0回になることを確かめます。
8. 最後に、次の問いの答えを `notes/day6.md` に書きます。
   - 直す前のコードでも、`ThreadMain` の「同時に」が0回になることがあります。それでも「直った」と言えるのは、何を確かめたからですか

`OrderService` の `member` フィールドを消すと、コンパイルエラーが出ます。赤い印が付いた場所が、「会員を受け取る必要がある場所」です。

### 演習2：Spring の Bean でも確かめる <span class="sec-core">★重点</span>

今度は、問い合わせの画面です。内容を入力して確認ボタンを押すと、確認の文が出ます。送信ボタンを押すと、受け付けます。

```java
public class InquiryService {

    private Member member;   // 問い合わせ中の会員
    private String text;     // 問い合わせの内容

    /** 確認画面に出す文を返す。 */
    public String confirm(Member member, String text) {
        this.member = member;
        this.text = text;
        return member.name() + "さん、この内容で送りますか：" + text;
    }

    /** 問い合わせを受け付け、受付の結果を返す。 */
    public String send() {
        return member.name() + "さんの問い合わせを受け付けました：" + text;
    }
}
```

`InquiryService` には、`static` も `getInstance` もありません。ふつうのクラスです。これを、Spring の DI コンテナに登録します。

```java
@Configuration
public class AppConfig {

    @Bean
    public InquiryService inquiryService() {
        return new InquiryService();
    }
}
```

画面を表す `InquiryScreen` は、会員が画面を開くたびに1つ作り、`InquiryService` をコンストラクタで受け取ります。

```java
public class InquiryScreen {

    private final InquiryService service;
    private final Member member;

    public InquiryScreen(InquiryService service, Member member) {
        this.service = service;
        this.member = member;
    }

    /** 確認ボタンを押す。確認画面に出す文を返す。 */
    public String confirm(String text) {
        return service.confirm(member, text);
    }

    /** 送信ボタンを押す（先に確認ボタンを押しているものとする）。受付の結果を返す。 */
    public String send() {
        return service.send();
    }
}
```

佐藤さんと鈴木さんが、同じころに問い合わせます。

```java
InquiryService serviceForSato = context.getBean(InquiryService.class);
InquiryService serviceForSuzuki = context.getBean(InquiryService.class);
InquiryScreen satoScreen = new InquiryScreen(serviceForSato, new Member("佐藤", "東京"));
InquiryScreen suzukiScreen = new InquiryScreen(serviceForSuzuki, new Member("鈴木", "大阪"));

// 2人が、続けて確認ボタンを押す
System.out.println("佐藤さんの画面：" + satoScreen.confirm("ノートはいつ届きますか"));
System.out.println("鈴木さんの画面：" + suzukiScreen.confirm("ペンを返品したいです"));

// そのあとで、それぞれが送信ボタンを押す
System.out.println("佐藤さんの画面：" + satoScreen.send());
System.out.println("鈴木さんの画面：" + suzukiScreen.send());
```

`context` は DI コンテナで、`getBean` は、登録した部品をコンテナから受け取るメソッドです。

- **ファイル**：`src/main/java/com/example/objmem/day6/` の `InquiryService.java` と `InquiryScreen.java`（`AppConfig.java` は変更しない）
- **書き換える場所**：`// TODO: 演習2` のある2つのクラス。フィールドも、どのメソッドも書き換えてかまいません
- **テスト**：`src/test/java/com/example/objmem/day6/InquiryScreenTest.java`

**手順**

1. **動かす前に**、3行目に何と表示されるかと、`InquiryService` の実体がいくつあるかの予想を、理由と一緒に `notes/day6.md` に書きます。
2. `Exercise2Main` を実行して、結果を書きます。予想と違っていたら、理由も書きます。
3. **書き換える前に**、次の問いの答えを `notes/day6.md` に書きます。
   - 確認した内容（`text`）は、確認ボタンから送信ボタンまで、覚えておく必要があります。どのクラスのフィールドに置きますか。なぜですか
4. `InquiryScreenTest` を実行します。6件のうち3件が赤になることを確かめます。
5. `InquiryService` と `InquiryScreen` を直します。条件は次のとおりです。
   - どの順で呼ばれても、それぞれの画面の会員と、その画面で最後に確認した内容を受け付ける
   - `InquiryService` の Bean は、1つのまま（`AppConfig` は変更しない）
   - `InquiryService` は、フィールドを持たない
   - 送信ボタンは、確認ボタンのあとに押すものとする
6. もう一度 `InquiryScreenTest` を実行し、6件すべて緑になれば完成です。
7. `Exercise2Main` をもう一度実行し、それぞれの画面に、自分の問い合わせが出ることを確かめます。

### 演習3：どこまで共有しているかを読む

次の (a)〜(f) で何が表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day6.md` に、**予想と、その理由**（どの変数がいくつあり、誰と共有しているか）を書きます。

(a)〜(c) は、受付の窓口です。`accept()` を呼ぶと、1人数えて、数えたあとの人数を返します。

```java
static class Desk {
    private int count = 0;

    int accept() {
        count++;
        return count;
    }
}

static class StaticDesk {
    private static int count = 0;

    int accept() {
        count++;
        return count;
    }
}

enum EnumDesk {
    MAIN;

    private int count = 0;

    int accept() {
        count++;
        return count;
    }
}
```

(d) と (e) は、金額の合計を計算します。違うのは、`prices` を書く場所だけです。

```java
static class FieldCalculator {
    private final List<Integer> prices = new ArrayList<>();

    int sum(List<Integer> newPrices) {
        prices.addAll(newPrices);
        int total = 0;
        for (int price : prices) {
            total += price;
        }
        return total;
    }
}

static class LocalCalculator {
    int sum(List<Integer> newPrices) {
        List<Integer> prices = new ArrayList<>();
        prices.addAll(newPrices);
        int total = 0;
        for (int price : prices) {
            total += price;
        }
        return total;
    }
}
```

```java
// (a)
Desk a1 = new Desk();
Desk a2 = new Desk();
a1.accept();
a1.accept();
System.out.println(a2.accept());

// (b)
StaticDesk b1 = new StaticDesk();
StaticDesk b2 = new StaticDesk();
b1.accept();
b1.accept();
System.out.println(b2.accept());

// (c)
EnumDesk c1 = EnumDesk.MAIN;
EnumDesk c2 = EnumDesk.MAIN;
c1.accept();
System.out.println(c2.accept());

// (d)
FieldCalculator d = new FieldCalculator();
d.sum(List.of(100, 200));
System.out.println(d.sum(List.of(300)));

// (e)
LocalCalculator e = new LocalCalculator();
e.sum(List.of(100, 200));
System.out.println(e.sum(List.of(300)));

// (f) 2つの窓口が、同じ合計（total）に、それぞれの人数を同時に足すときの、起こりうる順番の1つ
int total = 10;
int readByEast = total;         // 東の窓口が、合計を読む
int readByWest = total;         // 西の窓口が、合計を読む
total = readByEast + 3;         // 東の窓口が、3人を足して書く
total = readByWest + 5;         // 西の窓口が、5人を足して書く
System.out.println(total);
```

(f) は、同時に動いたときの様子を、毎回同じ結果になるように、1行ずつ順番に書いたものです。

**手順**

1. (a)〜(f) の予想と理由を、`notes/day6.md` の表に書きます。
2. (c) は、最後の行まで実行したときの矢印の図も描きます。紙に描いて講師に見せるか、記録ファイルに「変数 → 実体」の形で書きます。
3. `Exercise3Main` を実行して、結果を表に書きます。
4. 予想と違っていたものがあれば、理由を図で確かめて、記録ファイルに書きます。
5. 最後に、次の問いに答えます。`FieldCalculator` と `LocalCalculator` を、Spring の Bean として登録し、みんなで使うとします。使ってよいのはどちらですか。なぜですか。

## 9. Day 6 の完了チェック

次の項目がそろえば、Day 6 は完了です。短縮して実施するときは、★の項目だけで完了です。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- ★ 演習1（講師が確認）：**動かす前の予想と理由・実行結果・予想と違っていた理由** が `notes/day6.md` に書いてある（予想は外れていてよい）
- ★ 4節の `ThreadMain`（講師が確認）：**動かす前の予想と理由・直す前の3回の結果** が書いてある（予想は外れていてよい。回数は人によって違い、0回でもよい）
- ★ 演習1（JUnit で確認）：**`OrderScreenTest` が5件すべて緑** になった。書き換える前の2つの問いと、最後の問いにも答えてある
- ★ 演習2（講師が確認）：**動かす前の予想と理由・実行結果** が書いてある（予想は外れていてよい）
- ★ 演習2（JUnit で確認）：**`InquiryScreenTest` が6件すべて緑** になった。書き換える前の問いにも答えてある
- 演習3（講師が確認）：(a)〜(f) の **予想と理由・実行結果** と、(c) の矢印の図、最後の問いの答えが書いてある（予想は外れていてよい）
</div>

## 10. まとめ

{% include figure.html src="day6/summary.svg" alt="Day6のまとめ。1：1回の呼び出しの間だけ使うもの。引数とローカル変数に置く。呼び出しごとに別々になる。2：利用者ごとに覚えておくもの。画面など、利用者ごとの実体に置き、サービスには引数で渡す。3：みんなで使うもの。1つの実体のフィールドに置ける。変わるなら、同時に使える作りにする。4：ときどき起きる間違い。再現しなくても、フィールドを見て、人や処理で違うものがないかを確かめる。2人が交互に使うテストを書く。" caption="図6-4　Day 6 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

この日は、1つのものを **誰と** 共有しているかを見ました。次の Day 7 では、作ったものが **いつまで** 生きるかを見ます。シングルトンのように長く生きるものが、ほかのオブジェクトを指し続けると、何が起きるかを考えます。
