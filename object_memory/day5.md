---
layout: default
title: "Day 5: 誰が作るか：new と Factory、DI コンテナ"
---
# Day 5: 誰が作るか：new と Factory、DI コンテナ

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. オブジェクトを **誰が作るか** で、実体がいくつできるかが変わる。`new` は毎回新しく作る。**Factory**（作る役目を持つもの）は、毎回新しく作ることも、前に作ったものを使い回すこともある
2. 使い回す理由は、主に2つ。**状態をみんなで使うため** と、**作るのに手間がかかるため**。どちらも、どの範囲で使い回すかを決め、組み立てる場所で1つ作って、使う側に渡す
3. **DI コンテナ** は、部品を作ることと、使う側に渡すことをまとめて引き受ける、大きな Factory と考えられる
</div>

## この日のゴール

- コードを読んで、実体を誰が作り、いくつできるかを、矢印の図で説明できる
- 「作る役目」と「使い回すかどうか」を、分けて考えられる
- 状態を持つオブジェクトを「どの範囲で1つにするか」決めて、使う側に渡すように書ける
- DI コンテナが、自分で書く「組み立てるコード」の何を引き受けているかを説明できる

**準備**：Day 5 の演習は `com.example.objmem.day5` パッケージにあります。「参照」と「矢印」の意味は [Day 1](day1) の4節「仕組み：変数は何を持っているか」で説明しています。

## 1. どこもおかしく見えないコード

注文ファイルを読み込んで、システムに取り込みます。取り込む前にすべての行を調べ、間違いが1つでもあれば、取り込みを中止します。間違いは最後にまとめて見せたいので、`ErrorList` という入れ物に集めます。

```java
/** 見つけたエラーを集める入れ物 */
public class ErrorList {

    private final List<String> messages = new ArrayList<>();

    /** エラーを1件足す。 */
    public void add(int lineNumber, String message) {
        messages.add(lineNumber + "行目：" + message);
    }

    /** 足した順に並んだエラーの一覧を、変更できないリストで返す。 */
    public List<String> getMessages() {
        return List.copyOf(messages);
    }
}
```

調べることは2つあり、1つずつクラスに分けています。商品名が書かれているかを調べる `ProductChecker` は、次のとおりです。

```java
public class ProductChecker {

    private final ErrorList errors = new ErrorList();

    /** 1行を調べ、間違いがあればエラーの入れ物に足す。 */
    public void check(OrderRow row) {
        if (row.productName().isBlank()) {
            errors.add(row.lineNumber(), "商品名がありません");
        }
    }
}
```

`OrderRow` は、ファイルの1行（何行目か・商品名・数量）を表す `record` です。数量が1以上かを調べる `QuantityChecker` も、条件とメッセージが違うだけで、同じ作りです。

1回の取り込みを表す `OrderImport` が、2つのチェックを順に呼びます。

```java
public class OrderImport {

    private final ErrorList errors = new ErrorList();
    private final ProductChecker productChecker = new ProductChecker();
    private final QuantityChecker quantityChecker = new QuantityChecker();

    /** すべての行を、上から順に調べる。 */
    public void run(List<OrderRow> rows) {
        for (OrderRow row : rows) {
            productChecker.check(row);
            quantityChecker.check(row);
        }
    }

    /** この取り込みで見つけたエラーを返す。 */
    public List<String> getErrors() {
        return errors.getMessages();
    }
}
```

3行のファイルを取り込みます。2行目は商品名がなく、3行目は数量が 0 です。

```java
List<OrderRow> rows = List.of(
        new OrderRow(1, "ノート", 2),
        new OrderRow(2, "", 1),
        new OrderRow(3, "ペン", 0));

OrderImport orderImport = new OrderImport();
orderImport.run(rows);

List<String> errors = orderImport.getErrors();
System.out.println("エラー：" + errors.size() + "件");
for (String error : errors) {
    System.out.println(error);
}
if (errors.isEmpty()) {
    System.out.println(rows.size() + "行を取り込みました");
} else {
    System.out.println("取り込みを中止しました");
}
```

**動かす前に**、記録ファイル `notes/day5.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 何と表示されると思いますか（エラーの件数と、最後の行）
2. `run` が終わったとき、`ErrorList` の実体は、いくつあると思いますか

## 2. 動かす

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。

```
エラー：0件
3行を取り込みました
```

2行目と3行目に間違いがあるのに、**エラーは0件** で、「取り込みました」と表示されました。例外も出ません。この演習では表示するだけですが、この結果を見て登録するシステムなら、商品名のない注文がそのまま登録されます。

結果を `notes/day5.md` の「演習1：実行結果」に書いて、次の図に進んでください。

## 3. 矢印の図で見る

{% include figure.html src="day5/separate.svg" alt="取り込みが、エラーの入れ物・商品のチェック・数量のチェックの3つを指している。取り込みが指す入れ物は、0件のまま。商品のチェックは、自分で作った別の入れ物を指し、2行目のエラーが入っている。数量のチェックも、自分で作った別の入れ物を指し、3行目のエラーが入っている。入れ物の実体は3つある。" caption="図5-1　それぞれが new したので、エラーの入れ物が3つある" %}

チェックは、きちんと動いていました。2行目と3行目のエラーも、入れ物に入っています。ただし、その入れ物は、`ProductChecker` と `QuantityChecker` が **それぞれ自分で作ったもの** です。`getErrors` が見るのは `OrderImport` が作った3つ目の入れ物で、そこには誰も足していません。

変数の名前は、3つのクラスのどれも `errors` です。名前が同じでも、`new` が3回動けば、実体は3つになります。**誰が作っていて、全部でいくつできるか** は、1つのクラスだけを読んでも分からず、使う側を並べて見て初めて分かります。

予想と違っていたところを、`notes/day5.md` に書いておきましょう。予想が当たった人は、`new ErrorList()` が動く場所を、コードの中で指さして確かめてください。

## 4. 仕組み：誰が作り、いくつできるか

### new は、動くたびに新しい実体を作る

`new` と書いた場所が1か所でも、そこを3回通れば、実体は3つできます。数えるのは、書いた回数ではなく **動いた回数** です。

### Factory は「作る役目」。使い回すかどうかは別の話

`new` の代わりに、実体を返すメソッドを呼んで受け取る書き方があります。このようなメソッドを **ファクトリメソッド** と呼びます（factory は「工場」の意味）。ファクトリメソッドや、ほかのオブジェクトを作る役目を持つクラスを、この教材ではまとめて **Factory** と呼びます。

「Factory から受け取れば、使い回しになる」とは限りません。毎回新しく作るものも、前に作ったものを返すものもあります。

| ファクトリメソッド | 返すもの |
|---|---|
| `HttpClient.newHttpClient()`（HTTP で通信する部品） | 呼ぶたびに、新しいクライアント |
| `Integer.valueOf(100)` | -128〜127 は、いつも同じ実体を使い回す。それ以外は、使い回すかどうか決まっていない（Day 2 の4節「仕組み：== と equals は、何を比べるか」） |
| `List.of("ノート")` | 変更できないリスト。新しく作るか使い回すかは、決まっていない |
| `LocalDate.of(2026, 4, 10)` | その日付。新しく作るか使い回すかに、頼ってはいけない |

呼ぶ側からは、中で `new` が動いたかどうかが見えません。どちらなのかが大切なときは、説明（Javadoc）で確かめます。`Integer` や `LocalDate` のような **不変** な値は、どちらでも動きが変わらないので、気にしなくてかまいません。比べるときに、`==` ではなく `equals` を使えば十分です。

{% include figure.html src="day5/makers.svg" alt="作り方は3つ。1つ目は new。使う側が自分で作り、動くたびに新しい実体ができる。2つ目はファクトリメソッド。作るメソッドに頼み、新しいことも使い回すこともある。3つ目は DI コンテナ。設定のとおりにコンテナが作って渡す。Spring では、何も指定しなければ、1つのコンテナの中で、登録した部品（Bean の定義）ごとに1つを使い回す。" caption="図5-2　誰が作るかと、いくつできるか" %}

### 使い回す理由は、主に2つ

**1つ目は、状態をみんなで使うためです。** **状態** とは、あとから変わり、次の動きに影響するデータのことです。`ErrorList` に集めたエラーが、これに当たります。みんなで同じ状態を見たいのに、実体がいくつもあると、1節「どこもおかしく見えないコード」のように **結果が間違います**。

**2つ目は、作るのに手間がかかるためです。** たとえば `HttpClient` は、一度つないだ接続を取っておき、同じ相手との次の通信でも使えます。通信のたびに新しいクライアントを作ると、接続もそのたびにやり直しです。結果は同じでも、**遅くなります**。

| 作るもの | いくつ作るか |
|---|---|
| 状態を持ち、**みんなで使いたい** もの（エラーの入れ物、画面で選択中の注文など） | 決めた範囲で1つだけ作り、渡す |
| 作るのに **手間がかかり**、みんなで使っても困らないもの（`HttpClient` など） | 1つ作って、使い回す |
| 状態を持ち、**別々に** したいもの（注文の下書きなど） | 使うごとに別の実体にする（Day 4） |
| どれにも当てはまらないもの（不変な値、計算だけをするクラスなど） | 1つでも、たくさんでもよい |

### どの範囲で1つにするか

「1つにする」ときは、**どの範囲で** 1つなのかを先に決めます。注文ファイルの取り込みで使う `ErrorList` は、「1回の取り込み」で1つです。

- チェックごとに1つでは、**狭すぎます**。エラーが別々の入れ物に分かれます
- アプリ全体で1つでは、**広すぎます**。次に取り込んだときも、前の取り込みのエラーが残っています

`HttpClient.newHttpClient()` で作ったクライアントは、取り込みや利用者ごとに変わる状態を持たないので、アプリ全体で1つにしても困りません。ただし、Cookie（ログイン中の利用者を見分けることなどに使う、小さなデータ）を覚える設定にすると、状態を持ちます。そのときは、Cookie が混ざってもよい範囲（1人の利用者など）で1つにします。

## 5. 直す：1つを作って、渡す

### 使う側は、作らずに受け取る

演習1とは別の例で見てみましょう。注文の一覧と詳細を、左右に並べた画面です。一覧で選んだ注文を、詳細に表示します。「いまどの注文を選んでいるか」は、`Selection` が持ちます。

```java
/** 画面で選択中の注文 */
public class Selection {

    private String orderId = "（未選択）";

    public void select(String orderId) {
        this.orderId = orderId;
    }

    public String getOrderId() {
        return orderId;
    }
}
```

```java
// 悪い例：一覧と詳細が、別々の「選択中の注文」を持つ
public class OrderTable {
    private final Selection selection = new Selection();

    public void click(String orderId) {
        selection.select(orderId);
    }
}

public class DetailPanel {
    private final Selection selection = new Selection();

    public String title() {
        return "注文 " + selection.getOrderId();
    }
}
```

一覧で A001 を選んでも、詳細の見出しは「注文 （未選択）」のままです。直すには、2つのクラスの中の `new` をやめて、コンストラクタで受け取ります。

```java
// 良い例：選択中の注文は、作らずに受け取る
public class OrderTable {
    private final Selection selection;

    public OrderTable(Selection selection) {
        this.selection = selection;
    }

    public void click(String orderId) {
        selection.select(orderId);
    }
}
```

`DetailPanel` も同じように直します。そして、画面を組み立てる場所で、1つだけ作って、両方に渡します。

```java
Selection selection = new Selection();       // 作るのは、ここだけ
OrderTable table = new OrderTable(selection);
DetailPanel detail = new DetailPanel(selection);

table.click("A001");
System.out.println(detail.title());          // 注文 A001
```

引数で渡るのは矢印なので（Day 1）、一覧の `selection` フィールドと、詳細の `selection` フィールドは、同じ1つの `Selection` を指します。Day 4 では、共有していたものを複製して別々にしました。この日は逆に、別々だったものを、**わざと共有** しています。

注文ファイルの取り込みも同じように直すと、図は次のように変わります。

{% include figure.html src="day5/shared.svg" alt="取り込みが、エラーの入れ物を1つ作り、商品のチェックと数量のチェックに渡している。取り込みと2つのチェックから出る矢印は、どれも同じ入れ物を指す。入れ物には、2行目と3行目のエラーが入っている。" caption="図5-3　1つを作って渡すと、エラーが同じ入れ物に集まる" %}

受け取る形にすると、使う側のクラスを試すのも楽になります。テストで `ErrorList` を渡してチェックを動かせば、何が足されたかを、渡した側から確かめられます。

### 組み立てる場所が増えたら

作るのに手間がかかるものも、直し方は同じです。在庫を問い合わせる `StockClient` と、配送を頼む `DeliveryClient` が、どちらも HTTP で通信するなら、`HttpClient` を1つ作って両方に渡します。

```java
HttpClient httpClient = HttpClient.newHttpClient();
StockClient stockClient = new StockClient(httpClient);
DeliveryClient deliveryClient = new DeliveryClient(httpClient);
```

アプリが大きくなると、部品の数も、部品に渡す部品の数も増えます。この組み立てのコードを、すべて自分で書くのは大変です。

**DI コンテナ** は、この組み立てを引き受ける仕組みです（DI は Dependency Injection の略で、「使う部品を、外から渡してもらう」こと）。Spring では、次のように書きます。

```java
@Configuration
public class ClientConfig {

    @Bean
    public HttpClient httpClient() {
        return HttpClient.newHttpClient();
    }

    @Bean
    public StockClient stockClient(HttpClient httpClient) {
        return new StockClient(httpClient);
    }

    @Bean
    public DeliveryClient deliveryClient(HttpClient httpClient) {
        return new DeliveryClient(httpClient);
    }
}
```

`@Bean` を付けたメソッドは、部品の作り方です。コンテナがこのメソッドを呼んで部品を作り、取っておきます。`stockClient` を作るときは、引数の型を見て、取っておいた `HttpClient` を渡します。`deliveryClient` にも、**同じもの** を渡します。上で手で書いた3行と、同じ組み立てです。

つまり DI コンテナは、「作る」「取っておく」「必要なところに渡す」をまとめて引き受ける、**大きな Factory** です。Spring では、何も指定しなければ、登録した部品ごとに1つを使い回します。使い方をくわしく覚える必要は、いまはありません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **受け取る形にしたのに、どこかに `new` が残っている**：`new QuantityChecker(new ErrorList())` と書くと、受け取る形でも、入れ物は別々です。直したら `new ErrorList` を検索して、作る場所が1か所かを確かめます
- **`static` にして、アプリ全体で1つにする**：エラーは集まるようになりますが、範囲が広がりすぎます。間違いを直したファイルを取り込んでも、前のエラーが残っていて、また中止になります。アプリ全体で1つのものに状態を持たせる注意は、Day 6 で学びます
- **通信のたびに `HttpClient.newHttpClient()` を呼ぶ**：Factory から受け取っていても、呼ぶたびに新しいクライアントができます。1つ作って、使う側に渡します
</div>

## 6. フレームワークでは

使ったことがないものは、「そういう場面がある」と知っておけば十分です。

| 場面 | 誰が作り、いくつできるか | 気をつけること |
|---|---|---|
| Spring の Bean（DI コンテナが作って管理する部品） | コンテナが作る。何も指定しなければ、1つのコンテナの中で、1つの Bean の定義につき1つを使い回す | 同じコンテナが動いている間は、ずっと同じ1つが使い回される。`ErrorList` のような「1回の処理ごと」のものや、「利用者ごと」のデータを、そのまま持たせない（Day 6） |
| Spring の Bean にするクラスを、自分で `new` する | 自分が作る。コンテナが管理しているものとは別の実体になる | 部品が自動で渡されず、`@Transactional`（トランザクションを始める印）なども効かない。コンテナから受け取って使う |
| データベースの接続（コネクションプール） | つなぐのに手間がかかるので、いくつか作って取っておき、`getConnection()` で貸し出す。このような使い回し方を **プール** と呼ぶ | 使い終わったら `close()` で返す。プールから借りた接続では、`close()` は「切る」ではなく「返す」になる。返し忘れると、貸し出せる接続がなくなる |
| MyBatis の Mapper（SQL を呼ぶインタフェース） | インタフェースを実装したものを、MyBatis が作る。Spring と組み合わせると、Bean として受け取れる | 実装のクラスを自分で書いたり、`new` したりしない |

Spring Boot の **自動設定** は、入れたライブラリなどを見て、コンテナが「何を作るか」まで自動で決める仕組みです。データベースにつなぐ部品などを、自分で作り方を書かなくても受け取れるのは、このためです。

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 新しい実体を作る | `new ErrorList()` | `new ErrorList()` | `ErrorList()` |
| 1つを作って渡す | コンストラクタで受け取る | コンストラクタや引数で受け取る | `__init__` や引数で受け取る |
| HTTP の接続を使い回す | `HttpClient` を1つ作って渡す | `fetch` は、接続の使い回しを裏側で引き受ける | `requests` なら、`requests.Session()` を1つ作って渡す。Cookie も覚えるので、利用者ごとに分ける |

表の `ErrorList` のようなふつうのクラスなら、どの言語でも、作る式が動いた回数だけ実体ができます。「1つを使いたければ、作って渡す」も同じです（JavaScript と Python では、前に作った実体を返すようにクラスを書くこともできます）。気をつけたいのは、**いつ動くか** が分かりにくい場所があることです。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- Python の `def check(row, errors=[]):` は、引数を省いて何度呼んでも、**同じ1つのリスト** を使い回します。引数の初期値は、関数を定義したときに1回だけ作られるからです。前に呼んだときのエラーが残るので、毎回新しくしたいときは、`errors=None` にしておき、関数の中で `if errors is None: errors = []` と書きます
- JavaScript の `function check(row, errors = [])` は、見た目は似ていますが逆で、引数を省くたびに **新しい配列** を作ります。1つに集めたいときは、外で作って渡します
- JavaScript のモジュールで `export const errors = [];` と書くと、モジュールは最初に読み込まれたときに1回だけ動くので、同じ実行環境の中で同じモジュールを `import` した側は、みんな同じ1つを使います。Python のモジュールに `errors = []` と書いたときも同じです。別のタブ、Worker（裏で別に動く JavaScript）、別のプロセス（別に動いているプログラム）は、実行環境が別なので共有しません。Java の `static` と同じく、範囲が広すぎないかを確かめます
</div>

## 8. 演習

演習は2つです。予想や答えは、記録ファイル `notes/day5.md` に書きます。

### 演習1：見つけたエラーを、1つの入れ物に集める

1節「どこもおかしく見えないコード」の取り込みを直します。

- **ファイル**：`src/main/java/com/example/objmem/day5/` の `ProductChecker.java`・`QuantityChecker.java`・`OrderImport.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day5/OrderImportTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day5.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day5.md` に書きます。
   - `ErrorList` は、どの範囲で1つにしますか。その範囲で1つ作るには、どのクラスが作るのがよいですか
   - `ErrorList` の `messages` を `static` にすると、2件のエラーが表示されるようになります。それでも困るのは、どんなときですか
3. `OrderImportTest` を実行します。5件のうち3件が赤になることを確かめます。
4. `ProductChecker` と `QuantityChecker` を、コンストラクタで `ErrorList` を受け取る形に直します。
5. `OrderImport` を直します。`ErrorList` を1つ作り、2つのチェックに渡すコンストラクタを書きます。条件は次のとおりです。
   - どのチェックで見つけたエラーも、`getErrors` に、見つけた順に入っている
   - 別の取り込みのエラーは混ざらない
   - 取り込みのたびに、新しい `OrderImport` を作る。1つの `OrderImport` で `run` を呼ぶのは1回だけとする
   - 行は、1行ずつ順に調べる（同時に呼ばれたときの話は Day 6）
6. もう一度 `OrderImportTest` を実行し、5件すべて緑になれば完成です。
7. `Exercise1Main` をもう一度実行し、2件のエラーが表示されて、取り込みが中止になることを確かめます。

手順4のあとは、`OrderImport` を直すまでコンパイルエラーが出ます。赤い印が付いた場所が、「入れ物を渡す必要がある場所」です。

### 演習2：実体をいくつ使っているかを読む

次の (a)〜(f) で何が表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day5.md` に、**予想と、その理由** を書きます。理由には、(a)〜(f) のそれぞれで、`Counter` の実体を **いくつ使ったか** を書きます。その場で新しく作ったものも、前に作ってあったものも数えます。

`Counter` は人数を数えるもので、`add()` を呼ぶたびに1人足し、それまでの合計を返します。`Gate` は会場の入口で、人が入るたびに、受け取った `Counter` で数えます。

```java
static class Gate {
    private final Counter counter;

    Gate(Counter counter) {
        this.counter = counter;
    }

    int enter() {
        return counter.add();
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

`computeIfAbsent(キー, 作り方)` は、キーに対応する値があればそれを返し、なければ作り方のとおりに作り、`Map` に入れてから返すメソッドです（値が `null` のときも「ない」と扱いますが、この演習では `null` を入れません）。

```java
// (a)
Counter a1 = new Counter();
Counter a2 = new Counter();
a1.add();
a1.add();
System.out.println(a2.add());

// (b)
create().add();
create().add();
System.out.println(create().add());

// (c)
shared().add();
shared().add();
System.out.println(shared().add());

// (d)
Counter d = create();
Gate d1 = new Gate(d);
Gate d2 = new Gate(d);
d1.enter();
d2.enter();
System.out.println(d1.enter());

// (e)
counterOf("east").add();
counterOf("west").add();
System.out.println(counterOf("east").add());

// (f)
Counter f = new Counter();
Gate f1 = new Gate(f);
Gate f2 = new Gate(create());
Gate f3 = new Gate(f);
f1.enter();
f2.enter();
System.out.println(f3.enter());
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
- 演習1（JUnit で確認）：**`OrderImportTest` が5件すべて緑** になった。書き換える前の2つの問いにも答えてある
- 演習2（講師が確認）：(a)〜(f) の **予想と理由・実行結果** と、(f) の矢印の図、最後の問いの答えが書いてある（予想は外れていてよい）
</div>

## 10. まとめ

{% include figure.html src="day5/summary.svg" alt="Day5のまとめ。1：new。動いた回数だけ、新しい実体ができる。2：Factory。作る役目のことで、毎回新しく作るものも、使い回すものもある。3：使い回すもの。理由は、状態をみんなで使うためと、作るのに手間がかかるため。範囲を決めて1つ作り、使う側に渡す。4：DI コンテナ。作る・取っておく・渡すを引き受ける、大きな Factory。" caption="図5-4　Day 5 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

この日は、**共有すべき状態**（1回の取り込みで見つけたエラー）を、1つの入れ物にして渡しました。次の Day 6 では、逆に、**共有してはいけない状態** を1つのものに持たせると、何が起きるかを見ます。
