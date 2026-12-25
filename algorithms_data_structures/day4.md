---
layout: default
title: "Day 4: ハッシュ：HashMap を自分で作る"
---
# Day 4: ハッシュ：HashMap を自分で作る

<div class="key-points" markdown="1">
<span class="box-title">この日の要点</span>

1. `HashMap` は、キーの `hashCode` から入れる場所を計算し、`equals` で同じキーかを確かめる。全件ではなく1か所だけを調べるので、ハッシュ値がばらけていれば、`get`・`put` は平均 O(1)
2. `Map` や `Set` は、ほしい順番に合わせて選ぶ。動かして見えた順番と、仕様が保証する順番は、分けて考える
3. 中身が同じなら同じキーとみなしたいクラスには、`equals` と `hashCode` を必ず両方書く。入れたあとでキーを書き換えると、引けなくなる
</div>

## この日のゴール

- `HashMap` がキーから場所を計算して、1か所だけを見るしくみを、図で説明できる
- 違うキーが同じ場所に集まったとき（衝突）に何が起きるか、なぜ「平均 O(1)・最悪 O(n)」なのかを説明できる
- `HashMap` の `get`・`put` と、容量を2倍にする処理を、自分で実装できる
- `HashMap` を順に見たときの順番がどう決まるかを説明でき、ほしい順番に合う `Map` を選べる
- キーにするクラスの `equals` と `hashCode` を書け、片方だけ書いたとき・入れたあとで書き換えたときに起きる問題を説明できる

**準備**：Day 3 までと同じ `algorithms-exercises` プロジェクトを使います。Day 4 の演習は `com.example.algo.day4` パッケージにあります。発展の演習4では、Day 1 で使った `DoublingRunner` を使います。

<div class="callout important" markdown="1">
<span class="box-title">前提の復習</span>
今日は、Day 2 で学んだ次の3つを組み合わせます。あやふやなら、先に読み返してください。Day 3 を飛ばしていても、困ることはありません。

- **配列は、i 番目の場所を計算1回で読める**（O(1)）：Day 2 の1節「配列のしくみ」
- **容量を一定の倍率で大きくすれば、コピーの手間は、ならすと1件あたり一定**：Day 2 の3節「ArrayList は『伸びる配列』」
- **ノードを参照でつなぐと、連結リストになる**：Day 2 の4節「連結リスト（LinkedList）」
</div>

## 1. ハッシュのしくみ：入れる場所を計算で求める <span class="sec-core">★重点</span>

会員 ID から会員を引く処理を考えます。会員が `List` に入っていると、先頭から1件ずつ比べるので O(n) です。

一方、配列は「何番目か」が分かっていれば、計算1回で読めます。それなら、**会員 ID から「何番目か」を計算できれば**、比べて回らなくても、すぐに引けるはずです。これが **ハッシュ** の考え方です。

{% include figure.html src="day4/hash-index.svg" alt="キー M-00042 の hashCode() は 952425262。配列の長さ 8 で割った余りは 6 なので、場所 6 に入れる。引くときも同じ計算をして、場所 6 だけを見る。ほかの場所は見ない。件数が増えても、場所を計算する手間は変わらない。" caption="図4-1　キーのハッシュ値を、配列の長さで割った余りが、入れる場所になる" %}

1. キーの `hashCode()` を呼んで、整数を1つ得る。この整数を **ハッシュ値** という。`String` の `hashCode()` は、文字の並びから計算されるので、同じ文字列なら、いつも同じ値になる
2. ハッシュ値は大きな数なので、**配列の長さで割った余り** を、入れる場所（添字）にする。ハッシュ値は負の数にもなるので、Java では、余りが必ず 0 以上になる `Math.floorMod(ハッシュ値, 長さ)` で計算する。長さ 8 なら、0〜7 のどれかになる
3. 引くときも、同じ計算をする。同じキーなら同じ場所になるので、その1か所だけを見ればよい

この配列（**ハッシュ表**）の1つ1つの場所を、**バケット**（桶）と呼びます。この教材では、単に「場所」と書きます。

`Map` は、この場所に **キーと値の組** を入れます。図4-1 なら、場所 6 に「`M-00042` → 会員」の組が入ります。

この「ハッシュ値を長さで割った余り」は、しくみを分かりやすくした計算で、演習2で作る `MyHashMap` もこの計算を使います。`java.util.HashMap` は、割る前にハッシュ値へひと手間加えるので（6節「もう少し詳しく」）、**実際に入る場所は図と違うことがあります**。「キーから場所を計算し、そこだけを見る」という考え方は同じです。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
`HashMap` が速いのは、**探していないから** です。キーから場所を計算して、直接そこを見に行きます。件数が 100件でも 100万件でも、場所を計算する手間は変わりません。
</div>

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **余りを `%` で計算する**：Java の `%` は、割られる数が負だと、余りも負になることがある（`"banana".hashCode() % 8` は -3）。そのまま配列の添字に使うと例外になる
</div>

## 2. 衝突：同じ場所に集まったら、つないで並べる <span class="sec-core">★重点</span>

場所は 8か所しかないので、違うキーが同じ場所になることがあります。これを **衝突** といいます。ハッシュ値そのものが同じになることもあります（`"Aa"` と `"BB"` の `hashCode()` は、どちらも 2112 です）。衝突は異常ではなく、いつでも起きるものとして扱います。

`HashMap` は、同じ場所に集まった組を、Day 2 の連結リストのように **ノードでつないで並べます**。

```java
// キーと値の組。HashMap の中身を、説明のために簡単にしたもの
class Node<K, V> {
    final K key;
    V value;
    Node<K, V> next;   // 同じ場所に入った、次の組。なければ null
}
// HashMap は、Node の配列 table を持つ。table[i] は、場所 i の最初の Node
```

{% include figure.html src="day4/collision.svg" alt="長さ8の配列。M-00002 は場所2、M-00003 は場所3に入る。M-00001 と M-00009 は、どちらも場所1になるので、つないで並べる。M-00001 を引くときは、場所1だけを見て、つながった順に equals で比べる。M-00009 は違うので次へ進み、M-00001 で見つかる。" caption="図4-2　hashCode で場所を決め、equals で本当に同じキーかを確かめる（演習の MyHashMap と同じ、簡単にした計算）" %}

引くときは、場所を計算したあと、そこにつながったノードを順にたどり、**`equals` でキーを比べます**。場所が同じでも、キーが同じとは限らないからです。`hashCode` と `equals` は、役割が違います。

| メソッド | 役割 |
|---|---|
| `hashCode` | **どの場所を見るか** を決める |
| `equals` | そこにあるキーが **本当に同じか** を確かめる |

入れる（`put`）ときも、まず同じようにたどります。同じキーが見つかれば **値だけを置き換え**、見つからなければ新しいノードをつなぎます。同じキーで2回 `put` すると後の値だけが残るのは、このためです。

### 平均 O(1)、最悪 O(n)

比べる回数は、「全部の件数」ではなく「**その場所につながった数**」です。

- **キーがいろいろな場所にばらけていれば**、1つの場所につながるのは平均1件ほど。`get`・`put` は **平均 O(1)**
- **全部が同じ場所に集まると**、ただの連結リストと同じで、全件と比べる。**最悪 O(n)**

Day 1 で「`HashSet` の `contains` は平均 O(1)」と、「平均」を付けて書いたのは、このためです。`String` や `Integer` をキーにするなら、ふつうは十分にばらけるので、O(1) と考えてかまいません。気をつけるのは、自分で `hashCode` を書くときです。書き方は、トピック「エンティティを入れるときの落とし穴」で学びます。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
速いのは、**キーで** 引くときだけです。`containsValue(x)` や `values().contains(x)` のように **値から** 探すと、場所を計算できないので、全部を見ることになります（容量が件数に合わせて増える、ふつうの使い方なら O(n)）。ループの中で使うと、Day 1 の「隠れたループ」になります。
</div>

### HashSet の中身は HashMap

`HashSet` は、中に `HashMap` を1つ持ち、**要素をキーとして** 入れています（値には、決まった目印を入れているだけです）。`add` は `put`、`contains` は `containsKey` を呼んでいるので、今日学ぶことは、落とし穴も含めて、すべて `HashSet` にも当てはまります。

## 3. 件数が増えたら、配列を大きくする <span class="sec-core">★重点</span>

場所が 8か所のまま 8,000件を入れたら、どんなにばらけても、1つの場所に平均 1,000件がつながります。これでは O(1) になりません。

そこで `HashMap` は、**件数が「容量 × 0.75」を超えたら、容量（配列の長さ）を2倍にします**。この 0.75 を **負荷率**（load factor）といいます。`java.util.HashMap` の容量は、何も指定しなければ 16 から始まるので、ふつうは、12件を超えたとき、つまり13件目を入れたときに 32 になります。

{% include figure.html src="day4/resize.svg" alt="上：長さ8の配列に7件が入り、8 × 0.75 = 6 件を超えた。場所1には 09 と 01 がつながっている。下：長さ16の配列を作り、全部のキーの場所を計算し直して移す。01、02、03、04 は同じ場所のまま、09 は場所9、42 は場所14、10 は場所15に移り、どの場所も1件以内になる。" caption="図4-3　容量の0.75倍を超えたら2倍の配列を作り、場所を計算し直して移す（簡単にした計算）" %}

`ArrayList` のときと違い、**中身をそのままコピーすることはできません**。場所は「配列の長さで割った余り」なので、長さが変わると、場所も変わるからです。全部のキーの場所を、新しい長さで計算し直して移します。

移す1回は、全件を動かすので O(n) です。それでも、**2倍ずつ** 大きくするので、次に移すまでの間隔がどんどん長くなり、移す手間は、ならすと1件あたり一定です（Day 2 の3節「ArrayList は『伸びる配列』」と同じ理由）。

`get`・`put` が平均 O(1) になるには、次の2つが **両方とも** 必要です。

- **容量が、件数に合わせて増える**：場所の数が足りなければ、ばらけていても1か所に何件も集まる。これは `HashMap` がやってくれる
- **キーのハッシュ値が、十分にばらける**：全部のキーが同じ場所に集まるなら、容量をいくら増やしても、1か所に全件がつながったままになる。これは、キーのクラスの `hashCode` しだい

件数があらかじめ分かっているときは、`HashMap.newHashMap(1_000)`（Java 19 から）と書くと、1,000件を入れても途中で移さなくて済む大きさで作られます。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`new HashMap<>(1_000)` なら、1,000件を入れても途中で移さないと思う**：この数は「件数」ではなく「容量」の目安。容量は 1,024 になるので、その 0.75倍の 768件を超えたところで、一度移すことになる。件数で指定するなら `HashMap.newHashMap(件数)` を使う
</div>

## 4. 実装の落とし穴：HashMap を順に見る <span class="sec-core">★重点</span>

DB から注文番号の順に取ったデータを、`HashMap` に入れてから、順に画面へ出す処理を考えます。まず、テストデータの注文番号 1〜5 で動かします。

```java
// 注文番号（Integer）をキーにして、取ってきた順に入れる。注文番号は主キーなので、重ならない
List<Integer> orderNos = List.of(1, 2, 3, 4, 5);   // ORDER BY で番号順に取ってきたとする

Map<Integer, String> map = new HashMap<>();
for (Integer no : orderNos) {
    map.put(no, "注文" + no);
}
System.out.println(map.keySet());   // [1, 2, 3, 4, 5]（Java 21 で動かした例）
```

1〜5 が、注文番号の順に出てきました。この結果を見た先輩から、「本番でも、注文番号順に表示される？」と聞かれたとします。「はい、本番でも注文番号順に表示されます」と答えてよいでしょうか。何を根拠に、そう言えますか（または、言えませんか）。自分の答えと根拠を考えてから開いてください（記録ファイルに書く必要はありません）。

<details markdown="1">
<summary>答えと根拠を考えたら開く：別の注文番号で動かした結果と、その説明</summary>

この結果だけを根拠に、「はい」とは答えられません。確かめたのは、1〜5 を入れたときの表示だけだからです。`orderNos` だけを、別の注文番号に変えて動かしてみます。

```java
// orderNos = List.of(3, 18, 101, 250) のとき
System.out.println(map.keySet());   // [18, 3, 101, 250]（Java 21 で動かした例）
```

SQL には `ORDER BY` を付けていて、取ってきた時点では並んでいました。崩れたのは、**`HashMap` に入れ直したとき** です。

{% include figure.html src="day4/order.svg" alt="ORDER BY で番号順に取った 3、18、101、250 を HashMap に入れる。長さ16の配列では、3は場所3、18は場所2、101は場所5、250は場所10に入る。順に見ると、配列の場所の順に 18、3、101、250 と出てきて、番号順ではなくなる。LinkedHashMap は、入れた順もつないで覚えているので、3、18、101、250 の順に出てくる。" caption="図4-4　HashMap を順に見ると、入れた順ではなく、計算された場所の順に出てくる（Java 21 の HashMap の例）" %}

`HashMap` のどこにも、「何番目に入れたか」は記録されていません。Java 21 の実装では、順に見るときは配列の場所 0 から見ていくので、出てくる順番はハッシュ値しだいです。

1〜5 が順番どおりに見えたのは、**たまたま** です。`Integer` のハッシュ値は、その数そのものなので、小さい番号が続いていると、場所も 1, 2, 3, … と並びます。テストデータの番号はたいてい小さくて続いているので、テストは通り、本番のデータで初めて崩れることがあります。

ここまでと図4-4 は、Java 21 で動かして見えた、実装の動きです。**`HashMap` の仕様は、どんな順番も保証していません**。「場所の順に出る」ことを当てにしたコードも書かないでください。容量が大きくなって場所が変われば、同じ `HashMap` でも順番が変わることがあります。`HashSet` も同じです。

「本番でもこの順に表示されます」と答える根拠になるのは、動かして見えた順番や図ではなく、**仕様が保証する順番** です。

</details>

### ほしい順番に合わせて選ぶ

では、「注文番号順に表示する」という要件を、どう保証すればよいでしょうか。上のコードのどこを、どう変えるかを考えてから、次の表を見てください。

| ほしい順番 | 使うもの |
|---|---|
| 順番はどうでもよい（キーで引くだけ） | `HashMap`・`HashSet` |
| 入れた順 | `LinkedHashMap`・`LinkedHashSet` |
| キーの小さい順 | `TreeMap`・`TreeSet`（Day 8） |

`LinkedHashMap` は、`HashMap` のしくみに加えて、組どうしを **入れた順にもつないで** 覚えています。つなぐ分だけメモリは多く使いますが、`get`・`put` は `HashMap` と同じく平均 O(1) です。同じキーで `put` し直すと、値は置き換わりますが、順番は最初に入れたときのままです。

上のコードでは、SQL の `ORDER BY` で、すでに注文番号順に取ってきています。**その順番を保てばよい** ので、`new HashMap<>()` を `new LinkedHashMap<>()` に変えるだけで、どんな注文番号でも、取ってきた順、つまり注文番号順に出てくることが保証されます。`LinkedHashMap` が番号の順に並べ替えるわけではないので、ばらばらの順に入れれば、ばらばらのまま出てきます。

一方、`TreeMap` は、入れた順に関係なく、**キーの順に並べます**。取ってきた順が注文番号順ではないときでも、注文番号をキーにすれば、注文番号順に出てきます。

`List` もそのまま使うなら、表示には `List` を使い、`HashMap` は引くためだけに使うのもよい方法です（「アルゴリズムとデータ構造とは」の[「業務での選び方」](basics#business)）。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **SQL に `ORDER BY` を付けずに、順番を当てにする**：SQL の結果も、`ORDER BY` がなければ順番は保証されない。いつも ID 順に見えていても、件数が増えたり、インデックスを足したり、データを更新したりすると変わることがある。順番が要るなら、必ず `ORDER BY` を書く。並べる列の値が同じ行どうしの順番も決まらないので、いつも同じ順にしたいなら、`ORDER BY sold_at, sale_id` のように、重ならない列を最後に足す
- **`ORDER BY` を付けたから安心、と思う**：取ってきたあとで `HashMap`・`HashSet` に入れ直すと、その順番は保証されない。**SQL と Java の両方** を確かめる
- **`LinkedHashMap` に変えれば、行が消えることもないと思う**：守られるのは順番だけ。キーが重なると、`HashMap` と同じく、後の値で上書きされて1件になる。キーが重ならないかを、順番とあわせて確かめる（重なるときの持ち方は、「アルゴリズムとデータ構造とは」の[「業務での選び方」](basics#business)）
- **`Collectors.groupingBy`・`Collectors.toMap` の結果を、順番どおりだと思う**：今の Java では、何も指定しないと `HashMap` が作られる。入れた順にしたいなら、`Collectors.groupingBy(Order::memberId, LinkedHashMap::new, Collectors.toList())` のように、作る `Map` を指定する
</div>

## 5. 計算時間を測る <span class="sec-adv" data-about="hashCode がばらけるキーを、HashMap に入れる時間の見積もりと実測">発展</span>

「空の `HashMap` に n 件を入れる」時間を、`hashCode` の良し悪しで比べます。キーには、番号を1つ持つ `record` を2種類使います。`record` は、フィールドを並べるだけで作れる小さなクラスで、`equals` は自動で作られます（ここでは、`id` が同じなら `true`）。`equals` はどちらも正しく、違うのは `hashCode` だけです。

```java
/** hashCode がばらけるキー */
record GoodKey(int id) {
    @Override
    public int hashCode() {
        return Integer.hashCode(id);   // 番号そのもの
    }
}

/** hashCode がいつも同じ値になるキー */
record BadKey(int id) {
    @Override
    public int hashCode() {
        return 1;
    }
}
```

`BadKey` をキーにしても、結果は正しくなります。同じキーなら `hashCode` も同じ（いつも 1）なので、同じ場所を探し、`equals` で見つけられるからです。ただし、全部のキーが同じ場所に集まります。

いつもどおり、**先にコードから見積もり** ます。

`GoodKey` は、`put` が1回 平均 O(1)、それを n 回なので、全体で **O(n)**（配列を大きくして移す手間も含む）。件数を2倍にすると約2倍のはずです。

`GoodKey` で測った例です（時間はパソコンによって違います）。

```
== hashCode がばらけるキーを n 件入れる ==
n =   100,000   時間 =      1.06 ms   前の件数との比 =
n =   200,000   時間 =      2.54 ms   前の件数との比 = ×2.4
n =   400,000   時間 =      4.96 ms   前の件数との比 = ×2.0
n =   800,000   時間 =      7.60 ms   前の件数との比 = ×1.5
n = 1,600,000   時間 =     18.51 ms   前の件数との比 = ×2.4
比の中央値 = ×2.2（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）
```

1段ごとの比は ×1.5 から ×2.4 までばらついていますが、10万件から160万件まで、件数が16倍で時間は約17倍なので、見積もった O(n) と合っています。`BadKey` は、演習4で自分で見積もって、測ります。

## 6. もう少し詳しく <span class="sec-adv">発展</span>

### 本物の HashMap が、さらに工夫していること

`java.util.HashMap` は、ここまでのしくみに、次の工夫を足しています。

- **容量はいつも2のべき乗**（16、32、64、…）：2のべき乗なら、割り算の余りの代わりに、ビット演算 `ハッシュ値 & (容量 - 1)` で場所を求められます。結果は `Math.floorMod` と同じで、負の数でも 0 以上になります。
- **ハッシュ値の上の桁も混ぜる**：容量が小さいうちは、ハッシュ値の下の桁だけで場所が決まってしまうので、先に上の16ビットを下の16ビットに混ぜています。
- **ハッシュ値をノードに覚えておく**：配列を大きくするときに `hashCode()` を呼び直さずに済みます。引くときも、先にハッシュ値を比べ、同じときだけ `equals` を呼びます。
- **1つの場所に集まりすぎたら、木に変える**：容量が64以上で、1つの場所に8件を超えて集まると、連結リストから、並び順を持った木（Day 8）に変えます。容量が64より小さいうちは、木に変える代わりに、容量を2倍にして散らそうとします。キーが `String` のように大小を比べられるもの（`Comparable`）で、違うキーなら `compareTo` が 0 にならないなら、ハッシュ値が全部同じでも、1回 O(log n) で引けます。違うキーなのに `compareTo` が 0 になるものが多いと、どちらの枝に進むか決められず、最悪 O(n) です。5節「計算時間を測る」の `BadKey` のように大小を比べられないキーでも、どちらの枝に進むか決められないので、O(n) のままです。

### null の扱い

`HashMap` は、キーに `null` を1つだけ使えます（場所 0 に入ります）。値にも `null` を入れられるので、`get` が `null` を返したとき、「キーがない」のか「値が `null`」なのかは区別できません。区別したいときは `containsKey` を使います。演習で作る `MyHashMap` は、簡単にするため、キーに `null` を使えない決まりにしています。

### 全部を順に見る時間

`HashMap` を順に見るときや、`containsValue` で値から探すときは、空の場所も含めて配列を全部見るので、O(n + 容量) かかります。容量は件数に合わせて大きくなるので、ふつうは O(n) と考えてかまいません。10件しか入れないのに `new HashMap<>(1_000_000)` と書くと、10件を見るために約100万か所を調べることになります。

## トピック：エンティティを入れるときの落とし穴 <span class="sec-core">★重点</span> {#entity-pitfalls}

[Day 1 のトピック「エンティティを入れるときの落とし穴」](day1#entity-pitfalls)では、`equals` を書いていない `OrderEntity` を `List.contains` で探すと、同じ注文番号の別のインスタンスは見つからないことを見ました。`HashSet` や、`HashMap` のキーに入れて、別のインスタンスでも同じものとして扱いたいときは、`equals` に加えて **`hashCode` も** 必要です。

### equals だけ書いても、ほとんどの場合見つからない

`OrderEntity` に、注文番号が同じなら同じ注文とみなす `equals` だけを書いたとします。

```java
// 悪い例：equals だけを書き、hashCode を書いていない
@Override
public boolean equals(Object o) {
    return o instanceof OrderEntity other && orderId.equals(other.orderId);
}
```

`o instanceof OrderEntity other` は、「`o` が `OrderEntity` なら `true` になり、そのあとは `other` という名前の `OrderEntity` として使える」という書き方です（Java 16 から）。`o` が `null` やほかの型なら `false` になります。この `equals` で、`List` と `HashSet` から探してみます。

```java
OrderEntity order = new OrderEntity("A001", "M-00001", 1000);
OrderEntity again = new OrderEntity("A001", "M-00001", 1000);   // DB から取り直したものなど

List<OrderEntity> list = new ArrayList<>(List.of(order));
System.out.println(list.contains(again));   // true （List は equals だけで探す）

Set<OrderEntity> set = new HashSet<>(List.of(order));
System.out.println(set.contains(again));    // false（ほとんどの場合）
```

`List` では見つかるのに、`HashSet` では、ほとんどの場合見つかりません。`hashCode` を書いていないと、`Object` の `hashCode` が使われます。これは、中身に関係なく、インスタンスごとに（ほぼ）違う値を返します。まれに同じ値になることもありますが、当てにはできません。`order` と `again` のハッシュ値が違えば、たいていは **別の場所を探してしまいます**。たまたま同じ場所になっても、`HashMap` は先にハッシュ値を比べ、違えば別のキーと判断します。どちらの場合も、**`equals` は呼ばれません**。

{% include figure.html src="day4/entity-hash.svg" alt="上：equals だけを書いた場合。入れた注文 A001 は場所2に入っている。同じ注文番号の別のインスタンスで探すと、この例では hashCode が違うので場所5を探し、見つからない。場所が同じになっても、ハッシュ値が違えば equals は呼ばれない。下：equals と hashCode を両方とも注文番号から書いた場合。別のインスタンスでも hashCode が同じなので、同じ場所0を探し、equals で同じと分かって見つかる。" caption="equals だけでは、ほとんどの場合見つからない。hashCode も同じフィールドから計算する（別の場所になった場合の例。簡単にした計算）" %}

そこで、`equals` と `hashCode` には、次の約束があります。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
**`equals` が `true` になる2つは、`hashCode` も必ず同じ値にする。** そのために、`equals` を書いたら `hashCode` も書き、**`equals` で比べるフィールドだけから** 計算します。逆に、`hashCode` が同じでも `equals` が `true` とは限りません（衝突）。
</div>

```java
// 良い例：equals と hashCode を、両方とも注文番号から書く（注文番号は必ず入っている前提）
@Override
public boolean equals(Object o) {
    return o instanceof OrderEntity other && orderId.equals(other.orderId);
}

@Override
public int hashCode() {
    return orderId.hashCode();
}
```

比べるフィールドが2つ以上あるときは、`Objects.hash(storeId, productCode)` のように、まとめて計算できます。

**`record` なら、`equals` と `hashCode` は自動で作られます。** すべてのフィールドを比べるので、「店舗と商品の組」のような **キー専用の小さなクラス** に向いています。`record` ではない昔ながらのクラス（Bean）では、自分で書くか、Eclipse の「ソース」メニューで生成します。生成するときも、どのフィールドで比べるかは自分で選びます。

### 入れたあとでキーを書き換えると、引けなくなる

`equals` と `hashCode` を正しく書いても、まだ落とし穴があります。「倉庫と商品の組」をキーにして、在庫の数を持つ例です。

```java
// 倉庫と商品の組を表すキー（どちらのコードも必ず入っている前提）。
// equals と hashCode は正しいが、setter があって書き換えられる
public class StockKey {
    private String warehouseId;   // 倉庫コード
    private String productCode;   // 商品コード

    public StockKey(String warehouseId, String productCode) {
        this.warehouseId = warehouseId;
        this.productCode = productCode;
    }

    public void setWarehouseId(String warehouseId) { this.warehouseId = warehouseId; }

    @Override
    public boolean equals(Object o) {
        return o instanceof StockKey other
                && warehouseId.equals(other.warehouseId)
                && productCode.equals(other.productCode);
    }

    @Override
    public int hashCode() {
        return Objects.hash(warehouseId, productCode);
    }
}
```

```java
StockKey key = new StockKey("W01", "P001");
Map<StockKey, Integer> stock = new HashMap<>();
stock.put(key, 10);

key.setWarehouseId("W02");    // 悪い例：入れたあとで、キーのフィールドを書き換えた

System.out.println(stock.get(key));                           // null
System.out.println(stock.get(new StockKey("W01", "P001")));   // null
System.out.println(stock.size());                             // 1（入ってはいる）
```

`Map` に入っているのは、キーを指す参照です（Day 2 の4節「連結リスト（LinkedList）」）。`key` を書き換えると、`Map` の中のキーも変わります。しかし、**入っている場所は、入れたときのハッシュ値で決まったまま** です。

{% include figure.html src="day4/mutable-key.svg" alt="W01・P001 のキーは、場所2に入った。入れたあとで、キーの倉庫を W02 に書き換えた。キーは場所2に残ったまま。書き換えたキー（W02・P001）で引くと、場所1を探すので見つからない。元の内容のキー（W01・P001）で引くと、場所2を探すが、入っているキーはもう W02 なので、equals が false になり見つからない。在庫は入ったままなのに、どちらのキーでも引けない。" caption="書き換えたキーでも、元の内容のキーでも、見つからない（長さ8の配列で、簡単にした計算の例）" %}

新しい内容で引くと、ハッシュ値が、入れたときと違うので見つかりません。元の内容で引くと、ハッシュ値は合いますが、`equals` が `false` になります。入っているのに引けず、`remove(key)` で消すこともできません。例外も出ないので、気づきにくいバグです。[Day 3 のトピック](day3#entity-pitfalls)の「入れたあとで書き換える」問題が、ここでは「引けなくなる」という形で出てきます。

避け方は、**あとから変わらないものをキーにする** ことです。

- まず、**ID（`String`・`Integer` など）をキーにできないか** を考える。`String` は、作ったあとで中身が変わらない
- 2つ以上の項目を組にするなら、`record` にするか、フィールドを `final` にして setter を作らない（フィールドの型も、`String` のように中身が変わらないものにする）
- 倉庫を変えたいときは、キーを書き換えず、元のキーを `remove` して、新しいキーで `put` する。新しいキーの在庫がすでにあると、`put` では上書きされて消えるので、`merge` で足す

書き換えて困るのは、`equals`・`hashCode` で使っているフィールドだけです。注文番号だけで `equals`・`hashCode` を書いた `OrderEntity` なら、金額を書き換えても引けます。また、`Map` の **値** に入れたエンティティを書き換えても、引けなくなることはありません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い</span>

- **`equals` だけを書く、または `hashCode` だけを書く**：`HashSet`・`HashMap` で、同じものが見つからなかったり、2件入ったりする。必ず両方を、同じフィールドから書く
- **金額やステータスなど、あとで変わるフィールドも `hashCode` に入れる**：エンティティを `HashSet` に入れたあとで `setStatus` などを呼ぶと、見つからなくなる。全部のフィールドを選んで自動生成したときに起きやすい
- **エンティティを丸ごとキーにする**：たいていは ID をキーにすれば足りる。`Map<MemberEntity, …>` より `Map<String, …>`（会員 ID）のほうが、何で引くのかもはっきりする
</div>

<div class="callout" markdown="1">
**もっと知りたい人へ**：「エンティティは ID が同じなら同じとみなしてよいか」「まだ ID が決まっていない新規のデータはどう比べるか」といった、`equals` の決め方の詳しい話は、別の教材「[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)」の [Day 2](https://kj-saito-com.github.io/object_memory/day2) で扱います。
</div>

## 7. 他の言語では

| やりたいこと | Java | JavaScript | Python |
|---|---|---|---|
| キーで引く（※） | `HashMap` | `Map` | `dict` |
| 含まれるか調べる（※） | `HashSet` | `Set` | `set` |
| 入れた順を覚えているか | 覚えていない（`LinkedHashMap` なら覚える） | `Map`・`Set` は覚えている | `dict` は覚えている（3.7 から）。`set` は覚えていない |
| 自分のクラスを、中身が同じなら同じキーとみなす | `equals` と `hashCode` を書く | できない（同じオブジェクトだけが同じキー） | `__eq__` と `__hash__` を書く |
| 2つの値の組をキーにする | `record` | 両方が文字列なら、1つの文字列にまとめる（`JSON.stringify([a, b])` など） | タプル `(a, b)`（中にリストなどが入っていると使えない） |

※ どれもハッシュのしくみを使うのがふつうで、キーがばらけていれば平均 O(1) と考えてかまいません。ただし、JavaScript の仕様が決めているのは「全件を順に見るより速いこと」までで、O(1) を保証してはいません。

<div class="callout pitfall" markdown="1">
<span class="box-title">よくある間違い（JavaScript・Python）</span>

- JavaScript の `Map` に `{ id: 1 }` をキーとして入れると、同じ中身の別の `{ id: 1 }` では引けません。ID などの値をキーにします
- JavaScript のふつうのオブジェクト（`{}`）を `Map` の代わりに使うと、`"1"`・`"20"` のような整数の形のキーは、入れた順ではなく、小さい順に先に並びます。順番が大事なら `Map` を使います
- Python で `__eq__` だけを書いたクラスは、キーにしようとすると `TypeError` になります。Java と違い、書き忘れにその場で気づけます。`@dataclass(frozen=True)` を使うと、両方が作られ、あとからフィールドに別の値を入れることもできなくなります（フィールドに入れたリストの中身は変えられるので、キーには文字列や整数だけを持たせます）
</div>

## 8. 演習

演習は4つです。演習1〜3が<span class="sec-core">★重点</span>、演習4は<span class="sec-adv">発展</span>です。演習1にも発展の追加問題があります。答えや計測の結果は、記録ファイル `notes/day4.md` に書きます。

### 演習1：計算量を見積もる <span class="sec-core">★重点</span>

次の (a)〜(f) の計算量を、O 記法で答えてください。`n` は、(a)(d) では `map` に入っている件数、(b) では `orders` の件数、(c) では `members` の件数、(e) では `for` でまわす回数です。`m` は、(c) では `orders`、(d) では `names` の件数です。`String` のキーは、ハッシュ値が十分にばらけているものとして、**平均** で答えます。(a)〜(e) の `HashMap`・`MyHashMap` は、容量を指定せずに作ったもの（容量が件数に合わせて増える）とします。`notes/day4.md` に、**計算量と、その理由** を書きます。(f) は発展です。

(b) の `computeIfAbsent(キー, k -> new ArrayList<>())` は、キーがなければ空のリストを作って入れ、キーに対応するリストを返すメソッドです。返ってきたリストに注文を足すので、会員ごとに注文がまとまります。

```java
// (a)  map は HashMap<String, String>（会員 ID → 会員名。n 件入っている）
String name = map.get("M-00042");

// (b)  orders は ArrayList<Order>（n 件）。byMember は空の HashMap<String, List<Order>>
for (Order order : orders) {
    byMember.computeIfAbsent(order.memberId(), k -> new ArrayList<>()).add(order);
}

// (c)  members は ArrayList<Member>（n 件）、orders は ArrayList<Order>（m 件）
//      nameById は空の HashMap<String, String>。会員 ID は重ならない
for (Member member : members) {
    nameById.put(member.memberId(), member.name());
}
for (Order order : orders) {
    System.out.println(order.orderId() + " " + nameById.get(order.memberId()));
}

// (d)  map は (a) と同じ（n 件）。names は ArrayList<String>（m 件）。どの名前も map にはない
int found = 0;
for (String name : names) {
    if (map.containsValue(name)) {
        found++;
    }
}

// (e)  myMap は、演習2で作る MyHashMap<BadKey, Integer>（最初は空）。BadKey は、番号 id を1つ持つ record。
//      equals は id を比べる（record が自動で作る）が、hashCode は、いつも 1 を返すように書いてある
for (int i = 0; i < n; i++) {
    myMap.put(new BadKey(i), i);
}

// (f)  発展。c を容量の目安に指定した HashMap に10件だけ入れて、順に見る。c に対する計算量を答える
Map<Integer, String> big = new HashMap<>(c);
for (int i = 0; i < 10; i++) {
    big.put(i, "x");
}
for (Integer key : big.keySet()) {   // ← この拡張 for 文の計算量
    System.out.println(key);
}
```

### 演習2：HashMap を自分で作る <span class="sec-core">★重点</span>

`HashMap` と同じしくみのクラス `MyHashMap` を完成させます。

- **ファイル**：`src/main/java/com/example/algo/day4/MyHashMap.java`
- **書き換える場所**：`// TODO: 演習2-1`（`get` と `put`）と、`// TODO: 演習2-2`（`resize`）
- **テスト**：`src/test/java/com/example/algo/day4/MyHashMapTest.java`

ノードの `Node`、場所を計算する `indexFor`、空の配列を作る `newTable` は、できあがっています。

**手順**

1. **書き換える前に**、次の2つの問いの答えを `notes/day4.md` に書きます。
   - `get` で、計算した場所に `Node` が1つだけ入っていました。`equals` で比べずに、その値を返してもよいですか。それはなぜですか
   - 容量を16のままにして20万件を入れると、ハッシュ値が十分にばらけていても遅くなります。なぜですか。1つの場所には、平均で何件がつながりますか
2. `MyHashMapTest` を実行します。`ないキーで引くと null を返す` 以外の9件が赤になることを確かめます。
3. 演習2-1：`get` と `put` を書きます。手順は `TODO` のコメントに書いてあります。決まりは次のとおりです。
   - キーが同じかどうかは `equals` で比べる
   - `put` は、同じキーがあれば値を置き換えて **前の値** を返し、新しいキーなら `null` を返す
   - **キーに `null` は使えない**。`get(null)` と `put(null, …)` は `NullPointerException` を投げる（`indexFor` が投げるので、先に `indexFor` を呼べばよい）。値には `null` を入れてよい
4. もう一度 `MyHashMapTest` を実行します。`件数が容量の0.75倍を超えると、…` と `20万件を入れて全部引いても、1秒以内に終わる` の2件だけが赤になれば、演習2-1は完成です。
5. 演習2-2：`resize` を書きます。容量を2倍にし、すべての `Node` の場所を計算し直して移します。
6. もう一度 `MyHashMapTest` を実行し、10件すべて緑になれば完成です。

**ヒント**：`resize` は、図4-3 を見ながら、場所 1 につながった2つの `Node` を紙の上で1つずつ移してみると分かりやすくなります。`Node` の `next` を書き換えたあとで「元の並びの次」へ進もうとすると、どこへ行ってしまうかを考えてください。

### 演習3：売上の集計を直す <span class="sec-core">★重点</span>

売上の一覧を「店舗と商品の組」ごとに合計する処理が、正しく動いていません。同じ店舗・同じ商品の売上が1つにまとまらず、並び順も崩れています。

- **ファイル**：`src/main/java/com/example/algo/day4/SalesKey.java` と `SalesSummary.java`（同じフォルダ）
- **書き換える場所**：`SalesKey` の `// TODO: 演習3-1`（`equals` と `hashCode`）と、`SalesSummary` の `// TODO: 演習3-2`（`Map` を作る1行）
- **テスト**：`src/test/java/com/example/algo/day4/SalesSummaryTest.java`

**手順**

1. **書き換える前に**、次の3つの問いの答えを `notes/day4.md` に書きます。
   - `SalesKey` に `equals` だけを書いて `hashCode` を書かないと、同じ店舗・同じ商品の売上は1つにまとまりますか。それはなぜですか
   - `sales` は `ORDER BY` で販売日時の順に並んでいます。それなのに、`totalByKey` の結果の順番が崩れるのはなぜですか
   - `SalesKey` に `equals` と `hashCode` を正しく書き、さらに setter も付けたとします。S01・P001 の売上だけを集計した `Map`（`size()` は 1）に入っているキーの店舗コードを、あとから S02 に書き換えました。`size()` は 1 のままなのに、`new SalesKey("S01", "P001")` でも `new SalesKey("S02", "P001")` でも引けません。それぞれ、なぜですか
2. `SalesSummaryTest` を実行します。9件のうち、演習3-1 の4件（`店舗と商品が同じなら、…`、`hashCode は、…`、`同じ店舗と商品の売上が、…`、`合計が int の上限（約21億）を超えても、…`）と、演習3-2 の2件（`最初に出てきた組から順に並ぶ`、`同じ組がもう一度出てきても、…`）の、合わせて6件が赤になることを確かめます。
3. 演習3-1：`SalesKey` に `equals` と `hashCode` を書きます。条件は次のとおりです。
   - 店舗コードと商品コードが **両方とも** 同じときだけ、同じキーとみなす
   - `hashCode` は、`Objects.hash(storeId, productCode)` で、店舗コードと商品コードの **両方** から計算する
   - `equals` は、相手が `null` やほかの型なら `false` を返す
   - しくみを確かめるため、Eclipse の自動生成は使わずに書く
4. 演習3-2：`totalByKey` の結果が、`sales` に **最初に出てきた組から順に** 並ぶようにします。
5. もう一度 `SalesSummaryTest` を実行し、9件すべて緑になれば完成です。

### 演習4：hashCode の良し悪しを測る <span class="sec-adv" data-about="hashCode がいつも同じキーの時間を測り、ばらけるキーと比べる">発展</span>

5節「計算時間を測る」の測り方で、`BadKey` も測ります。

- **ファイル**：`src/main/java/com/example/algo/day4/Exercise4Main.java`
- **書き換える場所**：`main` メソッドの `// TODO: 演習4` の部分

**手順**

1. 実行する前に、`GoodKey` と `BadKey` それぞれについて、n 件を入れる処理の計算量をコードから見積もり、件数を2倍にしたら時間が約何倍になるはずかを、`notes/day4.md` の「予想」に書きます。
2. `// TODO: 演習4` の場所に、`BadKey` を測るコードを書きます。上にある `GoodKey` の書き方をまねし、件数は 1,000件から始めて4段階（8,000件まで）にします。
3. 実行して、`notes/day4.md` の「実測」に、比の中央値と、最後の段の件数と時間、予想と実測を比べた考察を書きます。

## 9. Day 4 の完了チェック

次の★の3つがそろえば、Day 4 は完了です。演習2・3は JUnit で、演習1は講師が `notes/day4.md` を読んで確認します。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- ★ 演習1（講師が確認）：(a)〜(e) の **計算量と、その理由** が `notes/day4.md` に書いてある
- ★ 演習2（JUnit で確認）：**`MyHashMapTest` が10件すべて緑** になった。実装前の2つの問いにも答えてある
- ★ 演習3（JUnit で確認）：**`SalesSummaryTest` が9件すべて緑** になった。実装前の3つの問いにも答えてある
- 発展：演習1の (f) に答えた。演習4の予想・実測の結果・考察を `notes/day4.md` に書いた
</div>

## 10. まとめ

{% include figure.html src="day4/summary.svg" alt="Day4のまとめ。1：しくみ。hashCode で場所を決め、equals で確かめる。同じ場所に集まったら、つないで並べる。件数が容量の0.75倍を超えたら、2倍の配列に移す。2：計算量。ハッシュ値がばらけていれば、get と put は平均 O(1)。hashCode が偏ると最悪 O(n)。値から探す containsValue は O(n + 容量)。配列を大きくする回の put も O(n) だが、たまにしか起きない。3：落とし穴。equals だけ書くと、ほとんどの場合見つからない。キーを書き換えると引けなくなる。並び順は覚えていない。4：選び方。引くだけなら HashMap、入れた順も要るなら LinkedHashMap、キーの順なら TreeMap（Day8）。" caption="図4-5　Day 4 のまとめ" %}

最後に、ページの先頭の「この日の要点」をもう一度読んでください。

これで Phase 1（基礎）は終わりです。次の Day 5 からは Phase 2「探索と木」に入り、まず、メソッドが自分自身を呼び出す「再帰」を学びます。
