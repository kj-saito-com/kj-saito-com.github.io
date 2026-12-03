---
layout: default
title: "Day 6: いくつあり、誰と共有しているか：シングルトンと状態 - 解答例"
---
# Day 6: いくつあり、誰と共有しているか：シングルトンと状態 - 解答例

完成版のプロジェクトは `object_memory/solutions` にあります。下のコードは、そこから取ったものです。

## 演習1：レポートの書き込み先を直す

### 予想と実行結果

1. 1番の文書には、題名の `東京店の売上レポート` だけが入っています。2番の文書には、題名の `大阪店の売上レポート` と、東京店の売上、大阪店の売上が入っています。
2. `ReportTask` は **2つ**、`DocumentWriter` は **1つ**、`DocumentStore` は **1つ** です。

**書けていればよいこと**：予想は外れていてかまいません。「`ReportTask` が2つあるので、`DocumentWriter` も別々だと思っていた」「`DocumentWriter` が1つなのは分かっていたが、番号も1つになるとは思わなかった」のように、**いくつあると思っていたか** と、図6-1 のどこが違ったかが書けていれば完了です。

### 3節：1人で試すと

1つずつ作っている間は、`documentId` に入っているのが、**いつも、自分が今作った文書の番号** だからです。番号を入れてから、書き足すために読むまでの間に、別の処理が番号を上書きしたときに、初めて混ざります。1人でも、2つのタブで同時に作れば、混ざることがあります。

### 4節の `ThreadMain`

1. ふつうは、間違った文書ができます。「1つずつ順に」は、3節で考えたとおり、0件です。東京店の処理がすべて終わってから大阪店の処理を始めるので、`create` と `append` の間に、ほかの処理が入らないからです。
2. 「同時に」の件数は、ふつう、動かすたびに変わります。どこまで進んだところで、ほかのスレッドが割り込むかが変わるからです。3回とも0件だった人も、コードが正しいとは言えません。0件は、「今回は、間違った文書ができなかった」ことしか表していません。

### 5節：番号の置き場所

`ReportTask` です。レポートごとに1つ作るので、番号も、レポートごとに別々になります。番号は、`begin` の中で `create` の戻り値として受け取り、`writeSales` の中で `append` の引数として渡します。「`DocumentWriter` をレポートごとに作って、持たせる」と書いた人も、番号は混ざらないので、間違いではありません（5節の「1つのまま使うか、1回ごとに作るか」）。

### 書き換える前の問い

**正しくなりません。** `synchronized` で待たせるのは、1つのメソッドが動いている間だけです。東京店の `create` が終わってから、東京店の `append` が始まるまでの間は、誰でも `create` を呼べます。`Exercise1Main` は、もともとメソッドを1つずつ順に呼んでいるので、結果は変わりません。

### `DocumentWriter.java`

`documentId` フィールドは消します。作った文書の番号は戻り値で返し、書き足すときに引数で受け取ります。

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/DocumentWriter.java -->
```java
    /** 新しい文書を作り、文書の番号を返す。 */
    public int create(String title) {
        return store.create(title);
    }

    /** 番号で選んだ文書に、1行を書き足す。 */
    public void append(int documentId, String line) {
        store.append(documentId, line);
    }
```

### `ReportTask.java`

`documentId` フィールドを足して、`begin` と `writeSales` を直します。

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/ReportTask.java -->
```java
    private final DocumentWriter writer;
    private final SalesTable sales;
    private final String shopName;
    private int documentId;   // このレポートの文書の番号

    public ReportTask(DocumentWriter writer, SalesTable sales, String shopName) {
        this.writer = writer;
        this.sales = sales;
        this.shopName = shopName;
    }

    /** レポートの文書を作る。 */
    public void begin() {
        documentId = writer.create(shopName + "の売上レポート");
    }

    /** 作った文書に、売上を書き足す（先に begin を呼んでいるものとする）。 */
    public void writeSales() {
        writer.append(documentId, shopName + "の今月：" + sales.thisMonth(shopName) + "万円");
        writer.append(documentId, shopName + "の先月：" + sales.lastMonth(shopName) + "万円");
    }
```

直したあとで `Exercise1Main` を実行すると、次のようになります。

<!-- code-check: skip 実行結果 -->
```
--- 1番の文書
東京店の売上レポート
東京店の今月：120万円
東京店の先月：100万円
--- 2番の文書
大阪店の売上レポート
大阪店の今月：80万円
大阪店の先月：90万円
```

`ThreadMain` は、何度動かしても、「同時に」も「1つずつ順に」も0件になります。

### 最後の問い

1. `ReportTask` の `begin` の、`documentId = writer.create(…)` の行です。`DocumentStore` の `create` が返した番号を、東京店の `ReportTask` が受け取り、`append` に渡します。大阪店の処理が書き換えるのは、大阪店の `ReportTask` の `documentId` だけです。東京店の番号は、書き換えられません。
2. `create` に付いている `synchronized` です。文書を一覧に足す `documents.add(document)` から、番号を決める `documents.size()` までの間に、ほかのスレッドの `create` は入れません。文書の一覧は、みんなで使い、あとから変わるので、番号のように分ける代わりに、同時に使える作りにしてあります。

「0件だった」だけでは、今回たまたま間違いが出なかったのか、どこで割り込まれても間違わないのかを、区別できません。

**解説**

- `ReportTask` の `documentId` は、あとから変わるフィールドです。それでも困らないのは、`ReportTask` がレポートごとに1つだからです。フィールドに状態を持つことが悪いのではなく、**みんなで使うものに、処理ごとに違う状態を持つこと** が問題です。
- 雛形でも、`レポートを1つだけ作るなら、その文書に売上が入る` と `1つずつ順に作るなら、それぞれの文書に売上が入る` など、4件は最初から緑でした。共有の間違いを見つけるには、**2つの処理を交互に進めるテスト** が必要です。
- `ReportTask` の `documentId` を `static` にすると、クラスに1つになるので、`2つのレポートを同じころに作っても、それぞれの文書に売上が入る` が赤のままです。

## 演習2：1つにしてよい部品を見分ける

### 予想と実行結果

<!-- code-check: skip 実行結果 -->
```
佐藤さんのファイル
店,今月,先月
東京店,120,100
鈴木さんのファイル
店,今月,先月
東京店,120,100
店,今月,先月
大阪店,80,90
```

`CsvBuilder` の実体は **1つ** です。Spring は、何も指定しなければ、登録した部品ごとに1つを使い回します。`static` も `getInstance` もないので、`CsvBuilder` のクラスだけを見ても、1つを使い回していることは分かりません。

佐藤さんのダウンロードで足した行が、`CsvBuilder` に残っていました。演習1と違い、2人の処理は重なっていません。**順番に使っただけで**、鈴木さんのファイルに東京店の売上が入りました。

### 書き換える前の表

| クラス | 今のコードのまま、1つをみんなで使ってよいか | 理由 |
|---|---|---|
| `SalesTable` | よい | フィールドは2つの売上の表。`Map.of(…)` で作った表は、あとから変えられず、どちらのフィールドも `final` で、メソッドは `get` で読むだけ。みんなで使ってよい |
| `CsvBuilder` | **よくない** | フィールドの `text` に、足した行がたまっていく。1回のダウンロードごとに違う |
| `CsvDownload` | **よくない** | フィールドの `csv` が、行のたまっていく `CsvBuilder` を指している。直したあとは、フィールドが `sales` だけになり、指す先の表も変わらないので、1つをみんなで使ってよい |

`CsvDownload` は、「自分では状態を持っていないから、よい」と書いた人もいるかもしれません。`csv` は `final` で、ほかの実体に付け替わることもありません。しかし、指している先の `CsvBuilder` の中身が変わるので、状態を持っているのと同じです（Day 3）。

### `CsvDownload.java`

`CsvBuilder` のフィールドとコンストラクタの引数は消し、`download` の中で作ります。

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/CsvDownload.java -->
```java
    private final SalesTable sales;

    public CsvDownload(SalesTable sales) {
        this.sales = sales;
    }

    /** 店の売上の CSV を返す。 */
    public String download(String shopName) {
        CsvBuilder csv = new CsvBuilder();
        csv.addRow("店", "今月", "先月");
        csv.addRow(shopName, sales.thisMonth(shopName), sales.lastMonth(shopName));
        return csv.build();
    }
```

### `AppConfig.java`

`csvBuilder` のメソッドは消します。

<!-- code-check: solutions/src/main/java/com/example/objmem/day6/AppConfig.java -->
```java
    @Bean
    public CsvDownload csvDownload(SalesTable salesTable) {
        return new CsvDownload(salesTable);
    }
```

**解説**

- 演習1では、番号を外に出して、`DocumentWriter` を1つのまま使いました。演習2の `CsvBuilder` は、`addRow` で行をためて、`build` で受け取る作りです。そのまま使うなら、ためている行をほかのダウンロードと分ける必要があるので、**1回のダウンロードごとに作ります**。すべての行を引数で受け取って文字列を返す、状態を持たない部品に作り替える方法もあります。
- `download` のはじめに、`CsvBuilder` を空に戻す直し方では足りません。順番に使えば正しくなりますが、同時に呼ばれると、行を足している途中で、ほかの人が空に戻したり、行を足したりします。
- `CsvBuilder` の Bean を prototype（受け取るたびに新しく作る設定。6節「フレームワークでは」）にするだけでも、直りません。`CsvDownload` が `CsvBuilder` を受け取るのは、`CsvDownload` が作られるときの1回だけだからです。
- `new CsvBuilder()` をたくさん作っても、ふつうは困りません。作るのに手間がかからず、`download` が終われば、どこからも使われなくなるからです（Day 7）。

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
