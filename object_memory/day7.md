---
layout: default
title: "Day 7: いつまで生きるか：オブジェクトの寿命"
---
# Day 7: いつまで生きるか：オブジェクトの寿命

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 実体がいつまで残るかは、**どこから指されているか** で決まる
2. **GC ルート**（実行中のメソッドのローカル変数や、`static` フィールドなど）から矢印をたどって届く間、実体は回収されない
3. 長く生きるものに何かを取っておくときは、**何を** 取っておき、**いつ取り除くか** を、一緒に決める
</div>

## この日のゴール

- ローカル変数・フィールド・`static` フィールドが、それぞれいつまで実体を指し続けるかを説明できる
- GC ルートから矢印をたどって、ある実体が回収の対象になるかどうかを判断できる
- シングルトンに取っておくものを、必要な内容だけの不変の写しにし、使い終わったら取り除くように書ける

**準備**：Day 7 の演習は `com.example.objmem.day7` パッケージにあります。シングルトンは [Day 6](day6) の4節「仕組み：いくつあり、誰と共有しているか」で説明しています。

## 1. どこもおかしく見えないコード

注文の編集画面を作ります。担当者が編集している間も、ほかの担当者は、注文の一覧画面を見ています。一覧画面には、**編集を始めたときの内容** を出します。まだ保存していない、編集の途中の内容は出しません。

一覧画面を出すたびにデータベースを読まなくて済むように、編集中の注文を `OrderCache` に取っておきます。このように、あとですぐに取り出せるように取っておく入れ物を、**キャッシュ** と呼びます。

```java
/** 編集中の注文を取っておくキャッシュ。アプリに1つだけ作り、すべての画面で使う */
public class OrderCache {

    private static final OrderCache INSTANCE = new OrderCache();

    private final Map<String, Order> orders = new ConcurrentHashMap<>();   // 注文番号 → 注文

    private OrderCache() {
    }

    /** アプリに1つだけの OrderCache を返す。 */
    public static OrderCache getInstance() {
        return INSTANCE;
    }

    /** 編集中の注文を取っておく。 */
    public void put(Order order) {
        orders.put(order.getOrderId(), order);
    }

    /** 編集中の注文の内容を、一覧画面に出す形で返す。 */
    public String show(String orderId) {
        Order order = orders.get(orderId);
        return order == null ? "編集中ではありません" : order.toString();
    }

    /** 取っておいている注文の件数を返す。 */
    public int size() {
        return orders.size();
    }
}
```

編集中の注文は、担当者みんなで見るものなので、シングルトンに1つだけ置きます（Day 6）。`ConcurrentHashMap` は、いくつものスレッドから同時に出し入れできる `Map` です。守られるのは `Map` への出し入れで、中に入れた注文の読み書きまでは守られません。

編集画面を表す `EditScreen` は、担当者が画面を開くたびに、1つ作ります。

```java
public class EditScreen {

    private final Order order;   // 編集中の注文

    public EditScreen(Order order) {
        this.order = order;
    }

    /** 画面を開く。 */
    public void open() {
        OrderCache.getInstance().put(order);
    }

    /** index 番目（先頭は 0）の明細の数量を変える。 */
    public void changeQuantity(int index, int quantity) {
        order.getItems().get(index).setQuantity(quantity);
    }

    /** 画面を閉じる。閉じたあとの画面は使わない。 */
    public String close() {
        return order.getOrderId() + "の編集を終えました";
    }
    // addItem は省略
}
```

注文 A001（ノート2冊とペン1本）を編集して、画面を閉じます。

```java
OrderCache cache = OrderCache.getInstance();

EditScreen screen = new EditScreen(loadOrder());   // 注文 A001 を読んで、画面を作る
screen.open();
System.out.println("開いたとき　　　：" + cache.show("A001"));

// 数量を変える。まだ保存していない
screen.changeQuantity(0, 5);
System.out.println("数量を変えたあと：" + cache.show("A001"));

// 編集を終えて画面を閉じる。画面は、もう使わない
System.out.println(screen.close());
screen = null;
System.out.println("閉じたあと　　　：キャッシュに" + cache.size() + "件");
```

**動かす前に**、記録ファイル `notes/day7.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 「数量を変えたあと」のノートの数量は、いくつと表示されると思いますか
2. 「閉じたあと」のキャッシュは、何件だと思いますか。そのとき、注文 A001 の実体は、まだ残っていると思いますか

## 2. 動かす

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。

```
開いたとき　　　：A001[ノート×2, ペン×1]
数量を変えたあと：A001[ノート×5, ペン×1]
A001の編集を終えました
閉じたあと　　　：キャッシュに1件
```

困ったことが、2つ起きています。

- まだ保存していない数量（5）が、**ほかの担当者の一覧画面に出てしまいます**
- 画面を閉じて、変数も `null` にしたのに、**注文がキャッシュに残っています**。一覧画面では、いつまでも「編集中」のままです

結果を `notes/day7.md` の「演習1：実行結果」に書いて、次の図に進んでください。

## 3. 矢印の図で見る

数量を変えたあとの図です。

{% include figure.html src="day7/shared.svg" alt="変数 screen は編集画面を、static フィールド INSTANCE は OrderCache を指している。編集画面の order の欄と、OrderCache の Map の欄から出る矢印は、どちらも同じ1つの注文 A001 を指す。画面からノートの数量を 2 から 5 に変えると、キャッシュからたどっても 5 になっている。" caption="図7-1　画面とキャッシュが、同じ注文を指している" %}

`orders.put(…, order)` が `Map` に入れたのは、注文の複製ではなく、**同じ注文を指す矢印** です（Day 1）。画面から数量を変えれば、キャッシュからたどっても変わっています。

この図で、`screen` から出る矢印を消してみてください。編集画面には、どこからも矢印が届かなくなります。しかし、注文 A001 には、**キャッシュからの矢印が、まだ届いています**。`screen = null` で消えるのは、`screen` から出る矢印の1本だけです。

予想と違っていたところを、`notes/day7.md` に書いておきましょう。予想が当たった人は、注文 A001 に届く矢印が何本あり、それぞれコードのどの行でできたのかを確かめてください。

## 4. 仕組み：どこに持つかで、指し続ける長さが決まる

「変数の寿命」と「実体の寿命」は、別のものです。

- **変数の寿命** は、書いた場所で決まります
- **実体の寿命** は、どこから指されているかで決まります。変数が1つなくなっても、ほかから指されていれば残ります

変数の寿命は、次のとおりです。

| 持つ場所 | いつまで指し続けるか |
|---|---|
| ローカル変数・引数 | 長くても、そのメソッドが終わるまで |
| フィールド | その実体が残っている間。画面のフィールドなら、画面が残っている間 |
| `static` フィールド | ふつうは、アプリが終わるまで |
| シングルトンのフィールド | シングルトンが残っている間。ふつうは、アプリが終わるまで |
| `List` や `Map` の中 | 取り除くか、その `List` や `Map` がなくなるまで |

どれも、途中で `null` を入れたり、別の実体に付け替えたりすれば、そこで指すのをやめます。

{% include figure.html src="day7/lifetime.svg" alt="左から右へ時間が進む。アプリの起動から終了まで続くのは、static フィールドとシングルトンのフィールド。画面のフィールドは、画面を使っている間だけ。ローカル変数と引数は、メソッドが動いている間だけで、呼ぶたびに短い区間ができる。" caption="図7-2　持つ場所で、どれだけ長く指し続けるかが決まる" %}

気をつけるのは、**寿命の違うものを、矢印でつなぐとき** です。

| 矢印の向き | 起きること |
|---|---|
| 短いもの → 長いもの（画面が、シングルトンを指す） | 困らない。画面がなくなれば、矢印もなくなる |
| **長いもの → 短いもの**（シングルトンが、画面の注文を指す） | 短いはずの注文が、シングルトンと同じだけ長く残る |

1節「どこもおかしく見えないコード」は、2行目の形です。編集が終われば要らなくなる注文を、アプリが終わるまで生きる `OrderCache` が指しています。

## 5. GC ルートからたどれる間は、回収されない <span class="sec-core">★重点</span>

この節は、Day 8 で、メモリがあふれる原因の参照を探すときの前提になります。短縮して受講している人は、1節「どこもおかしく見えないコード」のコードと、3節「矢印の図で見る」の図7-1 を見てから読んでください。

### 実体を片付けるのは、GC

Java では、要らなくなった実体を、自分で消すコードを書きません。**GC**（ガベージコレクション。garbage collection は「ごみ集め」の意味）という仕組みが、使われなくなった実体を見つけて、メモリを空けます。これを **回収** と呼びます。

GC は、「もう使わないつもり」かどうかを知りません。見るのは **矢印** だけです。

1. **GC ルート** と呼ばれる出発点から始める。GC ルートには、実行中のメソッドのローカル変数や、`static` フィールドなどがある
2. そこから出る矢印を、次々にたどる
3. **たどり着いた実体は、回収しない**。たどり着かなかった実体が、回収の対象になる

ここでたどる矢印は、変数やフィールド、`List` や `Map` に入れた、ふつうの参照です。**強参照** と呼びます。ほかに、回収のじゃまをしない特別な参照もあり、演習2の確認用のプログラムだけで使います。

### 画面を閉じたあとの注文を、たどってみる

1節「どこもおかしく見えないコード」の、画面を閉じたあとの図です。`main` の変数 `cache` も、`INSTANCE` と同じ `OrderCache` を指していますが、`OrderCache` から先は同じなので、図では省いています。

{% include figure.html src="day7/reachable.svg" alt="画面を閉じたあとの図。変数 screen は null になり、編集画面を指す矢印はなくなった。編集画面は、どこからもたどれないので、回収の対象になる。一方、GC ルートの1つである static フィールド INSTANCE から、OrderCache、その中の Map、注文 A001、明細の順に、矢印をたどれる。たどれる間、注文と明細は回収されない。" caption="図7-3　GC ルートから、キャッシュを経由して、注文までたどれる" %}

| 実体 | GC ルートからの道のり | 回収の対象か |
|---|---|---|
| 編集画面 | ない（`screen` は `null`） | **なる** |
| 注文 A001 | `INSTANCE` → `OrderCache` → `Map` → 注文 A001 | ならない |
| ノートとペンの明細 | `INSTANCE` → `OrderCache` → `Map` → 注文 A001 → 明細のリスト → 明細 | ならない |

注文から先にあるものは、**明細まで全部** 残ります。1本の矢印が、その先につながるものを、まとめて残しています。

編集画面からも、注文へ矢印が出ています。しかし、編集画面そのものにたどり着けないので、この矢印は、注文を残す理由になりません。大切なのは「どこかから指されているか」ではなく、**GC ルートからたどれるか** です。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>

- 注文を回収の対象にするには、GC ルートからの道のりを、**すべて** 切ります。1つ切っても、別の道のりがあれば残ります
- 回収の対象になっても、**すぐに消えるとは限りません**。いつ回収するかは、Java が決めます
</div>

### 確認の問い

`notes/day7.md` の「GC ルートからたどれる間は、回収されない：確認の問い」に、答えと理由を書いてください。**GC ルートからの道のりを、`変数 → 実体 → 実体` の形で書きます**。

1. 次の `print` を呼びました。`print` が終わったあと、注文 B001 は、回収の対象になりますか

   ```java
   void print() {
       Order order = new Order("B001");
       System.out.println(order);
   }
   ```

2. 図7-3 の注文 A001 を、回収の対象にするには、どの矢印を外せばよいですか。それは、どんなコードになりますか
3. `history` は、`static` フィールドの `ArrayList` です。次のコードが終わったあと、注文 C001 は、回収の対象になりますか

   ```java
   Order order = new Order("C001");
   OrderCache.getInstance().put(order);   // 1節の OrderCache
   history.add(order);
   history.remove(order);
   order = null;
   ```

## 6. 直す：何を、いつまで取っておくか

演習1とは別の例で見てみましょう。会議室の予約画面です。予約を入力している間、ほかの人に「だれが、何という会議の予約を入力しているか」を見せるために、シングルトンの `InputBoard` に取っておきます。同じ会議室の予約画面は、同時に1つしか開かないものとします。

```java
// 悪い例：入力中の予約を、そのまま取っておく。取り除くところがない
public class InputBoard {

    // 会議室の名前 → 入力中の予約
    private final Map<String, Booking> inputs = new ConcurrentHashMap<>();

    public void start(Booking booking) {
        inputs.put(booking.getRoomName(), booking);
    }
}
```

`Booking` は、予約する人・会議の名前・参加者の一覧・配る資料などを持つ、可変の大きなオブジェクトです。

### 何を：必要な内容だけの、不変の写しにする

ほかの人に見せるのは、予約する人と、入力を始めたときの会議の名前だけです。それだけを持つ `record` に写し取って、取っておきます。

```java
/** 入力を始めたときの内容の写し */
public record InputInfo(String userName, String title) {
}
```

```java
// 良い例：必要な内容だけを写し取り、入力が終わったら取り除く
public class InputBoard {

    // 会議室の名前 → 写し
    private final Map<String, InputInfo> inputs = new ConcurrentHashMap<>();

    public void start(Booking booking) {
        InputInfo info = new InputInfo(booking.getUserName(), booking.getTitle());
        inputs.put(booking.getRoomName(), info);
    }

    /** 入力が終わったら呼ぶ（予約したときも、やめたときも）。 */
    public void finish(String roomName) {
        inputs.remove(roomName);
    }
}
```

このように、ある時点の内容を写し取ったものを、**スナップショット** と呼びます（写真に撮ることのたとえです）。写しにすると、よいことが3つあります。

- `Booking` を編集しても、写しは変わらない。`String` は不変なので、矢印を共有していても困らない（Day 4）
- `InputBoard` から `Booking` への矢印がなくなる。参加者の一覧や資料まで、一緒に残ることもない
- 不変なので、ほかのスレッドが読んでいる途中で、中身が変わることもない。`ConcurrentHashMap` が守らない「中に入れたもの」も、安全に読める

### いつまで：入れる処理と、取り除く処理を対で書く

写しにしても、取り除かなければ、**写しが残り続けます**。`put` を書いたら、「これは、いつ `remove` するか」を決めて、その場で書きます。決められないなら、シングルトンに取っておくものではないかもしれません。

`OrderCache` も同じように直すと、図は次のように変わります。

{% include figure.html src="day7/snapshot.svg" alt="2つの場面。編集中：変数 screen から編集画面、注文 A001 へとたどれる。キャッシュは、注文ではなく、開いたときの内容の写しを指している。写しのノートの数量は 2 のままで、注文のノートの数量だけが 5 になる。閉じたあと：変数 screen は null で、キャッシュの Map も空になった。編集画面・注文 A001・写しのどれにも、GC ルートからたどる矢印がないので、回収の対象になる。" caption="図7-4　写しを取っておき、閉じたら取り除く" %}

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **変数に `null` を入れれば、実体が消えると思う**：消えるのは、その変数から出る矢印だけです。メソッドがすぐ終わるなら、ローカル変数に `null` を入れる必要もありません
- **取り除く処理を、1つの終わり方にしか書かない**：「保存」のときだけ取り除いて、「取り消し」のときに忘れると、取り消した分が残ります。終わり方をすべて書き出して、どれでも取り除かれるかを確かめます
- **写しの中に、可変の実体を入れる**：`record` に `Booking` や可変の明細をそのまま入れると、矢印がつながったままです。編集も見えてしまい、実体も残ります（Day 3）
</div>

担当者が「閉じる」を押さずに、ブラウザを閉じてしまうこともあります。そのときは、取り除く処理が呼ばれません。取り除かれないものが増え続けると何が起きるか、どう備えるかは、Day 8 で学びます。

## 7. フレームワークでは

使ったことがないものは、「そういう場面がある」と知っておけば十分です。Web アプリでは、次の順に長く生きます。

| 持つ場所 | いつまで残るか | 気をつけること |
|---|---|---|
| リクエスト（Spring の request スコープの Bean など） | 1つのリクエストの処理が終わるまで | 次の画面では使えない。次の画面でも使うものは、セッションやデータベースに置く |
| HTTP セッション（session スコープの Bean など） | ログアウトなどでセッションを終わらせるか、決めた時間、使われないまま過ぎるまで | 画面を閉じただけでは、すぐには終わらない。検索結果の一覧のような大きなものを入れると、**セッションの数だけ** 残る。使い終わったら `removeAttribute` などで取り除く |
| singleton の Bean のフィールド、`static` フィールド | ふつうは、アプリが終わるまで | リクエストやセッションで使う実体を、`List` や `Map` に足したままにしない |

| 場面 | 何が起きるか | 気をつけること |
|---|---|---|
| singleton の Bean が、request スコープの Bean を受け取る | 長いものが、短いものを持つ形になる。`@RequestScope` を付けると、Spring は本物の代わりに **代理のオブジェクト**（プロキシ）を渡す。代理は、呼ばれるたびに、今のリクエストの本物につなぐ | singleton が指し続けるのは代理だけなので、リクエストごとの実体は残らない。代理から取り出した値を、singleton のフィールドに入れない |
| Spring の `@Cacheable` で、メソッドの結果を取っておく | 次に同じ引数で呼ぶと、メソッドを動かさずに、取っておいた結果を返す。アプリのメモリに置く簡単な設定では、**同じ実体** が返り、期限もない | 返ってきたものを書き換えない。元のデータを変えたときは、`@CacheEvict` で取り除く |

## 8. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 長く取っておく場所 | `static` フィールド・シングルトン | モジュールの変数 | モジュールの変数 |
| 取り除く | `map.remove(key)` | `map.delete(key)` | `del d[key]`・`d.pop(key, None)` |
| 矢印を外す | `x = null` | `x = null` | `x = None` |

JavaScript にも Python にも、たどれなくなった実体を自動で回収する仕組みがあります。「長く生きるものが指している間は残る」ことも、同じです。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript で、`window.addEventListener("resize", () => draw(order))` と書くと、ページを開いている間、`window` が関数を指し、関数が `order` を指し続けます。画面の部品を消しても、`order` は残ります。部品を消すときに、登録したのと **同じ関数** を `removeEventListener` に渡して外します
- Python で、メソッドに `@functools.lru_cache` を付けると、結果と一緒に、引数の `self` もキャッシュに入ります。キャッシュはクラスの側にあるので、使い終わった実体も、キャッシュから外れるまで残ります
</div>

## 9. 演習

演習は2つです。予想や答えは、記録ファイル `notes/day7.md` に書きます。5節「GC ルートからたどれる間は、回収されない」の確認の問いは<span class="sec-core">★重点</span>で、短縮して実施するときも必ずやります。

### 演習1：写しを取っておき、閉じたら取り除く

1節「どこもおかしく見えないコード」の `OrderCache` と `EditScreen` を直します。

- **ファイル**：`src/main/java/com/example/objmem/day7/` の `OrderCache.java` と `EditScreen.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分（`OrderCache` は、クラス全体を書き換えてかまいません）
- **テスト**：`src/test/java/com/example/objmem/day7/EditScreenTest.java`

注文の写しには、用意してある `OrderSnapshot` を使います。`OrderSnapshot.of(order)` で、注文の今の内容を写し取れます。明細まで写し取る、不変の `record` です。

```java
public record OrderSnapshot(String orderId, List<Item> items) {

    /** 明細1行を写し取ったもの。 */
    public record Item(String productName, int quantity) {
        // toString は省略
    }

    public OrderSnapshot {
        items = List.copyOf(items);
    }

    /** order の、今の内容を写し取る。 */
    public static OrderSnapshot of(Order order) {
        List<Item> items = order.getItems().stream()
                .map(item -> new Item(item.getProductName(), item.getQuantity()))
                .toList();
        return new OrderSnapshot(order.getOrderId(), items);
    }
    // toString は省略（注文と同じ形で表示する）
}
```

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day7.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day7.md` に書きます。
   - `OrderCache` に写しを入れるようにしても、`close` を直さないと、画面を閉じたあとに何が残りますか。GC ルートからの道のりも書いてください
   - 逆に、`close` で取り除くようにしても、注文をそのまま入れていると、編集している間に何が困りますか
3. `EditScreenTest` を実行します。6件のうち3件が赤になることを確かめます。
4. `OrderCache` と `EditScreen` を直します。条件は次のとおりです。
   - `show` は、編集画面を開いたときの内容を返す。そのあとで注文を編集しても変わらない
   - キャッシュに入れるものは、不変にする（テストでは確かめないので、講師が見て確かめる）
   - 編集画面を閉じたら、その注文はキャッシュに残らない。ほかの編集中の注文は残る
   - 同じ注文の編集画面は、同時に1つしか開かないものとする
5. もう一度 `EditScreenTest` を実行し、6件すべて緑になることを確かめます。そのあと、キャッシュに入れたものの型と、それが不変だといえる理由を、`notes/day7.md` に書きます。
6. `Exercise1Main` をもう一度実行し、「数量を変えたあと」のノートが 2 のままで、「閉じたあと」が0件になることを確かめます。

### 演習2：GC ルートからたどれるかを読む

次の (a)〜(e) のメソッドが **終わったあと** に、調べる注文が、GC ルートからたどれるかを予想します。たどれなければ回収の対象になります。コードは動かさず、読んで答えます。`notes/day7.md` に、**予想と、GC ルートからの道のり**（なければ「なし」）を書きます。

3つの `static` フィールドを使います。(a) から順に実行し、前のメソッドで入れたものは、残っています。

```java
private static final List<Order> HISTORY = new ArrayList<>();
private static Order latest;
private static OrderItem popular;
```

```java
// (a) 調べるのは A001
Order order = new Order("A001");

// (b) 調べるのは B001
Order order = new Order("B001");
HISTORY.add(order);
order = null;

// (c) 調べるのは C001
Order order = new Order("C001");
latest = order;
latest = new Order("C002");

// (d) 調べるのは D001
Order order = new Order("D001");
HISTORY.add(order);
latest = order;
HISTORY.remove(order);

// (e) 調べるのは E001
Order order = new Order("E001");
order.addItem(new OrderItem("ノート", 2));
popular = order.getItems().get(0);
```

`order` は、どれもメソッドの中のローカル変数です。注文（`Order`）は明細のリストを指し、リストは明細（`OrderItem`）を指しています。明細のフィールドは、商品名と数量だけです。

**手順**

1. (a)〜(e) の予想と道のりを、`notes/day7.md` の表に書きます。
2. `Exercise2Main` を実行して、「回収の対象になった」「残っている」の結果を表に書きます。
3. 予想と違っていたものがあれば、矢印の図を描いて、理由を記録ファイルに書きます。

`Exercise2Main` は、`System.gc()` で回収を頼んでから、GC が注文を「回収の対象」と判断したかを調べます。`System.gc()` は **頼むだけ** で、いつ回収するかを決めるのは Java です。この演習で結果を見るために使うもので、業務のコードでは呼びません。たどれない注文が「残っている」と表示されたら、GC がまだ動いていないだけかもしれないので、もう一度実行してください。それでも変わらなければ、実行結果には「未確認」と書き、予想が合っていたかは、解答例の道のりと比べて確かめます。たどれる注文が回収されることは、ありません。

## 10. Day 7 の完了チェック

Day 7 は通常 Day です。次の項目がそろえば完了です。短縮して実施するときは、「この日の要点」と、5節「GC ルートからたどれる間は、回収されない」を読み、★の項目だけで完了です。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1（講師が確認）：**動かす前の予想と理由・実行結果・予想と違っていた理由** が `notes/day7.md` に書いてある（予想は外れていてよい）
- 演習1（JUnit で確認）：**`EditScreenTest` が6件すべて緑** になった。書き換える前の2つの問いにも答えてある
- 演習1（講師が確認）：**キャッシュに入れたものが不変** で、その理由が `notes/day7.md` に書いてある
- ★ 5節「GC ルートからたどれる間は、回収されない」の確認の問い（講師が確認）：**3つの答えと、GC ルートからの道のり** が書いてある
- 演習2（講師が確認）：(a)〜(e) の **予想と道のり・実行結果** が書いてある（予想は外れていてよい）
</div>

## 11. まとめ

{% include figure.html src="day7/summary.svg" alt="Day7のまとめ。1：変数と実体は別。変数がなくなっても、別のところから指されていれば、実体は残る。2：GC ルートからたどる。ローカル変数や static から始めて、届くものは回収されず、届かないものは回収の対象になる。3：寿命の長いものに注意する。static やシングルトンが指すと、外すまで残り、画面を閉じただけでは消えない。4：取っておくときに決める。何を（必要な内容の、不変の写し）と、いつまで（取り除くとき）。入れる処理と、対で書く。" caption="図7-5　Day 7 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

この日は、残ってしまう注文が1件だけでした。次の Day 8 では、取り除かれないものが増え続けると、メモリがどうなるかを見ます。図7-3 を、もう一度使います。
