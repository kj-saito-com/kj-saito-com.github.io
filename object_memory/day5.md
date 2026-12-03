---
layout: default
title: "Day 5: 誰が作るか：new と Factory、DI コンテナ"
---
# Day 5: 誰が作るか：new と Factory、DI コンテナ

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. オブジェクトを **誰が作るか** で、実体がいくつできるかが変わる。`new` は毎回新しく作る。ファクトリメソッドや DI コンテナは、前に作ったものを使い回すこともある
2. 状態を持ち、その状態をみんなで使うものは、**どの範囲で1つにするか** を決める。その範囲を組み立てる場所で1つ作り、使う側に渡す
3. **DI コンテナ** は、部品を作ることと、使う側に渡すことをまとめて引き受ける、大きな Factory と考えられる
</div>

## この日のゴール

- コードを読んで、実体を誰が作り、いくつできるかを、矢印の図で説明できる
- 状態を持つオブジェクトを「どの範囲で1つにするか」決めて、使う側に渡すように書ける
- ファクトリメソッドを使うときに、毎回新しい実体が返るとは限らないことを説明できる
- DI コンテナが、自分で書く「組み立てるコード」の何を引き受けているかを説明できる

**準備**：Day 5 の演習は `com.example.objmem.day5` パッケージにあります。「参照」と「矢印」の意味は [Day 1](day1) の4節「仕組み：変数は何を持っているか」で説明しています。

## 1. どこもおかしく見えないコード

注文を受け付けて、注文番号を付けます。番号は `0325-012`（3月25日の12番目）のように、「受付日-その日の何番目か」の形です。番号を作ることを **採番**（さいばん）と言い、次のクラスが受け持ちます。

```java
public class OrderNumberGenerator {

    private final String receptionDate;      // 受付日（4月10日なら 0410）
    private int lastNumber = 0;

    public OrderNumberGenerator(String receptionDate) {
        this.receptionDate = receptionDate;
    }

    /** 次の注文番号を返す。呼ぶたびに、番号が1つ進む。 */
    public String next() {
        lastNumber++;
        return String.format(Locale.ROOT, "%s-%03d", receptionDate, lastNumber);
    }
}
```

`String.format` の `%03d` は、数が3けたに足りないとき、先頭を 0 で埋めます（1000 からは、そのまま4けたになります）。`Locale.ROOT` は、パソコンの国や言語の設定に関係なく、いつも同じ形で書くための指定です。

注文は、Web と電話の2つの窓口で受け付けます。Web の窓口は次のとおりです。電話の窓口 `PhoneDesk` も、`"Web"` が `"電話"` になるだけで、同じ作りです。

```java
public class WebDesk {

    private final OrderNumberGenerator generator;

    public WebDesk(String receptionDate) {
        this.generator = new OrderNumberGenerator(receptionDate);
    }

    /** 注文を1件受け付け、注文番号を付けて返す。 */
    public Order accept(String productName) {
        return new Order(generator.next(), productName, "Web");
    }
}
```

1日の注文受付処理は、2つの窓口を持ちます。

```java
public class DailyReception {

    private final WebDesk webDesk;
    private final PhoneDesk phoneDesk;

    public DailyReception(String receptionDate) {
        this.webDesk = new WebDesk(receptionDate);
        this.phoneDesk = new PhoneDesk(receptionDate);
    }

    public Order acceptFromWeb(String productName) {
        return webDesk.accept(productName);
    }

    public Order acceptFromPhone(String productName) {
        return phoneDesk.accept(productName);
    }
}
```

この受付処理で、3件の注文を受け付けます。

```java
DailyReception reception = new DailyReception("0410");
System.out.println("1件目：" + reception.acceptFromWeb("ノート"));
System.out.println("2件目：" + reception.acceptFromPhone("ペン"));
System.out.println("3件目：" + reception.acceptFromWeb("消しゴム"));
```

注文は、`0325-012 電卓（Web）` のように「番号 商品名（窓口）」の形で表示されます。

**動かす前に**、記録ファイル `notes/day5.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 3件の注文番号は、それぞれ何と表示されると思いますか
2. 3件目を受け付けたとき、`OrderNumberGenerator` の実体は、いくつあると思いますか

## 2. 動かす

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。

```
1件目：0410-001 ノート（Web）
2件目：0410-001 ペン（電話）
3件目：0410-002 消しゴム（Web）
```

ノートとペンが、**同じ注文番号** になりました。`0410-001` の注文を取り消そうとすると、どちらのことか分かりません。

Web の注文だけを見ると、001、002 と正しく進んでいます。窓口を1つずつ試している間は気づけず、2つを合わせて使ったときに初めて現れる問題です。

結果を `notes/day5.md` の「演習1：実行結果」に書いて、次の図に進んでください。

## 3. 矢印の図で見る

{% include figure.html src="day5/separate.svg" alt="受付処理が、Web の窓口と電話の窓口を指している。Web の窓口は、自分で作った採番器を指し、その最後の番号は 2。電話の窓口は、自分で作った別の採番器を指し、その最後の番号は 1。採番器の実体は2つあり、互いの番号を知らない。" caption="図5-1　窓口がそれぞれ new したので、採番器が2つある" %}

`WebDesk` のコンストラクタと `PhoneDesk` のコンストラクタが、それぞれ `new OrderNumberGenerator(…)` を実行しています。`new` は2回動いたので、採番器の実体も2つです。「最後の番号」は実体ごとに持っているので、Web で番号が進んでも、電話のほうは進みません。

`WebDesk` だけ、`PhoneDesk` だけを読んでも、間違いは見つかりません。**誰が作っていて、全部でいくつできるか** は、使う側を並べて見て初めて分かります。

予想と違っていたところを、`notes/day5.md` に書いておきましょう。予想が当たった人は、`new` が動く場所を、コードの中で指さして確かめてください。

## 4. 仕組み：誰が作り、いくつできるか

### new は、動くたびに新しい実体を作る

`new` と書いた場所が1か所でも、そこを3回通れば、実体は3つできます。数えるのは、書いた回数ではなく **動いた回数** です。

### ファクトリメソッドは、新しく作るとは限らない

`new` の代わりに、実体を返すメソッドを呼んで受け取る書き方があります。このようなメソッドを **ファクトリメソッド** と呼びます（factory は「工場」の意味）。これまでにも使っています。

| ファクトリメソッド | 返すもの |
|---|---|
| `Integer.valueOf(100)` | -128〜127 は、いつも同じ実体を使い回す。それ以外は、使い回すかどうか決まっていない（Day 2 の4節「仕組み：== と equals は、何を比べるか」） |
| `Boolean.valueOf(true)` | いつも `Boolean.TRUE` と同じ実体 |
| `List.of("ノート")` | 変更できないリスト。新しく作るか使い回すかは、決まっていない |
| `LocalDate.of(2026, 4, 10)` | その日付。新しく作るか使い回すかに、頼ってはいけない |

ファクトリメソッドを呼ぶ側からは、中で `new` が動いたかどうかが見えません。これらのメソッドが使い回しても困らないのは、返すものが **不変** だからです。誰も変えられないので、1つをみんなで使っても、別々に持っていても、動きは同じです。同じ実体が返るとは限らないので、比べるときは `==` ではなく `equals` を使います。

ファクトリメソッドだけでなく、ほかのオブジェクトを作る役目を持つクラスもあります。この教材では、作る役目を持つものを、まとめて **Factory** と呼びます。

### 状態を持つものは、いくつあるかで結果が変わる

**状態** とは、あとから変わり、次の動きに影響するデータのことです。`OrderNumberGenerator` の `lastNumber` が、これに当たります。

| 作るもの | いくつあるか |
|---|---|
| 不変なもの・状態を持たないもの（`LocalDate`、計算だけをするクラスなど） | 1つでも、たくさんでも、結果は同じ |
| 状態を持ち、**別々に** したいもの（注文の下書きなど） | 使うごとに別の実体にする（Day 4） |
| 状態を持ち、**みんなで使いたい** もの（採番器、残りの枚数など） | 決めた範囲で1つだけにする |

3つ目のものは、**どの範囲で1つにするか** を先に決めます。1節「どこもおかしく見えないコード」の注文番号は、どの日も 001 から始まるので、範囲は「1日の注文受付処理」です。窓口ごとに作ると多すぎて重複し、アプリ全体で1つだと、次の日になっても 001 に戻りません。

{% include figure.html src="day5/makers.svg" alt="作り方は3つ。1つ目は new。使う側が自分で作り、動くたびに新しい実体ができる。2つ目はファクトリメソッド。作るメソッドに頼み、新しいことも使い回すこともある。3つ目は DI コンテナ。設定のとおりにコンテナが作って渡す。Spring では、何も指定しなければ、1つのコンテナの中で、登録した部品（Bean の定義）ごとに1つを使い回す。" caption="図5-2　誰が作るかと、いくつできるか" %}

## 5. 直す：1つを作って、渡す

### 使う側は、作らずに受け取る

演習1とは別の例で見てみましょう。残り2枚のチケットを、2つの売り場で売ります。チケットは、1枚ずつ順に売るものとします。2つの売り場が **同時に** 売ると、残りの枚数を1つにしても、売りすぎることがあります。同時に呼ばれたときの話は、Day 6 で扱います。

```java
/** チケットの残りの枚数 */
public class TicketStock {

    private int remaining;

    public TicketStock(int remaining) {
        this.remaining = remaining;
    }

    /** 1枚売る。売れたら true、残りがなければ false を返す。 */
    public boolean sell() {
        if (remaining == 0) {
            return false;
        }
        remaining--;
        return true;
    }
}
```

```java
// 悪い例：売り場ごとに「残り2枚」ができ、合わせて4枚売れてしまう
public class TicketShop {

    private final TicketStock stock = new TicketStock(2);

    public boolean sell() {
        return stock.sell();
    }
}
```

直すには、売り場の中の `new` をやめて、コンストラクタで受け取ります。

```java
// 良い例：残りの枚数は、作らずに受け取る
public class TicketShop {

    private final TicketStock stock;

    public TicketShop(TicketStock stock) {
        this.stock = stock;
    }

    public boolean sell() {
        return stock.sell();
    }
}
```

そして、売り場を組み立てる場所で、1つだけ作って、両方に渡します。

```java
TicketStock stock = new TicketStock(2);      // 作るのは、ここだけ
TicketShop east = new TicketShop(stock);
TicketShop west = new TicketShop(stock);
```

`east` と `west` は、別々の売り場を指しています。引数で渡るのは矢印なので（Day 1）、**それぞれの売り場の中の `stock` フィールド** が、同じ1つの `TicketStock` を指します。Day 4 では、共有していたものを複製して別々にしました。この日は逆に、別々だったものを、**わざと共有** しています。

注文の受付処理も同じように直すと、図は次のように変わります。

{% include figure.html src="day5/shared.svg" alt="受付処理が、採番器を1つ作り、Web の窓口と電話の窓口に渡している。2つの窓口から出る矢印は、どちらも同じ採番器を指す。最後の番号は 3 で、どちらの窓口で受け付けても、続きの番号になる。" caption="図5-3　1つを作って渡すと、どちらの窓口も同じ採番器を使う" %}

受け取る形にすると、使う側のクラスを試すのも楽になります。テストで `new TicketStock(0)` を渡せば、「売り切れのとき」をすぐに確かめられます。

### 組み立てる場所が増えたら

アプリが大きくなると、部品の数も、部品に渡す部品の数も増えます。「採番器を作る → 窓口に渡す → 窓口を受付処理に渡す → …」という組み立てのコードを、すべて自分で書くのは大変です。

**DI コンテナ** は、この組み立てを引き受ける仕組みです（DI は Dependency Injection の略で、「使う部品を、外から渡してもらう」こと）。Spring では、次のように書きます。

```java
@Configuration
public class ShopConfig {

    @Bean
    public TicketStock ticketStock() {
        return new TicketStock(2);
    }

    @Bean
    public TicketShop east(TicketStock stock) {
        return new TicketShop(stock);
    }

    @Bean
    public TicketShop west(TicketStock stock) {
        return new TicketShop(stock);
    }
}
```

`@Bean` を付けたメソッドは、部品の作り方です。コンテナがこのメソッドを呼んで部品を作り、取っておきます。`east` を作るときは、引数の型を見て、取っておいた `TicketStock` を渡します。`west` にも、**同じもの** を渡します。上で手で書いた3行と、同じ組み立てです。コンテナが1つを使い回すのは、登録した部品（`@Bean` のメソッド）ごとです。`east` と `west` は、型は同じでも別々に登録しているので、別々の売り場になります。

つまり DI コンテナは、「作る」「取っておく」「必要なところに渡す」をまとめて引き受ける、**大きな Factory** です。使い方をくわしく覚える必要は、いまはありません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **受け取った引数を使わず、中で `new` する**：コンストラクタで受け取っていても、別の場所に `new OrderNumberGenerator(…)` が残っていれば、実体は増えます。直したら、`new` を検索して、作る場所が1か所かを確かめます
- **`static` にして、アプリ全体で1つにする**：重複はなくなりますが、範囲が広がりすぎます。別の日の受付処理とも番号がつながり、テストどうしも影響し合います。アプリ全体で1つのものに状態を持たせる注意は、Day 6 で学びます
- **業務の採番を、この形のままで作る**：この演習の採番器は、メモリの中だけで数えています。アプリを再起動すると 001 に戻り、サーバーが2台あれば、採番器も2つできます。実際の業務では、データベースの機能（シーケンスなど）に採番を任せるのがふつうです。「1つのものに数えさせる」という考え方は同じです
</div>

## 6. フレームワークでは

使ったことがないものは、「そういう場面がある」と知っておけば十分です。

| 場面 | 誰が作り、いくつできるか | 気をつけること |
|---|---|---|
| Spring の Bean（DI コンテナが作って管理する部品） | コンテナが作る。何も指定しなければ、1つのコンテナの中で、1つの Bean の定義につき1つを使い回す | 使い回される範囲は、アプリが動いている間ずっと。「1日ごと」「利用者ごと」のデータを、そのまま持たせない（Day 6） |
| Spring の Bean にするクラスを、自分で `new` する | 自分が作る。コンテナが管理しているものとは別の実体になる | 部品が自動で渡されず、`@Transactional`（トランザクションを始める印）なども効かない。コンテナから受け取って使う |
| MyBatis の Mapper（SQL を呼ぶインタフェース） | インタフェースを実装したものを、MyBatis が作る。Spring と組み合わせると、Bean として受け取れる | 実装のクラスを自分で書いたり、`new` したりしない |
| ログを出す `LoggerFactory.getLogger(…)`（SLF4J） | 名前のとおりの Factory。よく使われる Logback では、同じ名前なら同じ実体を使い回す | 何度呼んでも、ログの設定は共有される |

Spring Boot の **自動設定** は、入れたライブラリなどを見て、コンテナが「何を作るか」まで自動で決める仕組みです。データベースにつなぐ部品などを、自分で作り方を書かなくても受け取れるのは、このためです。

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 新しい実体を作る | `new Counter()` | `new Counter()` | `Counter()` |
| 作る役目のメソッド・関数 | `Counter.create()` など | `createCounter()` など | `create_counter()` など |
| 1つを作って渡す | コンストラクタで受け取る | コンストラクタや引数で受け取る | `__init__` や引数で受け取る |

どの言語でも、「動いた回数だけ実体ができる」「1つを使いたければ、作って渡す」は同じです。違うのは、**いつ動くか** が分かりにくい場所があることです。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- Python の `def accept(name, counter=Counter()):` は、引数を省いて何度呼んでも、**同じ1つの `Counter`** を使い回します。引数の初期値は、関数を定義したときに1回だけ作られるからです。毎回新しくしたいときは、`counter=None` にしておき、関数の中で `if counter is None: counter = Counter()` と書きます
- JavaScript の `function accept(name, counter = new Counter())` は、見た目は似ていますが逆で、引数を省くたびに **新しい `Counter`** を作ります。1つを使い回したいときは、外で作って渡します
- JavaScript のモジュールで `export const counter = new Counter();` と書くと、モジュールは最初に読み込まれたときに1回だけ動くので、`import` した側は、どこでも同じ1つを使います。Python のモジュールに `counter = Counter()` と書いたときも同じです
</div>

## 8. 演習

演習は2つです。予想や答えは、記録ファイル `notes/day5.md` に書きます。

### 演習1：1日の受付処理で、番号が重複しないようにする

1節「どこもおかしく見えないコード」の受付処理を直します。

- **ファイル**：`src/main/java/com/example/objmem/day5/` の `WebDesk.java`・`PhoneDesk.java`・`DailyReception.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day5/DailyReceptionTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day5.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day5.md` に書きます。
   - 採番器は、どの範囲で1つにしますか。その範囲で1つ作るには、どのクラスが作るのがよいですか
   - `OrderNumberGenerator` の `lastNumber` を `static` にすると、3件の番号は重複しなくなります。それでも困るのは、どんなときですか
3. `DailyReceptionTest` を実行します。4件のうち2件が赤になることを確かめます。
4. `WebDesk` と `PhoneDesk` のコンストラクタを、`OrderNumberGenerator` を受け取る形に直します。受付日は、採番器が持っているので、窓口では受け取りません。
5. `DailyReception` のコンストラクタを直します。条件は次のとおりです。
   - 1日の受付処理の中では、どの窓口で受け付けても、番号は重複せず、受け付けた順に 1 から続く
   - 別の日の受付処理の番号には影響しない。どの日も 001 から始まる
   - 同じ受付日の `DailyReception` は、1つだけ作るものとする
   - 注文は、1件ずつ順に受け付けるものとする（同時に受け付けると、1つの採番器でも番号が重複することがある。同時に呼ばれたときの話は Day 6）
6. もう一度 `DailyReceptionTest` を実行し、4件すべて緑になれば完成です。
7. `Exercise1Main` をもう一度実行し、番号が 001、002、003 と続くことを確かめます。

手順4のあとは、`DailyReception` を直すまでコンパイルエラーが出ます。赤い印が付いた場所が、「採番器を渡す必要がある場所」です。

### 演習2：実体をいくつ使っているかを読む

次の (a)〜(f) で何が表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day5.md` に、**予想と、その理由** を書きます。理由には、(a)〜(f) のそれぞれで、`Counter` の実体を **いくつ使ったか** を書きます。その場で新しく作ったものも、前に作ってあったものも数えます。

`Counter` は、`next()` を呼ぶたびに 1、2、3…と返します。`Clerk`（受付係）は、受け取った `Counter` を使って番号を出します。

```java
static class Clerk {
    private final Counter counter;

    Clerk(Counter counter) {
        this.counter = counter;
    }

    int serve() {
        return counter.next();
    }
}
```

`Counter` を返すメソッドが3つあります。

```java
private static final Counter SHARED = new Counter();

private static final Map<String, Counter> COUNTERS = new HashMap<>();

static Counter create() {
    return new Counter();
}

static Counter shared() {
    return SHARED;
}

/** name の Counter を返す。まだなければ作って、Map に入れておく */
static Counter counterOf(String name) {
    return COUNTERS.computeIfAbsent(name, key -> new Counter());
}
```

`computeIfAbsent(キー, 作り方)` は、キーがあればその値を返し、なければ作り方のとおりに作り、`Map` に入れてから返すメソッドです。

```java
// (a)
Counter a1 = new Counter();
Counter a2 = new Counter();
a1.next();
a1.next();
System.out.println(a2.next());

// (b)
create().next();
create().next();
System.out.println(create().next());

// (c)
shared().next();
shared().next();
System.out.println(shared().next());

// (d)
Counter d = create();
Clerk d1 = new Clerk(d);
Clerk d2 = new Clerk(d);
d1.serve();
d2.serve();
System.out.println(d1.serve());

// (e)
counterOf("web").next();
counterOf("phone").next();
System.out.println(counterOf("web").next());

// (f)
Counter f = new Counter();
Clerk f1 = new Clerk(f);
Clerk f2 = new Clerk(create());
Clerk f3 = new Clerk(f);
f1.serve();
f2.serve();
System.out.println(f3.serve());
```

**手順**

1. (a)〜(f) の予想と理由を、`notes/day5.md` の表に書きます。
2. (f) は、最後の行まで実行したときの矢印の図も描きます。紙に描いて講師に見せるか、記録ファイルに「変数 → 実体」の形で書きます。
3. `Exercise2Main` を実行して、結果を表に書きます。
4. 予想と違っていたものがあれば、理由を図で確かめて、記録ファイルに書きます。
5. 最後に、次の問いに答えます。`create()`・`shared()`・`counterOf(…)` のうち、DI コンテナの「作って、取っておいて、渡す」にいちばん近いのはどれですか。なぜですか。

## 9. Day 5 の完了チェック

次の項目がそろえば、Day 5 は完了です。短縮して実施するときは、「この日の要点」を読むだけで完了です。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1（講師が確認）：**動かす前の予想と理由・実行結果・予想と違っていた理由** が `notes/day5.md` に書いてある（予想は外れていてよい）
- 演習1（JUnit で確認）：**`DailyReceptionTest` が4件すべて緑** になった。書き換える前の2つの問いにも答えてある
- 演習2（講師が確認）：(a)〜(f) の **予想と理由・実行結果** と、(f) の矢印の図、最後の問いの答えが書いてある（予想は外れていてよい）
</div>

## 10. まとめ

{% include figure.html src="day5/summary.svg" alt="Day5のまとめ。1：new。動いた回数だけ、新しい実体ができる。2：ファクトリメソッド。新しく作ることも使い回すこともあるので、比べるときは equals を使う。3：状態をみんなで使うもの。どの範囲で1つにするかを決め、組み立てる場所で1つ作って渡す。4：DI コンテナ。作る・取っておく・渡すを引き受ける、大きな Factory。" caption="図5-4　Day 5 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

この日は、**共有すべき状態**（採番器の番号）を、1つにして渡しました。次の Day 6 では、逆に、**共有してはいけない状態** を1つのものに持たせると、何が起きるかを見ます。
