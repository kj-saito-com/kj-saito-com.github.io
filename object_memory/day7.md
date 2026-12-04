---
layout: default
title: "Day 7: いつまで生きるか：オブジェクトの寿命"
---
# Day 7: いつまで生きるか：オブジェクトの寿命

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 変数名を使える範囲（**スコープ**）と、実体が残る長さ（**寿命**）は、別のもの
2. **GC ルート**（実行中のメソッドのローカル変数や、`static` フィールドなど）から矢印をたどって届く間、実体は回収されない
3. ものを取っておくときは、**どこに置くか** と **いつ取り除くか** を、要る長さに合わせて決める
</div>

## この日のゴール

- スコープと寿命の違いを説明できる
- GC ルートから矢印をたどって、ある実体が回収の対象になるかどうかを判断できる
- 画面で使うものを、リクエストとセッションのどちらに置くか、いつ取り除くかを決められる

**準備**：Day 7 の演習は `com.example.objmem.day7` パッケージにあります。

## 1. どこもおかしく見えないコード

商品を注文する画面を作ります。商品と数量を入れて「追加」を押すと、明細が1行ずつ増えます。全部入れたら「注文する」、やめるなら「取り消す」を押します。

「追加」を何度か押す間、入力中の注文を、どこかに取っておかなければなりません。ボタンを押すたびに、ブラウザからサーバーへ **リクエスト**（1回ごとの依頼）が届き、1回の処理が終わると、ローカル変数はなくなるからです。

そこで、**セッション** に取っておきます。セッションは、ログインしてからログアウトするまで、サーバーが利用者のために取っておく入れ物です。ブラウザは、リクエストのたびに **セッション ID** という番号を送ります。サーバーは、その番号で入れ物を探します。入力中の注文は、その人だけが使うものなので、置き場所として自然です。

演習では、Web サーバーを使わずに、小さなクラスで同じ動きを作ります。

```java
/** ログインしてからログアウトするまで、サーバーが取っておく入れ物 */
public class Session {

    private final Map<String, Object> attributes = new ConcurrentHashMap<>();   // 名前 → 取っておくもの

    public void setAttribute(String name, Object value) {
        attributes.put(name, value);
    }

    public Object getAttribute(String name) {   // なければ null
        return attributes.get(name);
    }

    public void removeAttribute(String name) {
        attributes.remove(name);
    }
}
```

```java
/** サーバーが持っている、セッションの一覧 */
public class SessionStore {

    private static final Map<String, Session> SESSIONS = new ConcurrentHashMap<>();   // セッション ID → セッション

    public static void login(String sessionId, String userName) {
        Session session = new Session();
        session.setAttribute("user", userName);
        SESSIONS.put(sessionId, session);
    }

    public static Session get(String sessionId) {
        return SESSIONS.get(sessionId);
    }
    // logout は、SESSIONS から取り除く（省略）
}
```

注文の入力画面の処理は、`OrderScreen` に書きます。`OrderScreen` はアプリに1つだけ作り、みんなで使います。自分のフィールドには何も持たないので、ほかの人の注文とは混ざりません（Day 6）。

```java
public class OrderScreen {

    /** 「追加」ボタンを押したとき。入力中の注文がなければ作り、明細を1行足す。 */
    public String addItem(Session session, String productName, int quantity) {
        Order order = (Order) session.getAttribute("order");
        if (order == null) {
            order = new Order();
            session.setAttribute("order", order);
        }
        order.addItem(new OrderItem(productName, quantity));
        return "入力中：" + order;
    }

    /** 「注文する」ボタンを押したとき。 */
    public String complete(Session session) {
        Order order = (Order) session.getAttribute("order");
        if (order == null) {
            return "入力中の注文はありません";
        }
        // ここで、注文をデータベースに登録する（省略）
        return "注文しました：" + order;
    }

    /** 「取り消す」ボタンを押したとき。 */
    public String cancel(Session session) {
        return "注文を取り消しました";
    }
}
```

佐藤さんが、ログインしたまま、続けて2回注文します。

```java
OrderScreen screen = new OrderScreen();
SessionStore.login("S001", "佐藤");

// 1回目の注文
System.out.println(screen.addItem(SessionStore.get("S001"), "ノート", 2));
System.out.println(screen.complete(SessionStore.get("S001")));

// しばらくして、ログインしたまま、2回目の注文をする
System.out.println(screen.addItem(SessionStore.get("S001"), "ペン", 1));
System.out.println(screen.complete(SessionStore.get("S001")));
```

**動かす前に**、記録ファイル `notes/day7.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 4行目（2回目の「注文しました」）には、何と表示されると思いますか
2. 1回目の「注文しました」が表示されたあと、1回目の注文の実体は、まだ残っていると思いますか

## 2. 動かす

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。結果を `notes/day7.md` の「演習1：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
入力中：[ノート×2]
注文しました：[ノート×2]
入力中：[ノート×2, ペン×1]
注文しました：[ノート×2, ペン×1]
```

**2回目の注文に、1回目のノートが入りました。** 佐藤さんには、ノートが2回届きます。例外は出ません。1回だけ注文して確かめると、正しく動いているように見えます。

</details>

## 3. 矢印の図で見る

なぜその結果になったのかを、図で確かめます。2回目の注文で、「追加」を押したあとの図です。

<details markdown="1">
<summary>実行結果を確かめたら開く：図7-1と、その説明</summary>

{% include figure.html src="day7/session.svg" alt="2回目の注文で「追加」を押したあとの図。static フィールド SESSIONS から、セッションの一覧、佐藤さんのセッションとたどれる。セッションの order の欄は、1回目に作った注文を指したままである。そのため、2回目に足したペンは、1回目のノートと同じ注文に入った。" caption="図7-1　2回目の「追加」は、1回目の注文に明細を足している" %}

1回目の「追加」で、注文を作り、セッションに取っておきました。「注文する」を押しても、セッションの `order` の欄は、**1回目の注文を指したまま** です。

2回目の「追加」では、`getAttribute("order")` が `null` ではないので、新しい注文を作りません。1回目の注文に、ペンを足しました。

利用者にとって、1回目の注文は「注文しました」で終わっています。しかし、**画面の上で終わったことと、実体がなくなることは、別** です。

予想と違っていたところを、`notes/day7.md` に書いておきましょう。予想が当たった人は、1回目の注文を指す矢印が、コードのどの行でできたのかを確かめてください。

</details>

## 4. 仕組み：スコープと寿命は、別のもの

### スコープは変数名の話、寿命は実体の話

| | 何の話か | 何で決まるか |
|---|---|---|
| **スコープ** | その **変数名を、コードのどこで使えるか** | 変数を宣言した場所。ローカル変数なら、宣言したところから、そのブロック（`{ }`）の終わりまで |
| **寿命** | その **実体が、いつまで残るか** | どこから指されているか |

`addItem` の中だけを見ると、`order` は短い間しか使わないように見えます。

```java
public String addItem(Session session, String productName, int quantity) {
    Order order = (Order) session.getAttribute("order");
    if (order == null) {
        order = new Order();
        session.setAttribute("order", order);   // セッションからも指す
    }
    // …
}   // order という名前を使えるのは、ここまで。注文の実体は、まだ残る
```

メソッドを抜けると、`order` という名前は使えなくなり、変数から出る矢印もなくなります。しかし、セッションからの矢印は残っています。「スコープを抜けたら、実体も消える」と思っていると、ここで間違えます。

### どこに持つかで、指し続ける長さが決まる

| 持つ場所 | いつまで指し続けるか |
|---|---|
| ローカル変数・引数 | 長くても、そのメソッドが終わるまで |
| フィールド | その実体が残っている間 |
| セッション | 取り除くか、セッションが終わるまで |
| `static` フィールド・シングルトンのフィールド | ふつうは、アプリが終わるまで |

どれも、途中で `null` を入れたり、別の実体に付け替えたりすれば、そこで指すのをやめます。

{% include figure.html src="day7/lifetime.svg" alt="左から右へ時間が進む。セッションは、ログインからログアウトまで続く。1回目の注文と2回目の注文が要るのは、それぞれ入力を始めてから完了するまでの短い間だけである。各リクエストのローカル変数は、もっと短い。ところが、1回目の注文の実体は、セッションが指しているので、入力を始めたときからログアウトまで残っている。" caption="図7-2　要る長さと、実際に残る長さ" %}

気をつけるのは、**長く生きるものが、短い間だけ使うものを指すとき** です。短い間だけ使うはずの注文も、セッションと同じだけ長く残ります。

## 5. GC ルートからたどれる間は、回収されない <span class="sec-core">★重点</span>

この節は、Day 8 で、メモリがあふれる原因の参照を探すときの前提になります。短縮して受講している人は、1節「どこもおかしく見えないコード」から3節「矢印の図で見る」までに、折りたたみも開いて、先に目を通してください（予想と実行は、しなくてかまいません）。

### 実体を片付けるのは、GC

Java では、要らなくなった実体を、自分で消すコードを書きません。**GC**（ガベージコレクション。garbage collection は「ごみ集め」の意味）という仕組みが、使われなくなった実体を見つけて、メモリを空けます。これを **回収** と呼びます。

GC は、「もう使わないつもり」かどうかを知りません。見るのは **矢印** だけです。

1. **GC ルート** と呼ばれる出発点から始める。GC ルートには、実行中のメソッドのローカル変数や、`static` フィールドなどがある
2. そこから出る矢印を、次々にたどる
3. **たどり着いた実体は、回収しない**。たどり着かなかった実体が、回収の対象になる

ここでたどる矢印は、変数やフィールド、`List` や `Map` に入れた、ふつうの参照です。**強参照** と呼びます。ほかに、回収のじゃまをしない特別な参照もあり、演習2の確認用のプログラムだけで使います。

### 完了したあとの注文を、たどってみる

1回目の注文の `complete` が終わった、すぐあとの図です。

{% include figure.html src="day7/reachable.svg" alt="1回目の注文を完了したあとの図。complete のローカル変数 order は、メソッドが終わって、なくなった。しかし、GC ルートの1つである static フィールド SESSIONS から、セッションの一覧、佐藤さんのセッション、注文、明細の順に、矢印をたどれる。たどれる間、注文と明細は回収されない。" caption="図7-3　GC ルートから、セッションを経由して、注文までたどれる" %}

| 実体 | GC ルートからの道のり | 回収の対象か |
|---|---|---|
| 注文 | `SESSIONS` → セッションの一覧 → セッション → 注文 | ならない |
| ノートの明細 | `SESSIONS` → セッションの一覧 → セッション → 注文 → 明細 | ならない |

図と表では、`Session` の中の `Map` と、注文の中の明細のリストを、省いて描いています。

注文から先にあるものは、**明細まで全部** 残ります。1本の矢印が、その先につながるものを、まとめて残しています。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>

- 注文を回収の対象にするには、GC ルートからの道のりを、**すべて** 切ります。1つ切っても、別の道のりがあれば残ります
- 大切なのは「どこかから指されているか」ではなく、**GC ルートからたどれるか** です。たどれない実体からの矢印は、数えません
- 回収の対象になっても、**すぐに消えるとは限りません**。いつ回収するかは、Java が決めます
</div>

### 確認の問い

`notes/day7.md` の「GC ルートからたどれる間は、回収されない：確認の問い」に、答えと理由を書いてください。**GC ルートからの道のりを、`変数 → 実体 → 実体` の形で書きます**。

1. 次の `print` を呼びました。`print` が終わったあと、この注文は、回収の対象になりますか

   ```java
   void print() {
       Order order = new Order();
       System.out.println(order);
   }
   ```

2. 図7-3 の注文を、回収の対象にする方法を、2つ挙げてください。それぞれ、どの矢印が外れますか。佐藤さんが、このあとも買い物を続けるなら、どちらを選びますか
3. `history` は、`static` フィールドの `ArrayList` です。`session` は、ログイン中の佐藤さんのセッションを指すローカル変数です。次のコードを書いたメソッドが終わったあと、この注文は、回収の対象になりますか

   ```java
   Order order = new Order();
   session.setAttribute("order", order);
   history.add(order);
   history.remove(order);
   order = null;
   ```

## 6. 直す：どこに置き、いつ取り除くか

演習1とは別の例で見てみましょう。商品を検索して、10件ずつ表示する画面です。

```java
// 悪い例：検索結果の一覧を、全件、セッションに取っておく
public class SearchScreen {

    private static final int PAGE_SIZE = 10;

    /** 「検索」ボタンを押したとき。1ページ目を返す。 */
    public List<Product> search(Session session, String keyword) {
        session.setAttribute("result", productDao.findAll(keyword));   // 当てはまる商品を、全件
        return page(session, 1);
    }

    /** ページ番号を押したとき。 */
    public List<Product> page(Session session, int pageNo) {
        List<Product> result = (List<Product>) session.getAttribute("result");
        int from = (pageNo - 1) * PAGE_SIZE;
        return result.subList(from, Math.min(from + PAGE_SIZE, result.size()));
    }
}
```

ページをめくるたびにデータベースを読まなくて済むので、よさそうに見えます。ところが、**タブを2つ開く** と困ります。同じブラウザのタブは、ふつう、**同じセッションを使う** からです。

1. タブ A で「ノート」を検索する（35件。4ページある）
2. タブ B で「ペン」を検索する（12件。2ページある）
3. タブ A に戻って、ページ番号を押す

{% include figure.html src="day7/tabs.svg" alt="タブ A で「ノート」を検索し、そのあとタブ B で「ペン」を検索した図。2つのタブは、同じセッションを使う。セッションの result の欄は1つしかないので、はじめはノートの検索結果35件を指していたが、ペンの検索結果12件へ付け替わった。タブ A で2ページ目を開くと、ペンの2ページ目が出る。" caption="図7-4　2つのタブが、同じ result の欄を使っている" %}

| タブ A で押したもの | 起きること |
|---|---|
| 2ページ目 | 「ノート」の画面なのに、**ペンの2ページ目** が出る |
| 4ページ目 | ペンは2ページしかないので、`subList` が **例外を投げ、エラー画面になる** |

しかも、35件や12件で済むとは限りません。何千件もの一覧を置けば、画面を離れたあとも、セッションが終わるまで残ります。

### どこに：要る長さに合う場所を選ぶ

この例は、検索結果を取り除く処理を足しても直りません。**そもそも、セッションに置くものではない** からです。

ページをめくるときに要るのは、「何を検索していて、何ページ目か」だけです。これは、リクエストで送れます。ページ番号のリンクを `/products?keyword=ノート&page=2` のようにしておくと、タブごとに自分の条件を持てます。

```java
// 良い例：条件はリクエストで受け取り、要る10件だけを読む
public List<Product> page(String keyword, int pageNo) {
    int offset = (pageNo - 1) * PAGE_SIZE;   // 読み飛ばす件数
    return productDao.findPage(keyword, PAGE_SIZE, offset);
}
```

データベースは毎回読みますが、読むのは10件だけです。読んだ一覧は、画面に出したら要らなくなり、セッションには残りません。

置き場所は、次の順に考えます。

1. **リクエストで足りるか**：検索の条件やページ番号のように、画面から送れるなら、リクエストで受け取る
2. **足りなければ、セッションに置く**：入力中の注文のように、いくつものリクエストにまたがって、その人だけが使うもの。タブの間で共有されることも考える
3. **みんなで使うものだけを、シングルトンや `static` に置く**：商品の分類の一覧のように、だれが見ても同じもの（Day 6）

### いつまで：入れる処理と、取り除く処理を対で書く

セッションに置くと決めたら、`setAttribute` を書いたときに、**いつ `removeAttribute` するか** も決めて、その場で書きます。

1節「どこもおかしく見えないコード」の注文も、入力が終わったところで取り除けば、道のりが切れます。次の図は、`removeAttribute` を呼んだ `complete` が **終わったあと** です。`complete` が動いている間は、ローカル変数 `order` も注文を指しているので、まだたどれます。

{% include figure.html src="day7/removed.svg" alt="セッションから order を取り除き、complete が終わったあとの図。complete のローカル変数 order も、なくなっている。static フィールド SESSIONS から、佐藤さんのセッションまではたどれて、ログインした人の名前も残っている。しかし、セッションから注文への矢印はなくなった。注文と明細は、GC ルートからたどれないので、回収の対象になる。" caption="図7-5　セッションから取り除くと、注文までの道のりが切れる" %}

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **変数に `null` を入れれば、実体が消えると思う**：消えるのは、その変数から出る矢印だけです。セッションからの矢印は残ります
- **取り除く処理を、1つの終わり方にしか書かない**：終わり方は、1つとは限りません。どんな終わり方があるかを、先に書き出します
- **セッションは、画面やタブごとにあると思う**：同じブラウザのタブは、ふつう、同じセッションを使います。入力中の注文も、2つのタブで同時に入力すると、1つの注文に混ざります。別々に入力できるようにするなら、注文ごとに番号を付けて画面から送り、セッションの中でも番号で分けて取っておきます
</div>

利用者が、「注文する」も「取り消す」も押さずに、画面を離れることもあります。そのときは、取り除く処理が呼ばれず、セッションが終わるまで注文が残ります。残ったものが増えると何が起きるか、どう備えるかは、Day 8 で学びます。

## 7. フレームワークでは

使ったことがないものは、「そういう場面がある」と知っておけば十分です。

Spring にも「request スコープ」「session スコープ」という言葉があります。4節「仕組み：スコープと寿命は、別のもの」の、変数名を使える範囲のことでは **ありません**。**Bean をどの単位で1つ作り、いつまで使うか** を表します。同じ「スコープ」でも、こちらは寿命と共有の範囲の話です。

| 持つ場所 | いつまで残るか | 気をつけること |
|---|---|---|
| リクエスト（`Model`、request スコープの Bean など） | 1つのリクエストの処理が終わるまで | 次のリクエストでは使えない |
| HTTP セッション（`HttpSession`、session スコープの Bean など） | ログアウトなどでセッションを終わらせるか、決めた時間、使われないまま過ぎるまで | タブの間で共有される。大きなものを入れると、**セッションの数だけ** 残る |
| singleton の Bean のフィールド、`static` フィールド | ふつうは、アプリが終わるまで | 利用者ごとのものを置かない |

| 場面 | 何が起きるか | 気をつけること |
|---|---|---|
| Spring MVC の `@SessionAttributes` で、入力中のフォームを取っておく | いくつもの画面にまたがって、同じフォームを使える。自動では取り除かれない | 終わったら、`SessionStatus` の `setComplete()` を呼ぶ。完了と取り消しの、どちらでも呼ぶ |
| session スコープの Bean に、入力中のデータを持つ | Bean は、セッションが終わるまで残る | 入力が終わったら、中のデータを空にするか、Bean をセッションから取り除く |
| Spring Data の `Pageable` で、一覧をページに分ける | `?page=1&size=10` のようなリクエストの値を受け取り、そのページの分だけを読む（ページ番号は、ふつう0から数える） | 検索の条件も、リンクに付けて送る |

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
- Python で、メソッドに `@functools.lru_cache` を付けると、結果と一緒に、引数の `self` もキャッシュ（あとで使うために取っておく入れ物）に入ります。キャッシュはクラスの側にあるので、使い終わった実体も、キャッシュから外れるまで残ります
</div>

## 9. 演習

演習は2つです。予想や答えは、記録ファイル `notes/day7.md` に書きます。5節「GC ルートからたどれる間は、回収されない」の確認の問いは<span class="sec-core">★重点</span>で、短縮して実施するときも必ずやります。

### 演習1：入力が終わった注文を、セッションに残さない

1節「どこもおかしく見えないコード」の `OrderScreen` を直します。

- **ファイル**：`src/main/java/com/example/objmem/day7/OrderScreen.java`
- **書き換える場所**：`complete` と `cancel` の中の `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day7/OrderScreenTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day7.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day7.md` に書きます。
   - `complete` だけを直して、`cancel` を直さないと、利用者がどんな操作をしたときに、何が起きますか
   - 注文が完了したら `SessionStore.logout` を呼ぶ、という直し方でも、注文はセッションと一緒にたどれなくなります。この直し方だと、利用者は何に困りますか
3. `OrderScreenTest` を実行します。6件のうち3件が赤になることを確かめます。
4. `complete` と `cancel` を直します。条件は次のとおりです。
   - 注文を完了するか、取り消したら、その注文はセッションに残らない。次の注文は、空の状態から始まる
   - セッションにあるほかのもの（ログインした人の名前など）は残る
   - 1つのセッションで注文を入力する画面（タブ）は、同時に1つしか開かないものとする
5. もう一度 `OrderScreenTest` を実行し、6件すべて緑になれば完成です。
6. `Exercise1Main` をもう一度実行し、2回目の注文がペンだけになることを確かめます。

### 演習2：GC ルートからたどれるかを読む

次の (a)〜(e) のメソッドが **終わったあと** に、調べる注文が、GC ルートからたどれるかを予想します。たどれなければ回収の対象になります。コードは動かさず、読んで答えます。`notes/day7.md` に、**予想と、GC ルートからの道のり**（なければ「なし」）を書きます。

3つの `static` フィールドを使います。(a) から順に実行し、前のメソッドで入れたものは、残っています。

```java
private static final List<Order> HISTORY = new ArrayList<>();
private static Order latest;
private static OrderItem popular;
```

```java
// (a)
Order order = new Order();

// (b)
Order order = new Order();
HISTORY.add(order);
order = null;

// (c)
Order order = new Order();
latest = order;
latest = new Order();

// (d)
Order order = new Order();
HISTORY.add(order);
latest = order;
HISTORY.remove(order);

// (e)
Order order = new Order();
order.addItem(new OrderItem("ノート", 2));
popular = order.getItems().get(0);
```

調べるのは、どれも **1行目で作った注文** です。`order` は、どれもメソッドの中のローカル変数です。注文（`Order`）は明細のリストを指し、リストは明細（`OrderItem`）を指しています。明細のフィールドは、商品名と数量だけです。

**手順**

1. (a)〜(e) の予想と道のりを、`notes/day7.md` の表に書きます。
2. `Exercise2Main` を実行して、「回収の対象になった」「残っている」の結果を表に書きます。
3. 予想と違っていたものがあれば、矢印の図を描いて、理由を記録ファイルに書きます。

`Exercise2Main` は、`System.gc()` で回収を頼んでから、GC が注文を「回収の対象」と判断したかを調べます。`System.gc()` は **頼むだけ** で、いつ回収するかを決めるのは Java です。この演習で結果を見るために使うもので、業務のコードでは呼びません。たどれない注文が「残っている」と表示されたら、GC がまだその注文を処理していないだけかもしれないので、もう一度実行してください。それでも変わらなければ、実行結果には「未確認」と書き、予想が合っていたかは、解答例の道のりと比べて確かめます。たどれる注文が回収されることは、ありません。

## 10. Day 7 の完了チェック

Day 7 は通常 Day です。次の項目がそろえば完了です。短縮して実施するときは、「この日の要点」と、5節「GC ルートからたどれる間は、回収されない」を読み、★の項目だけで完了です。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 演習1（講師が確認）：**動かす前の予想と理由・実行結果・予想と違っていた理由** が `notes/day7.md` に書いてある（予想は外れていてよい）
- 演習1（JUnit で確認）：**`OrderScreenTest` が6件すべて緑** になった。書き換える前の2つの問いにも答えてある
- ★ 5節「GC ルートからたどれる間は、回収されない」の確認の問い（講師が確認）：**3つの答えと、GC ルートからの道のり** が書いてある
- 演習2（講師が確認）：(a)〜(e) の **予想と道のり・実行結果** が書いてある（予想は外れていてよい）
</div>

## 11. まとめ

{% include figure.html src="day7/summary.svg" alt="4つのまとめ。1：スコープと寿命は別。変数名が使えなくなっても、ほかから指されていれば、実体は残る。2：GC ルートからたどる。実行中のメソッドのローカル変数や、static フィールドから矢印をたどり、届くものは回収されない。3：要る長さに合う場所に置く。リクエストで足りるものは、セッションに置かない。セッションは、タブの間で共有される。4：置くなら、取り除くときも決める。完了と取り消しなど、終わり方のすべてで取り除く。" caption="図7-6　Day 7 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

この日は、残ってしまう注文が1件だけでした。次の Day 8 では、取り除かれないものが増え続けると、メモリがどうなるかを見ます。
