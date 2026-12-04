---
layout: default
title: "Day 4: どう複製するか：シャローコピーとディープコピー"
---
# Day 4: どう複製するか：シャローコピーとディープコピー

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. 「複製した」と言っても、**矢印だけ**・**入れ物まで**・**中身まで** の3段階がある
2. どこまで複製するかは、「複製したあとで、**片方だけを変えたいもの** はどれか」で決める
3. 中身まで不変なものは、共有したままでよい。可変なものは、外側から順に中をたどって、複製するかを決める
</div>

## この日のゴール

- シャローコピーとディープコピーの違いを、矢印の図で説明できる
- コピーコンストラクタを書き、片方を変えてももう片方が変わらない複製を作れる
- どのフィールドを複製し、どのフィールドを共有してよいかを、理由を付けて決められる
- `stream().toList()`・`clone()`・`BeanUtils.copyProperties` が、どこまで複製するかを説明できる

**準備**：Day 4 の演習は `com.example.objmem.day4` パッケージにあります。Day 3 の6節「変更できないリストの、中の明細は変わるか」の続きの話です。短縮して受講している人も、先にその節を読んでください。

## 1. どこもおかしく見えないコード <span class="sec-core">★重点</span>

注文の編集画面を作ります。お客さまが途中で編集をやめることもあるので、元の注文は直接変えずに、**下書き** を複製して、下書きのほうを編集します。

注文を複製するために、`Order` にはコピーコンストラクタがあります。**コピーコンストラクタ** は、自分と同じクラスの実体を受け取り、同じ内容の新しい実体を作るコンストラクタです。

```java
public class Order {

    private final String orderId;
    private LocalDate deliveryDate;          // 納品日
    private final List<OrderItem> items;     // 明細

    /** other と同じ内容の、別の注文を作る（コピーコンストラクタ）。 */
    public Order(Order other) {
        this.orderId = other.orderId;
        this.deliveryDate = other.deliveryDate;
        this.items = new ArrayList<>(other.items);
    }

    /** 明細の一覧を、変更できないリストで返す。 */
    public List<OrderItem> getItems() {
        return List.copyOf(items);
    }
    // ほかのコンストラクタ・setDeliveryDate・addItem・toString は省略
}
```

`new ArrayList<>(other.items)` は、`other.items` の要素を入れた、新しいリストを作ります。`getItems` も、Day 3 で学んだとおり、変更できないリストを返しています。

`OrderItem` は、商品名・数量・包装の指定を持つ、明細1行です。数量は `setQuantity` で、包装の指定は `setGiftWrap` で変えられます。

編集画面の処理は、次のようになっています。

```java
Order original = new Order("A001", LocalDate.of(2026, 4, 10));
original.addItem(new OrderItem("ノート", 2));
OrderItem pen = new OrderItem("ペン", 1);
pen.setGiftWrap(true);
original.addItem(pen);
System.out.println("編集の前：" + original);

// 編集画面用に、下書きを複製する
Order draft = new Order(original);

// 下書きだけを編集する
draft.setDeliveryDate(LocalDate.of(2026, 4, 20));
draft.addItem(new OrderItem("消しゴム", 1));
draft.getItems().get(0).setQuantity(5);
System.out.println("下書き　：" + draft);

// お客さまが編集を取り消したので、下書きは使わず、元の注文をそのまま使う
System.out.println("元の注文：" + original);
```

注文は、`A001 納品日2026-04-10 [ノート×2, ペン×1（包装）]` の形で表示されます。

**動かす前に**、記録ファイル `notes/day4.md` の「演習1：予想」に、次の予想と、そう考えた理由を書いてください。

- 下書きに3つの編集（納品日を変える・消しゴムを足す・ノートの数量を5にする）をしたあと、**元の注文** の納品日・明細の件数・ノートの数量は、それぞれどう表示されると思いますか

## 2. 動かす <span class="sec-core">★重点</span>

予想を書いたら、`Exercise1Main` を実行します（右クリック →「実行」→「Java アプリケーション」）。結果を `notes/day4.md` の「演習1：実行結果」に書いてから、次を開いて比べてください。

<details markdown="1">
<summary>実行して、結果を書いたら開く：実行結果と、起きたこと</summary>

```
編集の前：A001 納品日2026-04-10 [ノート×2, ペン×1（包装）]
下書き　：A001 納品日2026-04-20 [ノート×5, ペン×1（包装）, 消しゴム×1]
元の注文：A001 納品日2026-04-10 [ノート×5, ペン×1（包装）]
```

元の注文の納品日と、明細の件数は変わっていません。ところが、**ノートの数量だけが 5 に変わっています**。お客さまは編集を取り消したのに、このまま出荷すると、ノートが5冊届きます。

3つのうち2つは正しいので、画面をさっと見ただけでは気づきにくい問題です。

</details>

## 3. 矢印の図で見る <span class="sec-core">★重点</span>

なぜその結果になったのかを、図で確かめます。

<details markdown="1">
<summary>実行結果を確かめたら開く：図4-1と、その説明</summary>

{% include figure.html src="day4/shallow.svg" alt="変数 original は元の注文を、変数 draft は複製した注文を指している。2つの注文は別の実体で、明細のリストも別になっている。しかし、リストの欄から出る矢印は、どちらも同じノートとペンの明細を指している。下書きに足した消しゴムは、下書きのリストだけにある。下書きからノートの数量を 2 から 5 に変えると、ノートは1つしかないので、元の注文から見ても 5 になる。" caption="図4-1　注文とリストは別になったが、明細は共有したまま" %}

3つの編集は、それぞれ違うものを変えています。

| 編集 | 変えた実体 | 元の注文と共有しているか | 元の注文から見えるか |
|---|---|---|---|
| `draft.setDeliveryDate(…)` | 下書きの **注文** | 別の実体 | 見えない |
| `draft.addItem(…)` | 下書きの **リスト** | 別の実体 | 見えない |
| `draft.getItems().get(0).setQuantity(5)` | ノートの **明細** | **共有している** | **見える** |

注文とリストは複製しましたが、明細は複製していませんでした。`new ArrayList<>(other.items)` が新しいリストに入れたのは、同じ明細を指す矢印です。

予想と違っていたところを、`notes/day4.md` に書いておきましょう。予想が当たった人は、3つの編集が、図のどの実体を変えたのかを確かめてください。

</details>

## 4. 仕組み：複製の3段階 <span class="sec-core">★重点</span>

### シャローコピーとディープコピー

| 段階 | 書き方の例 | 別の実体になるもの | 共有したままのもの |
|---|---|---|---|
| **矢印のコピー** | `Order draft = original;` | なし（実体は増えない） | すべて |
| **シャローコピー**（浅いコピー） | `new ArrayList<>(list)` | いちばん外側の入れ物 | 中の要素 |
| **ディープコピー**（深いコピー） | 要素も1つずつ複製する | 外側の入れ物と、変えられる中身 | 不変なもの（共有しても困らない） |

1節「どこもおかしく見えないコード」の `Order` のコピーコンストラクタは、注文とリストは新しく作りましたが、明細は共有したままです。リストから見ると、シャローコピーです。

シャローコピーが、いつも悪いわけではありません。Day 1 の演習1では、割引対象の注文を新しいリストに入れました。注文そのものは変えないので、共有したままで十分でした。困るのは、**共有している可変なものを、片方だけ変えたつもりになるとき** です。

### Java の「複製する」書き方は、ほとんどがシャロー

次の書き方は、どれも中の要素を複製しません。

| 書き方 | できるもの |
|---|---|
| `new ArrayList<>(list)` | 足し引きできるリスト。要素は共有 |
| `List.copyOf(list)` | 変更できないリスト。要素は共有（`list` がもともと `List.of` などで作った変更できないリストなら、入れ物も作らず、同じリストを返すことがある） |
| `list.stream().toList()` | 変更できないリスト。要素は共有 |
| `list.stream().filter(…).toList()` | 条件に合うものだけの、変更できないリスト。要素は共有 |
| `array.clone()` | 同じ長さの、別の配列。要素が参照なら、参照の先は共有 |

中の要素まで別の実体にするには、**要素を1つずつ新しく作る** コードが必要です。

### どこまで複製するか

「ディープコピー」は、中にあるものを何でも複製することではありません。外側から順に中をたどり、**可変か、不変か** で決めます。

{% include figure.html src="day4/how-deep.svg" alt="注文から順に中をたどり、可変か不変かで決める。注文は可変なので複製する。注文番号（String）と納品日（LocalDate）は不変なので共有してよい。明細のリストは可変なので複製し、さらに中を見る。明細（OrderItem）も可変なので複製する。明細の商品名（String）は不変なので共有してよい。中身まで不変なら、そこで止めてよい。変更できないリストでも、要素が可変なら、要素まで見る。" caption="図4-2　どこまで複製するか：可変なら複製し、不変なら共有する" %}

そこで止めてよいのは、`String` や `LocalDate` のように、**中身まで不変** なものに着いたときです。`List.copyOf` で作ったリストは、足し引きはできませんが、中の明細が可変なら、明細の数量は変えられます（Day 3 の6節「変更できないリストの、中の明細は変わるか」）。入れ物だけが変更できないときは、要素まで見て、要素が可変なら、複製した要素を入れた新しいリストを作ります。

下書きを作った直後は、元の注文と下書きの納品日は、同じ `LocalDate` の実体（4/10）を指しています。それでも困らないのは、`LocalDate` が不変だからです。`draft.setDeliveryDate(…)` は、4/10 の実体を変えるのではなく、**下書きの矢印を、別の日付（4/20）に付け替えます**。元の注文の矢印は、4/10 を指したままです。

可変のものでも、複製しないほうがよいことがあります。たとえば、注文が「注文した会員」の実体を指しているとします。会員は、注文の一部ではありません。下書きを作るたびに会員まで複製すると、同じ会員を表す実体が増え、どれが最新の情報か分からなくなります。**複製したあとで、片方だけを変えたいもの** が、複製する範囲です。

`static` フィールドは、実体ごとではなくクラスに1つだけあるものなので、注文を複製しても増えません。元の注文と下書きの、どちらから変えても同じものが変わります。1つのものをみんなで使うときの注意は、Day 6 で学びます。

## 5. 直す：中身まで複製する <span class="sec-core">★重点</span>

### コピーコンストラクタを、中身のクラスにも書く

演習1とは別の例で見てみましょう。作業（`Task`）の一覧を持つ、作業計画（`Plan`）です。ひな形の計画を複製して、今月の計画を作ります。

```java
// 悪い例：リストは新しいが、中の作業は共有したまま
public Plan(Plan other) {
    this.name = other.name;
    this.tasks = new ArrayList<>(other.tasks);
}
```

直すには、まず `Task` にコピーコンストラクタを書きます。

```java
public class Task {

    private final String title;
    private boolean done;

    public Task(String title) {
        this.title = title;
    }

    /** other と同じ内容の、別の作業を作る。 */
    public Task(Task other) {
        this.title = other.title;
        this.done = other.done;
    }
    // finish などは省略
}
```

そして、`Plan` のコピーコンストラクタで、作業を1つずつ複製して、新しいリストに入れます。

```java
// 良い例：作業も1つずつ複製する
public Plan(Plan other) {
    this.name = other.name;
    this.tasks = new ArrayList<>();
    for (Task task : other.tasks) {
        this.tasks.add(new Task(task));
    }
}
```

`stream` を使うなら、`other.tasks.stream().map(Task::new).toList()` で、複製した作業のリストを作れます。`Task::new` は「`Task` を受け取って `new Task(task)` を返す」という意味です。`toList()` は変更できないリストを返すので、あとで足し引きするなら、`new ArrayList<>(…)` に入れます。

`Order` も同じように直すと、図は次のように変わります。

{% include figure.html src="day4/deep.svg" alt="元の注文と下書きは、注文・リスト・明細がすべて別の実体になっている。元のリストは元のノート（数量2）とペンを、下書きのリストは複製したノートとペンと、足した消しゴムを指している。下書きのノートの数量を 2 から 5 に変えても、元のノートは 2 のまま。" caption="図4-3　明細まで複製すると、別々に変えられる" %}

### もう1つの直し方：中身を不変にする

`Task` を不変にすれば、共有したままでも困りません。複製は、リストだけで済みます。

```java
public record Task(String title, boolean done) {

    /** 終わった状態の、新しい作業を返す。元の作業は変わらない。 */
    public Task finish() {
        return new Task(title, true);
    }
}
```

変えるときは、作業そのものを書き換えずに、リストの欄の矢印を、新しい作業に付け替えます。

```java
tasks.set(0, tasks.get(0).finish());
```

| 直し方 | 向いている場面 |
|---|---|
| 可変のまま、中身まで複製する | すでに setter を使うコードが多い。フレームワークが setter を必要とする |
| 中身を不変にして、共有する | 新しく作るクラス。値として扱えるもの（明細の1行・金額・住所など） |

新しく作るなら、不変にするほうが安全です。複製し忘れても、問題が起きないからです。この日の演習では、業務でよく見る「可変のまま複製する」ほうを練習します。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **ふつうのコンストラクタで複製して、フィールドを写し忘れる**：`new Task(task.getTitle())` と書くと、題名だけが写り、「終わったか」は最初の状態に戻ります。コピーコンストラクタを1か所に書いておけば、フィールドを増やしたときに直す場所も1つで済みます
- **リストを2回複製すれば、深くなると思う**：`new ArrayList<>(new ArrayList<>(list))` も、入れ物を2回作っただけです。中の要素は共有したままです
- **`clone()` を自分のクラスに書く**：`Object` の `clone()` はシャローコピーです。使うには `Cloneable` を実装する決まりがあり、コンストラクタを通らずに実体ができるので、`final` のリストを複製したものに入れ替えることもできません。自分のクラスでは、コピーコンストラクタを使います。`int[]` などの配列の `clone()` は、使ってかまいません
</div>

## 6. フレームワークでは

使ったことがないものは、「そういう場面がある」と知っておけば十分です。

| 場面 | 何が起きるか | 気をつけること |
|---|---|---|
| Spring の `BeanUtils.copyProperties(source, target)` で、同じ名前の項目をまとめて写す | getter で取り出した値を、そのまま setter に渡す。**シャローコピー** で、明細は共有したままになる。getter と setter がリストをそのまま受け渡す作りなら、リストも共有する | 中のリストや明細は、自分で複製する。名前や型が合わない項目と、setter がない項目は、エラーにならずに写されない |
| HTTP セッション（ログイン中の利用者ごとの情報を、サーバーに取っておく場所）から、編集中の注文を取り出す | サーバーのメモリに置く、ふつうの設定では、入れた注文と **同じ実体** が返る | 取り出した注文をそのまま編集すると、保存の操作をしなくても、セッションの中の注文が変わる。取り消せるようにするなら、複製してから編集する |
| MyBatis（SQL の結果をオブジェクトにするフレームワーク）で、同じトランザクションの中で、同じ検索を2回する | 既定の設定では、2回目も同じ実体が返ることがある（Day 1 の6節「フレームワークでは」） | 「編集前と編集後を比べたい」ときに、もう一度検索しても、編集前の状態は取れないことがある。編集する前に複製しておく |

`BeanUtils.copyProperties` は、名前の似た別のライブラリ（Apache Commons BeanUtils）では、引数の順番が **逆**（写す先が先）です。`import` を確かめてください。

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| 矢印のコピー | `b = a` | `b = a` | `b = a` |
| リストのシャローコピー | `new ArrayList<>(a)` | `[...a]` | `a.copy()`・`a[:]` |
| オブジェクトのシャローコピー | コピーコンストラクタで、フィールドをそのまま写す | `{ ...obj }` | `copy.copy(obj)` |
| ディープコピー | コピーコンストラクタで、中身も複製する | `structuredClone(obj)` | `copy.deepcopy(obj)` |

JavaScript と Python には、中身までまとめて複製する機能があります。Java には、標準ではありません。何を複製し、何を共有するかを、自分で書きます。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `{ ...order }` は、1段目だけの複製です。`const draft = { ...order }` のあとで `draft.items.push(x)` をすると、`order.items` にも増えます。1節「どこもおかしく見えないコード」の Java の例とは違い、リストも共有しています
- JavaScript の `JSON.parse(JSON.stringify(obj))` でも中身まで複製できますが、日付（`Date`）は文字列になり、値が `undefined` の項目は消えます。`structuredClone` なら、どちらも残ります。ただし、`structuredClone` は、関数を含むものを複製できず、自作のクラスの実体は、メソッドのないただのオブジェクトになります
- Python の `[[0] * 3] * 2` は、2行の表に見えますが、**同じ1行を2回** 指しています。`table[0][0] = 1` とすると、2行目も変わります。`[[0] * 3 for _ in range(2)]` と書けば、行ごとに別のリストになります
</div>

## 8. 演習

演習は2つです。演習1は<span class="sec-core">★重点</span>で、短縮して実施するときも必ずやります。予想や答えは、記録ファイル `notes/day4.md` に書きます。

### 演習1：下書きを変えても、元の注文が変わらないようにする <span class="sec-core">★重点</span>

1節「どこもおかしく見えないコード」の `Order` のコピーコンストラクタを直します。

- **ファイル**：`src/main/java/com/example/objmem/day4/OrderItem.java` と `Order.java`
- **書き換える場所**：それぞれの `// TODO: 演習1` の部分
- **テスト**：`src/test/java/com/example/objmem/day4/OrderCopyTest.java`

**手順**

1. まだなら、1節「どこもおかしく見えないコード」の予想と、2節「動かす」の実行結果を、`notes/day4.md` に書きます。
2. **書き換える前に**、次の2つの問いの答えを `notes/day4.md` に書きます。
   - `this.items = new ArrayList<>(other.items);` を `this.items = new ArrayList<>(other.items.stream().toList());` に変えると、直りますか。なぜですか
   - `orderId` と `deliveryDate` は、`other` の矢印をそのまま写しています。この2つは複製しなくてよいのは、なぜですか
3. `OrderCopyTest` を実行します。5件のうち3件が赤になることを確かめます。
4. `OrderItem` のコピーコンストラクタを完成させます。雛形は商品名しか写していないので、数量と包装の指定も写します。
5. `Order` のコピーコンストラクタを直します。条件は次のとおりです。
   - 注文番号・納品日・明細（商品名・数量・包装の指定・順番）は、元の注文と同じ
   - そのあとで片方を変えても、もう片方は変わらない（明細の数量や包装の指定も）
   - 複製した注文にも、`addItem` で明細を足せる
   - 元の注文と、`addItem` に渡される明細は、`null` ではないものとする
6. もう一度 `OrderCopyTest` を実行し、5件すべて緑になれば完成です。
7. `Exercise1Main` をもう一度実行し、「元の注文」が「編集の前」と同じ内容になることを確かめます。

**発展**：`for` 文で書いた人は `stream` と `map` で、`stream` で書いた人は `for` 文で、もう一度書いてみてください。

### 演習2：どこまで複製したかを読む

次の (a)〜(f) で何が表示されるかを予想します。コードは動かさず、読んで答えます。`notes/day4.md` に、**予想と、その理由**（どの実体を共有しているか）を書きます。

`Task` は、5節「直す：中身まで複製する」の可変のほうの `Task` と同じで、`finish()` を呼ぶと「済」になります。`newTasks()` は、呼ぶたびに、`見積もり：未` と `発注：未` の2件を入れた、新しい `ArrayList` を返します。

```java
// (a)
List<Task> a = newTasks();
List<Task> copyA = a;
copyA.remove(0);
System.out.println(a);

// (b)
List<Task> b = newTasks();
List<Task> copyB = new ArrayList<>(b);
copyB.remove(0);
copyB.get(0).finish();
System.out.println(b);

// (c)
List<Task> c = newTasks();
List<Task> copyC = c.stream().filter(task -> task.title.equals("発注")).toList();
copyC.get(0).finish();
System.out.println(c);

// (d)
List<Task> d = newTasks();
List<Task> copyD = d.stream().map(task -> new Task(task)).toList();
d.get(0).finish();
System.out.println(copyD);

// (e)
List<Task> e = newTasks();
List<Task> copyE = new ArrayList<>(e);
copyE.set(0, new Task("検品"));
System.out.println(e);

// (f)
int[][] f = { {1, 2}, {3, 4} };
int[][] copyF = f.clone();
copyF[0][0] = 99;
copyF[1] = new int[] {5, 6};
System.out.println(f[0][0] + " と " + f[1][0]);
```

(f) の `int[][]` は、「`int` の配列」を並べた配列です。外側の配列の欄には、内側の配列を指す矢印が入っています。

**手順**

1. (a)〜(f) の予想と理由を、`notes/day4.md` の表に書きます。リストは `[見積もり：未, 発注：未]` の形で表示されます。
2. (b) は、最後の行まで実行したときの矢印の図も描きます。紙に描いて講師に見せるか、記録ファイルに「変数 → 実体」の形で書きます。
3. `Exercise2Main` を実行して、結果を表に書きます。
4. 予想と違っていたものがあれば、理由を図で確かめて、記録ファイルに書きます。

## 9. Day 4 の完了チェック

次の項目がそろえば、Day 4 は完了です。短縮して実施するときは、★の項目だけで完了です。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- ★ 演習1（講師が確認）：**動かす前の予想と理由・実行結果・予想と違っていた理由** が `notes/day4.md` に書いてある（予想は外れていてよい）
- ★ 演習1（JUnit で確認）：**`OrderCopyTest` が5件すべて緑** になった。実装する前の2つの問いにも答えてある
- 演習2（講師が確認）：(a)〜(f) の **予想と理由・実行結果** と、(b) の矢印の図が書いてある（予想は外れていてよい）
- 発展：演習1を、別の書き方でも書いた
</div>

## 10. まとめ

{% include figure.html src="day4/summary.svg" alt="Day4のまとめ。1：矢印のコピー。draft = original では実体は増えず、どちらから変えても両方に見える。2：シャローコピー。new ArrayList や toList() は入れ物だけが別になり、中の明細は共有したまま。3：ディープコピー。コピーコンストラクタや map(OrderItem::new) で、変えられる中身も別の実体にする。4：どこまで複製するか。可変で片方だけ変えたいものは複製し、中身まで不変なものは共有してよい。フィールドの写し忘れに注意する。" caption="図4-4　Day 4 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

ここまでの前半（Day 1〜4）では、「どの実体を指し、変更がどこまで見えるか」を見てきました。次の Day 5 からの後半では、「誰が作り、誰と共有し、いつまで保持するか」を考えます。
