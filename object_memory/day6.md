---
layout: default
title: "Day 6: いくつあり、誰と共有しているか：シングルトンと状態"
---
# Day 6: いくつあり、誰と共有しているか：シングルトンと状態

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 1つのものをみんなで使うときは、**そのフィールドに何を入れてよいか** を先に考える
2. 状態は、使う範囲に合わせて置く。**1回の呼び出しの間だけ** なら引数とローカル変数、**1回の処理の間** なら、その処理のために作った実体、**みんなで使う** なら1つの実体
3. Web アプリでは、いくつもの **スレッド**（処理を進める流れ）が同時に動く。1つの処理の途中で、いつ、ほかの処理が進むかは選べないので、共有の間違いは、**再現を待たずに、コードを読んで** 探す
</div>

## この日のゴール

- シングルトンとは何かと、Java での書き方を説明できる
- フィールド・`static` フィールド・ローカル変数が、それぞれいくつあり、誰と共有しているかを、図で説明できる
- 1つのものをみんなで使うクラスを見て、フィールドに入れてはいけないものを見つけ、直せる
- スレッドが同時に動くと何が起きるかを説明し、共有の間違いを、コードを読んで探せる

**準備**：Day 6 の演習は `com.example.objmem.day6` パッケージにあります。短縮して受講している人も、先に [Day 5](day5) の「この日の要点」を読んでください。演習2では、Spring Framework（Java のフレームワーク）の DI コンテナだけを使います。必要なライブラリは、演習のプロジェクトに入っています。

## 1. どこもおかしく見えないコード <span class="sec-core">★重点</span>

業務用のソフトを作っている monday.com で、実際に起きた話から始めます。レポートを自動で作る機能に **負荷テスト**（たくさん呼び出して、耐えられるかを見るテスト）をすると、文書への書き足しに失敗するエラーが、たくさん出ました。それまでは、誰も気づいていませんでした。**なぜ、ふだんは気づかず、負荷テストでたくさん出たのでしょうか。**

（出典：monday.com の開発者が2025年に公開した、英語の記事。原因も書いてあるので、リンクは、4節の最後の「実際に起きた話」に置きます）

この問いを頭に置いて、演習用のコードを見ていきます。実際の話とは、場面も、しくみも、起きることも変えてあります。

店の売上を管理する、社内のアプリを作っています。店長が「レポートを作る」ボタンを押すと、社内の文書を保管している **文書サービス** に新しい文書ができ、その店の売上が書き足されます。文書を作って書き込むのは、店長の代わりに動くアプリなので、アプリは、どの店の文書にも書き込めます。できた文書を店長が読むときは、自分の店の文書だけを見られます。文書サービスは、文書を **番号** で区別します。

文書を書く部品が、`DocumentWriter` です。`DocumentStore` は、この演習で使う、文書サービスの代わりです。`create` に題名を渡すと、題名だけが1行目に入った文書を作って、その番号を返します。番号は、1から順に付きます。`append` は、渡した番号の文書の最後に、1行を書き足します。

```java
public class DocumentWriter {

    private final DocumentStore store;

    private int documentId;   // 作った文書の番号

    public DocumentWriter(DocumentStore store) {
        this.store = store;
    }

    /** 新しい文書を作る。 */
    public void create(String title) {
        documentId = store.create(title);
    }

    /** 作った文書に、1行を書き足す。 */
    public void append(String line) {
        store.append(documentId, line);
    }
}
```

1つの文書に書き足すのは、1回とは限りません。書き足すたびに番号を渡さなくて済むように、`DocumentWriter` が、作った文書の番号を覚えておきます。

売上レポートを1つ作る処理は、`ReportTask` に書きます。ボタンが押されるたびに、1つ作り、`begin`、`writeSales` の順に呼びます（2つに分けてあるのは、このあと、処理が進む順番を変えて試すためです）。`SalesTable` は、店ごとの売上の表です。

```java
public class ReportTask {

    private final DocumentWriter writer;
    private final SalesTable sales;
    private final String shopName;

    public ReportTask(DocumentWriter writer, SalesTable sales, String shopName) {
        this.writer = writer;
        this.sales = sales;
        this.shopName = shopName;
    }

    /** レポートの文書を作る。 */
    public void begin() {
        writer.create(shopName + "の売上レポート");
    }

    /** 作った文書に、売上を書き足す（先に begin を呼んでいるものとする）。 */
    public void writeSales() {
        writer.append(shopName + "の今月：" + sales.thisMonth(shopName) + "万円");
        writer.append(shopName + "の先月：" + sales.lastMonth(shopName) + "万円");
    }
}
```

アプリで使う部品は、`AppParts` にまとめてあります。どの店のレポートも、書き込む先は同じ文書サービスです。そこで、`DocumentWriter` を作った人は、「文書サービスに書くための部品」として、ほかの部品と同じように `WRITER` を足しました。

```java
/** アプリで使う部品を、まとめたもの */
public class AppParts {

    public static final SalesTable SALES = new SalesTable();
    public static final DocumentStore STORE = new DocumentStore();
    public static final DocumentWriter WRITER = new DocumentWriter(STORE);
}
```

東京店の店長の佐藤さんと、大阪店の店長の鈴木さんが、同じころにボタンを押しました。すると、東京店の処理が終わる前に、大阪店の処理も進むことがあります。どこで入れ替わるかは、そのときしだいです。次のコードは、起こりうる順番の1つを、手で並べたものです。

```java
ReportTask tokyo = new ReportTask(AppParts.WRITER, AppParts.SALES, "東京店");
ReportTask osaka = new ReportTask(AppParts.WRITER, AppParts.SALES, "大阪店");

// 2つの処理が、続けて文書を作る
tokyo.begin();   // 1番の文書
osaka.begin();   // 2番の文書

// そのあとで、それぞれが売上を書き足す
tokyo.writeSales();
osaka.writeSales();

System.out.println("--- 1番の文書");
System.out.println(String.join("\n", AppParts.STORE.read(1)));   // 1行ずつ表示する
System.out.println("--- 2番の文書");
System.out.println(String.join("\n", AppParts.STORE.read(2)));   // 1行ずつ表示する
```

**動かす前に**、記録ファイル `notes/day6.md` の「演習1：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 1番の文書と2番の文書には、それぞれ何が入っていると思いますか（金額は書かなくてかまいません。題名と、どの店の売上が入るかを書きます）
2. `ReportTask`・`DocumentWriter`・`DocumentStore` の実体は、それぞれいくつあると思いますか。コードのどの行を見て、そう考えましたか

## 2. 動かす <span class="sec-core">★重点</span>

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。結果を `notes/day6.md` の「演習1：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
--- 1番の文書
東京店の売上レポート
--- 2番の文書
大阪店の売上レポート
東京店の今月：120万円
東京店の先月：100万円
大阪店の今月：80万円
大阪店の先月：90万円
```

**東京店の売上が、大阪店の文書に書き込まれました。** 佐藤さんのレポートは題名だけです。鈴木さんのレポートには、ほかの店の売上が入っています。例外は出ません。鈴木さんは、本当は見られないはずの、東京店の売上を見てしまいます。業務では、とても重い事故です。

</details>

## 3. 矢印の図で見る <span class="sec-core">★重点</span>

なぜその結果になったのかを、図で確かめます。

<details markdown="1">
<summary>実行結果を確かめたら開く：図6-1と、その説明、直し方を考える問い</summary>

{% include figure.html src="day6/shared.svg" alt="東京店の ReportTask と大阪店の ReportTask は、別々の実体。しかし、writer の欄から出る矢印は、どちらも同じ1つの DocumentWriter を指す。static フィールドの AppParts.WRITER も、同じ DocumentWriter を指す。DocumentWriter の documentId の欄は1つしかない。はじめは 1 だったが、大阪店の文書を作ったときに、2 で上書きされた。DocumentWriter は、1つの DocumentStore を指している。DocumentStore の1番の文書は題名だけで、2番の文書に、東京店と大阪店の売上が両方入っている。" caption="図6-1　1つの DocumentWriter を、2つの ReportTask で使っている" %}

`ReportTask` は2つありますが、`DocumentWriter` は1つです。1つしかない実体には、**`documentId` フィールドも1つしかありません**。

| 順番 | 動いたこと | `DocumentWriter` の `documentId` | 書き込まれる文書 |
|---|---|---|---|
| 1 | 東京店の `begin` | 1 | 1番を作る |
| 2 | 大阪店の `begin` | **2**（上書きされる） | 2番を作る |
| 3 | 東京店の `writeSales` | 2 | **2番**（大阪店の文書） |
| 4 | 大阪店の `writeSales` | 2 | 2番 |

東京店の `ReportTask` は、自分の文書の番号を知りません。番号は、みんなで使う `DocumentWriter` に任せていて、そこには、**最後に入れられた番号** しかありません。この順番では、大阪店の 2 です。

表の4つの順番を、1手ずつ追ってみましょう。`DocumentWriter` が覚えている番号と、実際に書き込まれる文書を、分けて見てください。これは、起こりうる順番の一例です。いつもこの順番で進むわけではありません。

{% include shared-writer-trace.html %}

予想と違っていたところを、`notes/day6.md` に書いておきましょう。予想が当たった人は、順番2で番号を上書きしたのが、コードのどの行かを確かめてください。

次に、直し方を考えます。文書の番号は、`begin` で決まり、あとで呼ばれる `writeSales` でも使います。`begin` のローカル変数に入れると、`begin` が終わったところでなくなってしまいます。図6-1 で、実体がそれぞれいくつあるかを見ながら、次の問いの答えを、`notes/day6.md` の「3節：番号の置き場所」に書いてください。まだ、コードは直しません。

- 2つのレポートの番号が混ざらないようにするには、`begin` で決まった番号を、`writeSales` まで、どの実体が持っておけばよいですか。その実体は、番号をどのメソッドから受け取り、どのメソッドに渡せばよいですか

</details>

続けて、次の問いの答えを、`notes/day6.md` の「3節：1人で試すと」に書いてください。

- 開発中に、自分1人で、1つのレポートができあがってから次を作る確認を、何度もしました。この間違いは見つかりません。なぜですか。順番の表を、東京店の `begin` と `writeSales` だけにして考えます

## 4. 仕組み：いくつあり、誰と共有しているか <span class="sec-core">★重点</span>

### シングルトン

アプリの中に1つだけ作り、みんなで使い回すオブジェクトを、**シングルトン**（singleton）と呼びます。1節「どこもおかしく見えないコード」の `DocumentWriter` がそうです。Java では、主に次の3つの作り方があります。

| 作り方 | なぜ1つになるか |
|---|---|
| `static` フィールドに入れておく（`AppParts` の形） | `static` フィールドはクラスに1つ。`AppParts.WRITER` と書けば、どこからでも、同じ1つを使える。コンストラクタを `private` にして、`getInstance()` で返す形にすると、外から `new` もできなくなる |
| `enum` で書く（`public enum TaxRule { INSTANCE; … }`） | `enum` の定数は、Java が1つだけ作る。外から `new` できない |
| DI コンテナに登録する | コンテナが1つ作って取っておき、みんなに同じものを渡す（Day 5） |

「1つ」の範囲は、作り方で違います。`static` フィールドと `enum` は、ふつう、**起動しているアプリ1つにつき1つ** です。同じアプリを2つ起動すれば、それぞれに1つずつあります。DI コンテナの場合は、**1つのコンテナの中で、登録した部品ごとに1つ** です。なお、`AppParts` の形では、ほかの場所で `new DocumentWriter(…)` と書けば、別の実体も作れます。1つなのは、みんなが `AppParts.WRITER` を使うからです。クラスそのものはふつうの書き方なので、**クラスだけを見ても、シングルトンとして使われるかどうかは分かりません**。

シングルトンそのものは、悪いものではありません。作るのが1回で済み、どこからでも同じものを使えます。困るのは、**人や処理によって違うものを、そのフィールドに入れたとき** です。

### 変数を書く場所で、いくつできるかが決まる

| 書く場所 | いくつできるか | 誰と共有するか |
|---|---|---|
| **ローカル変数・引数**（メソッドの中） | メソッドを呼ぶたびに1つ | 誰とも共有しない |
| **フィールド** | 実体1つにつき1つ | その実体を使う全員 |
| **`static` フィールド** | クラスに1つ | そのクラスを使う全員 |

シングルトンは実体が1つなので、ふつうのフィールドも1つだけで、そのシングルトンを使う全員が共有します。

ローカル変数の箱は、呼び出しごとに別々です。ただし、共有しないのは **箱** だけです。箱の中の矢印が、みんなで使っている実体を指していれば、その実体は共有しています（Day 1）。

### 同時に呼ばれたとき：スレッド

Web アプリでは、何人もの利用者の処理が、1つのアプリの中で同時に進みます。処理を進める1本の流れを、**スレッド** と呼びます。

サーバーは、スレッドをいくつも用意しています。利用者からリクエスト（画面を開く、ボタンを押すなどの要求）が届くと、ふつうは、空いているスレッドの1つが、そのリクエストを受け持ちます。佐藤さんと鈴木さんのリクエストが同じころに届けば、2つのスレッドが同時に動きます。

スレッドがいくつあっても、シングルトンは1つです。ローカル変数の箱は、メソッドの呼び出しごとに別々なので、ほかのスレッドと共有しません。しかし、シングルトンのフィールドは、すべてのスレッドが同じものを使います。

大切なのは、**どのスレッドが、いつ、どこまで進むかを、アプリを書く人は選べない** ことです。進み方は、OS と Java がそのつど決めます。

### 動かして確かめる：同時に動かすと、毎回同じになるか

1節「どこもおかしく見えないコード」では、割り込む順番を、コードに書いて決めていました。今度は、順番を決めずに、2つのスレッドを同時に動かします。`ReportLoop` の `run` は、次のことを5万回くり返します。1件を書き終えてから、次の1件に進みます。

```java
ReportTask task = new ReportTask(writer, sales, shopName);
task.begin();
task.writeSales();
```

東京店用と大阪店用の `ReportLoop` を1つずつ作り、どちらにも、**同じ1つの `DocumentWriter`**（`writer1`）を渡します。それぞれを、別のスレッドで動かします。`ReportLoop` は、Java の `Runnable` を実装しています。`Runnable` は、「スレッドに渡す仕事を、`run` に書く」という約束です。`Thread` に渡して `start` を呼ぶと、新しいスレッドが、その `run` を動かします。`TIMES` は 50,000 です。

```java
Thread tokyoThread = new Thread(new ReportLoop(writer1, sales, "東京店", TIMES));
Thread osakaThread = new Thread(new ReportLoop(writer1, sales, "大阪店", TIMES));
tokyoThread.start();   // 新しいスレッドで、東京店の run を始める（終わるのを待たずに、次の行へ進む）
osakaThread.start();
tokyoThread.join();    // スレッドが終わるまで待つ
osakaThread.join();
```

`ThreadMain` は、これが終わったあとに、同じことを「1つずつ順に」（東京店の5万件がすべて終わってから、大阪店の5万件）でも動かします。比べやすいように、`DocumentWriter` と文書の入れ物は、新しく作り直します。表示するのは、間違った文書（ほかの店の行が入っている、行が足りない、など）の数です。

**動かす前に**、`notes/day6.md` の「4節：予想」に、次の2つの予想と、そう考えた理由を書いてください。

1. 「同時に」では、間違った文書ができると思いますか
2. もう一度実行したら、「同時に」の件数は、同じになると思いますか

「1つずつ順に」は、3節「矢印の図で見る」の、1人で試すときの問いで考えたとおりになるかを、実行して確かめます。

書いたら、**演習1のコードを直す前に**、`ThreadMain` を3回実行して、結果を書きます。

### 結果を比べる

<details markdown="1">
<summary>3回実行して、結果を書いたら開く：教材を作ったときの結果と、その説明</summary>

「1つずつ順に」は、何度動かしても0件です。「同時に」の件数は、ふつう、動かすたびに変わります。スレッドの進み方が変わると、割り込む場所も変わるからです。次の表は、教材を作ったときに、「同時に」の間違った文書の数を、使える CPU の数（同時に進められる処理の数）を変えて、3回ずつ調べた結果です。Java 21 で、Docker（アプリを、ほかと区切って動かす道具）の `--cpuset-cpus` という設定を使って、CPU の数を制限しました。

| 使える CPU の数 | 1回目 | 2回目 | 3回目 |
|---|---|---|---|
| 8個 | 70,042件 | 66,279件 | 78,011件 |
| 2個 | 5,880件 | 6,270件 | 5,149件 |
| 1個 | 10件 | 13件 | 10件 |

作った文書は、合わせて10万件です。同じコードなのに、半分より多くが間違うことも、**1万件に1件ほどしか間違わない** こともあります。CPU が1個でも間違うのは、東京店のスレッドが終わるのを待たずに、途中で大阪店のスレッドに切り替わることがあるからです。件数は、パソコンや Java の版でも変わります。みなさんの結果がこの表と違っていても、0件でも、おかしくありません。

業務で困るのは、ここです。間違いが起きるのは、`documentId` に自分の文書の番号を入れてから、書き足すためにその番号を読むまでの間に、**別の処理が、番号を上書きしたとき** だけです。使う人が少なく、めったに重ならないアプリでは、長い間、誰も気づかないことがあります。「レポートに、ほかの店の売上が入っている」と連絡を受けて、自分のパソコンで1人で同じ操作をしても、まず起きません。パソコンと本番のサーバーでは、CPU の数も、同時に使う人数も違うからです。

</details>

<div class="callout important" markdown="1">
<span class="box-title">重要</span>

**「ときどき起きる」「本番でだけ起きる」「再現しない」と言われたら**

- **再現しないことを、「問題がない」の証拠にしない**：間違いが起きる条件が、たまたまそろわなかっただけかもしれません
- **再現を待たずに、コードを読む**：その処理が通るシングルトンと `static` のフィールドを見て、人や処理によって違うものが入っていないかを確かめます
- **割り込む順番を、自分で決めて確かめる**：1節「どこもおかしく見えないコード」のように、2つの処理を交互に進めるコードを書けば、スレッドを使わなくても、毎回同じ順番で確かめられます。そのままテストにできます
- **「起きなくなった」だけで、「直った」と言わない**：どの順番で割り込まれても混ざらない理由を、コードで説明できたときに、直ったと言えます
</div>

### 1行の途中にも、割り込まれる

1節「どこもおかしく見えないコード」では、メソッドとメソッドの間に、ほかの人の処理が入りました。スレッドが同時に動いていると、**1つのメソッドの途中や、1行の途中** にも入ります。

たとえば、アプリ全体で作ったレポートの数を数える `count++` は、1行ですが、中では「読む」「1を足す」「書く」の順に動きます。2人の処理が同時に進むと、次のようになることがあります。

{% include figure.html src="day6/lost.svg" alt="時間の順に4つのことが起きる。count は、はじめ 10。1：佐藤さんの処理が 10 を読む。2：鈴木さんの処理も 10 を読む。3：佐藤さんの処理が、1を足した 11 を書く。4：鈴木さんの処理も、1を足した 11 を書く。2人分を数えたのに、count は 12 ではなく 11 になる。" caption="図6-2　count++ の途中に、ほかの処理が入る" %}

このずれも、スレッドの進み方しだいで、起きたり起きなかったりします。1人で試している間は気づかず、利用者が増えてから、ときどき数が合わなくなります。

レポートの数のように、どうしてもみんなで1つを使いたい数には、Java に標準で入っている `AtomicInteger` を使えます。「読む・足す・書く」を、ほかのスレッドからは **分けられない1回の更新** として行うので、同時に足しても、どちらの分も消えません。

ほかに、`static` の付いていないメソッドに `synchronized` と付ける方法もあります。1つの実体の、`synchronized` を付けたメソッドを動かせるのは、**一度に1つのスレッドだけ** です。ほかのスレッドが、同じ実体の `synchronized` の付いたメソッドを呼ぶと、動いているメソッドが終わるまで待ちます。1節「どこもおかしく見えないコード」の `DocumentStore` は、この方法で、同時に呼ばれても文書の一覧が壊れないようにしてあります。

### 実際に起きた話

1節「どこもおかしく見えないコード」の最初の問いに戻ります。monday.com では、なぜ、ふだんは気づかず、負荷テストでエラーがたくさん出たのでしょうか。演習のコードと `ThreadMain` で見たことをもとに、自分の言葉で説明してみてから、読み進めてください。

monday.com の開発者が2025年に公開した [記事](https://engineering.monday.com/unmasking-a-hidden-singleton/)（英語）には、次のように書かれています。

- 負荷テストでは、何人もが同時にボタンを押す状態を作りました。エラーの記録を見ると、1つの処理の中に、**2つの違う文書の番号** が出ていました
- 文書に書く部品が、文書の番号をフィールドに持ったまま、**1つをみんなで使う** 設定で登録されていました。同じ場所にあった、ほかの部品の登録をコピーしたものでした。ほかの部品は状態を持っていなかったので、1つで問題なかったのです
- レポートは1日に200件ほどで、アプリもたくさん起動していたので、同じ部品を同時に使うことは、めったにありませんでした

これが、問いの答えです。間違いは前からありましたが、**処理が重なったときにだけ** 表に出るので、ふだんは気づかれず、処理をたくさん重ねた負荷テストで、エラーがたくさん出ました。

クラスも、登録のしかたも、**片方だけを見れば、おかしくありません**。状態を持つクラスを、みんなで使ったことが間違いでした。

演習とは、番号をフィールドに持つ部品をみんなで使ったところが同じで、表に出た現象が違います。記事にあるのは、文書への書き足しに **失敗するエラー** です。ほかの人の文書に書き込まれた、とは書かれていません。演習では、エラーは出ずに、**ほかの店の文書に売上が入りました**。

## 5. 直す：使う範囲に合わせて置く <span class="sec-core">★重点</span>

### 1回の呼び出しの間だけのものは、引数とローカル変数に

演習1とは別の例で見てみましょう。会員の割引率を使って見積もりを計算する、`EstimateService` です。アプリに1つだけ作り、みんなで使います。計算が長くなってきたので、小さなメソッドに分けました。そのとき、引数を増やしたくなくて、途中の値をフィールドに移しました。

```java
// 悪い例：みんなで使うのに、計算中の値をフィールドに持つ
public class EstimateService {

    private int total;          // 計算中の合計
    private int discountRate;   // 計算中の会員の割引率（％）

    public int calculate(List<Integer> prices, int discountRate) {
        this.discountRate = discountRate;
        this.total = 0;
        addPrices(prices);
        return applyDiscount();
    }

    private void addPrices(List<Integer> prices) {
        for (int price : prices) {
            total += price;
        }
    }

    private int applyDiscount() {
        return total * (100 - discountRate) / 100;
    }
}
```

`calculate` を呼ぶたびに、2つのフィールドに値を入れ直すので、1人ずつ順に使えば、正しく計算できます。しかし、同時に呼ばれると、計算の途中で、ほかの人の `calculate` が合計を 0 に戻したり、割引率を入れ替えたりします。

どちらも、**1回の計算の間だけ** あればよいものです。メソッドを分けたまま、引数と戻り値で渡します。

```java
// 良い例：途中の値は、引数と戻り値で渡す。フィールドはなくなる
public class EstimateService {

    public int calculate(List<Integer> prices, int discountRate) {
        int total = sum(prices);
        return applyDiscount(total, discountRate);
    }

    private int sum(List<Integer> prices) {
        int total = 0;
        for (int price : prices) {
            total += price;
        }
        return total;
    }

    private int applyDiscount(int total, int discountRate) {
        return total * (100 - discountRate) / 100;
    }
}
```

これで、何人が同時に呼んでも、割引率と合計の箱は、呼び出しごとに別々です。

### 1回の処理の間、覚えておくもの

文書の番号は、`begin` で決まり、あとで呼ばれる `writeSales` でも使います。1回の呼び出しだけでは終わらないので、`begin` のローカル変数には置けません。3節「矢印の図で見る」で書いた自分の案と、比べながら読んでください。

置く場所は、**1回の処理のために作る実体** です。1節「どこもおかしく見えないコード」なら、ボタンが押されるたびに1つ作る、`ReportTask` がそれに当たります。`ReportTask` が番号を持ち、`DocumentWriter` を呼ぶたびに渡すと、図は次のように変わります。

{% include figure.html src="day6/passed.svg" alt="東京店の ReportTask と大阪店の ReportTask は、どちらも、AppParts.WRITER と同じ1つの DocumentWriter を指す。DocumentWriter には、番号を入れる欄がない。番号は、それぞれの ReportTask の documentId の欄にあり、東京店は 1、大阪店は 2。書き足すたびに、自分の番号を引数で渡す。DocumentStore の1番の文書には東京店の売上、2番の文書には大阪店の売上が入っている。" caption="図6-3　文書の番号は ReportTask が持ち、書き足すときに引数で渡す" %}

`DocumentWriter` は1つのままです。実体を増やしたのではなく、**レポートごとに違うものを、1つのものの中から外へ出しました**。

### 1つのまま使うか、1回ごとに作るか

直し方は、もう1つあります。`DocumentWriter` に番号を持たせたまま、みんなで使うのをやめて、レポートごとに `new DocumentWriter(store)` と作る方法です。これでも、番号は混ざりません。状態を持つことも、1つを使い回すことも、それだけなら間違いではないからです。

| 直し方 | 向いているもの |
|---|---|
| **状態を外に出し、1つのまま使う** | 状態が番号1つのように少なく、引数で渡せるもの。番号がフィールドにないので、ほかの処理に上書きされない。残ったフィールドは、指している先まで確かめる（次の「どこに置くかの決め方」） |
| **状態を持たせたまま、1回の処理ごとに `new` する** | 状態をためることが、その部品の仕事であるもの（Day 5 の `ErrorList` など）。みんなで使う形で登録しないように、気をつける |

演習1では、`DocumentWriter` を、状態を外に出して直します。番号1つを渡すだけで済み、`AppParts.WRITER` を使うほかの処理の番号も、混ざらなくなるからです。

番号を共有したまま、`begin` から `writeSales` の終わりまでを、1人ずつ順番に動かす方法もあります。番号は混ざりませんが、1人がレポートを作り終えるまで、ほかの全員が待つことになります。

### どこに置くかの決め方

| そのデータを使う範囲 | 置く場所 | 例 |
|---|---|---|
| 1回の呼び出しの間だけ | 引数・ローカル変数 | 計算中の合計 |
| 1回の処理の間、呼び出しをまたいで | その処理のために作った実体。みんなで使うものには、引数で渡す | 作った文書の番号 |
| 利用者ごとに、操作をまたいで | 利用者ごとに持つ場所（くわしくは Day 7） | ログインした人、入力中の内容 |
| みんなで使い、**変わらない** | シングルトンのフィールド | ほかの部品、起動時に読んだ設定 |
| みんなで使い、**変わる** | シングルトンのフィールド。同時に使える作りにする | 作ったレポートの数（`AtomicInteger`） |

シングルトンのクラスを書いたり、レビューしたりするときは、フィールドを1つずつ見て、次の順に考えます。矢印が入っているフィールドは、**指している先の中身** まで見ます。

1. **みんなで使ってよいものか**：人や処理によって違うものなら、置く場所を変えます
2. **あとから変わるか**：みんなで使ってよいもので、あとから変わるなら、同時に使える作りになっているかを確かめます

直したあとの `DocumentWriter` に残る `store` は、指している先の、文書の一覧が変わります。文書の一覧は、みんなで使うものです。そして `DocumentStore` は、`synchronized` で、同時に使える作りにしてあります。だから、`store` は残しておけます。

Day 5 の `ErrorList` は、「1回の取り込み」の中で **共有すべき状態** だったので、1つ作って渡しました。この日の文書の番号は、レポートの間で **共有してはいけない状態** です。どちらも、使う範囲を先に決めれば、置く場所が決まります。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`final` を付けたから、共有しても安全だと思う**：`private final List<String> messages = new ArrayList<>();` は、矢印を付け替えられないだけで、リストには足せます（Day 3）。シングルトンのフィールドなら、全員のメッセージが1つのリストに混ざります
- **使い終わったら `null` や 0 に戻せばよいと思う**：戻す前に、ほかの人の処理が入れば混ざります。`EstimateService` の `total = 0` と同じです
- **便利だからと、`static` フィールドで値を渡す**：引数を増やしたくないときに、`static` フィールドに入れて別のクラスから読むと、動いているように見えます。クラスに1つしかないので、2人が使えば混ざります
</div>

## 6. フレームワークでは

演習2で使うのは、次の表の **singleton** です。何も指定しなければ、同じコンテナから同じ登録の部品を受け取ると、いつも同じ実体が返ります。ほかは、使ったことがなければ、「そういう場面がある」と知っておけば十分です。

Spring では、Bean をいくつ作り、どの範囲で使い回すかを、**スコープ** と呼びます。

| スコープ | いくつ作るか |
|---|---|
| singleton（何も指定しないとき） | 1つのコンテナの中で、Bean の定義ごとに1つ |
| prototype | コンテナから受け取るたびに、新しく1つ |
| request・session（Web アプリで使う） | リクエストごと・HTTP セッション（同じブラウザからの一続きのリクエストを、サーバーがまとめて扱う単位）ごとに1つ。くわしくは Day 7 |

| 場面 | 誰と共有しているか | 気をつけること |
|---|---|---|
| `@Controller`（リクエストを受け取る）・`@Service`（業務の処理をする）・`@Repository`（データを読み書きする）を付けて、Bean にしたクラス | 何も指定しなければ singleton。そのコンテナが受け持つ、すべての利用者のリクエストが、同じ1つを使う | フィールドには、ほかの Bean や設定など、誰が使っても同じものだけを入れる。利用者や、入力された値は、引数で受け取って引数で渡す |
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

- JavaScript（Node.js）のサーバーで、モジュールの先頭に `let documentId;` と書き、リクエストごとに入れ替えると、番号を入れてから読むまでの間に `await` があれば、1節「どこもおかしく見えないコード」と同じように混ざります。JavaScript のコードは、ふつう1つのスレッドで動きますが、`await` でデータベースなどの返事を待っている間に、**ほかのリクエストの処理が進む** からです
- Python で、クラスの直下に `errors = []` と書くと、Java の `static` フィールドと同じく、クラスに1つです。`self.errors.append(…)` で足すと、**すべての実体から見えます**。実体に同じ名前のものがなければ、クラスのものを読むからです。一方、`self.errors = []` のように **代入** すると、その実体だけのものができます。実体ごとに持つなら、`__init__` の中で `self.errors = []` と書きます
</div>

## 8. 演習

演習は3つです。演習1と演習2は<span class="sec-core">★重点</span>で、短縮して実施するときも必ずやります。予想や答えは、記録ファイル `notes/day6.md` に書きます。

### 演習1：レポートの書き込み先を直す <span class="sec-core">★重点</span>

1節「どこもおかしく見えないコード」の `DocumentWriter` と `ReportTask` を直します。

- **ファイル**：`src/main/java/com/example/objmem/day6/` の `DocumentWriter.java` と `ReportTask.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分（`DocumentWriter` のフィールドと `create`・`append`、`ReportTask` のフィールドと `begin`・`writeSales`）
- **テスト**：`src/test/java/com/example/objmem/day6/ReportTaskTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果、3節「矢印の図で見る」の2つの問い（番号の置き場所と、1人で試すと）、4節「仕組み：いくつあり、誰と共有しているか」の `ThreadMain` の予想と結果を、`notes/day6.md` に書きます。
2. **書き換える前に**、次の問いの答えを `notes/day6.md` に書きます。
   - `DocumentWriter` の `create` と `append` の両方に `synchronized` を付けると、`Exercise1Main` の結果は正しくなりますか。なぜですか
3. `ReportTaskTest` を実行します。7件のうち3件が赤になることを確かめます。
4. `DocumentWriter` と `ReportTask` を直します。条件は次のとおりです。
   - 何人が、どの順で使っても、それぞれが作った文書に書き足す
   - `DocumentWriter` は、1つのまま、みんなで使う
   - `DocumentWriter` のフィールドは、`store` だけにする
   - `ReportTask` に、`static` フィールドは作らない
   - `DocumentStore` の `create` が返した番号を、そのまま使う
   - `writeSales` は、`begin` のあとに呼ぶものとする
5. もう一度 `ReportTaskTest` を実行し、7件すべて緑になることを確かめます。
6. `Exercise1Main` をもう一度実行し、1番の文書に東京店の売上だけ、2番の文書に大阪店の売上だけが入ることを確かめて、結果を `notes/day6.md` に書きます。
7. `ThreadMain` をもう一度、3回実行し、「同時に」も毎回0件になることを確かめて、結果を `notes/day6.md` に書きます。
8. 直す前のコードでも、作るレポートが少なければ、「同時に」が0件になることがあります。0件だっただけでは、直ったとは言えません。最後に、混ざらない理由をコードで確かめて、次の2つの問いの答えを `notes/day6.md` に書きます。
   - 東京店が文書を作った直後に、大阪店も文書を作りました。東京店が次に呼ぶ `append` に渡る番号は、どの行で決まったものですか。大阪店の処理は、それを書き換えられますか
   - 2つのスレッドが同時に `DocumentStore` の `create` を呼んでも、同じ番号が2回返ることはありません。`DocumentStore.java` のどこが、それを守っていますか

`DocumentWriter` の `documentId` フィールドを消すと、コンパイルエラーが出ます。赤い印が付いた場所が、「文書の番号を、外とやり取りする必要がある場所」です。

### 演習2：1つにしてよい部品を見分ける <span class="sec-core">★重点</span>

同じ売上の表を使って、今度は、Spring で部品を組み立てるアプリの例を見ます（`AppParts` は使いません）。作るのは、「売上をダウンロードする」ボタンです。押すと、その店の売上が、CSV（値をカンマで区切った、表のファイル）で手に入ります。この演習では、画面やファイルは作りません。ボタンが押されたときに呼ばれる `download` を呼び、返ってきた文字列（ファイルの中身）を表示して確かめます。

CSV の文字は、`CsvBuilder` で組み立てます。`addRow` で1行ずつ足していき、最後に `build` で受け取ります。

```java
public class CsvBuilder {

    private final StringBuilder text = new StringBuilder();   // ここまでに足した行

    /** 値をカンマでつないで、1行を足す。 */
    public void addRow(Object... values) {
        for (int i = 0; i < values.length; i++) {
            if (i > 0) {
                text.append(",");
            }
            text.append(values[i]);
        }
        text.append("\n");
    }

    /** 足したすべての行を、1つの文字列で返す。 */
    public String build() {
        return text.toString();
    }
}
```

ダウンロードを受け持つのは、`CsvDownload` です。

```java
public class CsvDownload {

    private final SalesTable sales;
    private final CsvBuilder csv;

    public CsvDownload(SalesTable sales, CsvBuilder csv) {
        this.sales = sales;
        this.csv = csv;
    }

    /** 店の売上の CSV を返す。 */
    public String download(String shopName) {
        csv.addRow("店", "今月", "先月");
        csv.addRow(shopName, sales.thisMonth(shopName), sales.lastMonth(shopName));
        return csv.build();
    }
}
```

このアプリでは、部品を作るコードを `AppConfig` に集めて、Spring の DI コンテナに登録しています（Day 5 の5節「直す：1つを作って、渡す」）。「使う部品は、自分で `new` せずに、コンストラクタで受け取る」という書き方にそろえているので、`CsvBuilder` も、ほかの部品と同じように登録しました。`CsvDownload` には、コンテナが `SalesTable` と `CsvBuilder` を渡します。

次のコードの `@Bean` は、「このメソッドが返すものを、部品としてコンテナに登録する」という印です。コンテナがメソッドを呼んで部品を作り、メソッドに引数があれば、型の合う登録済みの部品を渡します。こうして登録した部品を、**Bean** と呼びます。`@Configuration` は、`@Bean` のメソッドを集めたクラスに付ける印です。

```java
@Configuration
public class AppConfig {

    @Bean
    public SalesTable salesTable() {
        return new SalesTable();
    }

    @Bean
    public CsvBuilder csvBuilder() {
        return new CsvBuilder();
    }

    @Bean
    public CsvDownload csvDownload(SalesTable salesTable, CsvBuilder csvBuilder) {
        return new CsvDownload(salesTable, csvBuilder);
    }
}
```

佐藤さんが東京店の売上をダウンロードし、**そのあとで**、鈴木さんが大阪店の売上をダウンロードします。

```java
CsvDownload forSato = context.getBean(CsvDownload.class);
System.out.println("佐藤さんのファイル");
System.out.print(forSato.download("東京店"));

CsvDownload forSuzuki = context.getBean(CsvDownload.class);
System.out.println("鈴木さんのファイル");
System.out.print(forSuzuki.download("大阪店"));
```

`context` は DI コンテナで、`getBean` は、登録した部品をコンテナから受け取るメソッドです。

- **ファイル**：`src/main/java/com/example/objmem/day6/` の `CsvDownload.java` と `AppConfig.java`（`CsvBuilder.java` と `SalesTable.java` は変更しない）
- **書き換える場所**：`// TODO: 演習2` のある2つのクラス
- **テスト**：`src/test/java/com/example/objmem/day6/CsvDownloadTest.java`

**手順**

1. **動かす前に**、鈴木さんのファイルに何が入っているかと、`CsvBuilder` の実体がいくつあるかの予想を、理由と一緒に `notes/day6.md` に書きます。
2. `Exercise2Main` を実行して、結果を書きます。予想と違っていたら、理由も書きます。
3. **書き換える前に**、`notes/day6.md` の表に、`SalesTable`・`CsvBuilder`・`CsvDownload` のそれぞれについて、**今のコードのまま**、1つをみんなで使ってよいかどうかと、その理由を書きます。どのクラスも、ファイルを開いて、フィールドを1つずつ見て考えます（`SalesTable` は、作ったあとに表が変わるかどうかを、コメントではなくコードで確かめ、根拠にした行も書きます）。
4. `CsvDownloadTest` を実行します。5件のうち3件が赤になることを確かめます。
5. `CsvDownload` と `AppConfig` を直します。条件は次のとおりです。
   - 何回、どの順で呼ばれても、頼まれた店の売上だけが入っている
   - `SalesTable` と `CsvDownload` の Bean は、1つのまま
   - `CsvBuilder` は、書き換えずに使う。Bean にはしない
   - `CsvDownload` のフィールドは、`sales` だけにする
6. もう一度 `CsvDownloadTest` を実行し、5件すべて緑になれば完成です。
7. `Exercise2Main` をもう一度実行し、鈴木さんのファイルに、大阪店の売上だけが入っていることを確かめて、結果を `notes/day6.md` に書きます。

### 演習3：どこまで共有しているかを読む

次の (a)〜(f) で何が表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day6.md` に、**予想と、その理由**（どの変数がいくつあり、誰と共有しているか）を書きます。

(a)〜(c) は、受付の窓口です。`accept()` を呼ぶと、1人数えて、数えたあとの人数を返します。`static class` の `static` は、クラスを `Exercise3Main` の中に書くために付けたものです。**実体やフィールドの数には関係しません**。`new` すれば、実体はいくつでも作れます。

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

- ★ 演習1（講師が確認）：**動かす前の予想と理由・実行結果・予想と違っていた理由** と、3節の2つの問いの答えが `notes/day6.md` に書いてある（予想は外れていてよい）
- ★ 4節の `ThreadMain`（講師が確認）：**動かす前の予想と理由・直す前の3回の結果** が書いてある（予想は外れていてよい。件数は人によって違い、0件でもよい）
- ★ 演習1（JUnit で確認）：**`ReportTaskTest` が7件すべて緑** になった。書き換える前の問い・直したあとの `ThreadMain` の結果・最後の問いの答えも書いてある
- ★ 演習2（講師が確認）：**動かす前の予想と理由・実行結果** が書いてある（予想は外れていてよい）
- ★ 演習2（JUnit で確認）：**`CsvDownloadTest` が5件すべて緑** になった。書き換える前の表と、直したあとの結果も書いてある
- ★ 演習2（講師が確認）：直した `download` が、**呼ばれるたびに `CsvBuilder` を作って** 使っている（テストでは確かめていないので、コードを見せる）
- 演習3（講師が確認）：(a)〜(f) の **予想と理由・実行結果** と、(c) の矢印の図、最後の問いの答えが書いてある（予想は外れていてよい）
</div>

## 10. まとめ

{% include figure.html src="day6/summary.svg" alt="4つのまとめ。1：1回の呼び出しの間だけ使うもの。引数とローカル変数に置く。呼び出しごとに別々になる。2：1回の処理の間、呼び出しをまたいで使うもの。その処理のために作った実体に置き、みんなで使う部品には引数で渡す。3：みんなで使うもの。1つの実体のフィールドに置ける。変わらないものは、そのまま置く。変わるものは、同時に使える作りにする。4：ときどき起きる間違い。再現しなくても、フィールドを見て、人や処理で違うものがないかを確かめる。2つの処理を交互に進めるテストを書く。" caption="図6-4　Day 6 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

この日は、1つのものを **誰と** 共有しているかを見ました。次の Day 7 では、作ったものが **いつまで** 生きるかを見ます。シングルトンのように長く生きるものが、ほかのオブジェクトを指し続けると、何が起きるかを考えます。
