---
layout: default
title: アルゴリズムとデータ構造とは
---
# アルゴリズムとデータ構造とは

「アルゴリズム」と「データ構造」が何かと、業務のコードでデータ構造をどう選ぶかをまとめたページです。

<div class="callout important" markdown="1">
**Day 1 の前に読むのは、前半の「[手順としまい方](#basics)」までです。**
後半の「[業務での選び方](#business)」は、まだ習っていないデータ構造が多く出てくるので、最初は全部分からなくてかまいません。各 Day を進めながら、また研修のあとも、「この処理には何を使えばいいか」と迷ったときに見返してください。
</div>

## 手順としまい方 {#basics}

**アルゴリズム** は、処理の **手順** です。「端から1件ずつ比べる」「真ん中と比べて半分を捨てる」のように、データをどういう順番でどう扱うかを決めたものです。

**データ構造** は、データの **しまい方**（並べ方・持ち方）です。同じデータでも、1列に並べておくのか、順番に並べておくのか、グループごとに分けておくのかで、しまい方が変わります。

本棚にたとえると、同じ8冊の本でも、並べ方によって速くできることと遅くなることが変わります。

{% include figure.html src="overview/bookshelf.svg" alt="同じ8冊の本を3通りに並べた図。1：届いた順の配列に並べると、何冊目かで取るのは速いが、ある本を探すには端から全部見る。2：あいうえお順の配列に並べると、真ん中から半分ずつ絞って探せて速いが、本を足すときは後ろをずらして場所をあける。3：頭文字の行ごとに箱に分けると、その箱だけ見れば探せて速いが、全部を順番どおりに見るには並べ直しが要る。箱の中の順番はばらばら。" caption="同じ本でも、並べ方（データ構造）で速いことと遅いことが変わる" %}

ここから分かることが2つあります。

- **どんな操作も速い、万能なしまい方はありません。** 「探す」「足す」「順番に見る」のうち、何をよくするかで、しまい方を選びます。
- **速い手順は、それに合ったしまい方を前提にしています。** 「半分ずつ絞って探す」手順（二分探索）は、本があいうえお順に並んでいないと使えません。データベースのインデックスが速いのも、データを B-tree という木の形でしまっておくからです。

だから、アルゴリズムとデータ構造は、いつもセットで学びます。業務のコードでも、手順はほとんど変えずに、しまい方を変えるだけで、かかる時間がどれだけ変わるのか、[Day 1](day1) の演習で確かめてみましょう。

### このカリキュラムで扱う、主なデータ構造

| データ構造 | たとえると | Java のクラス | 学ぶ Day |
|---|---|---|---|
| 配列・リスト | 1列に並んだ本棚 | 配列、`ArrayList`、`LinkedList` | Day 2 |
| スタック・キュー | 積み重ねた皿／レジの行列 | `ArrayDeque` | Day 3 |
| ハッシュ | 頭文字ごとの箱 | `HashMap`、`HashSet` | Day 4 |
| 木・ヒープ | 分かれ道をたどって探す索引 | `TreeMap`、`PriorityQueue`、DB の B-tree | Day 8 |
| グラフ | 駅と路線の地図 | （自分で作る） | Day 9 |

## 業務での選び方 {#business}

ここからは、各 Day を進めながら見返すための節です。表の「学ぶ Day」を終えると、その行が分かるようになります。

### 業務では、エンティティを入れて使う

業務のコードでは、データ構造に入れるのは `String` や `Integer` だけではありません。ほとんどの場合、**1件のデータを表す自分たちのクラス**（エンティティ、Bean、DTO などと呼ばれます）のオブジェクトを入れます。

```java
// 注文1件を表すエンティティ（例）
public class OrderEntity {
    private String orderId;     // 注文番号
    private String memberId;    // 注文した会員の ID
    private LocalDate orderDate;
    private int amount;
    // getter・setter など
}
```

エンティティとデータ構造は、役割が違います。

- **エンティティ**：1件の中身をまとめる入れ物（注文1件の、番号・会員・日付・金額）
- **データ構造**：その1件を、たくさん、どう並べて持つか（注文の一覧を、順番どおりに持つのか、会員 ID で引けるように持つのか）

たとえば、DB から取った注文の一覧は `List<OrderEntity>`、会員 ID で会員を引くなら `Map<String, MemberEntity>`、会員ごとに注文をまとめるなら `Map<String, List<OrderEntity>>` のように、2つを組み合わせて使います。`Map` のキーには、`member.getMemberId()` のように、エンティティのフィールドを使います。

### 何をしたいかから選ぶ

データ構造は、「何をしたいか」から選びます。

{% include figure.html src="overview/choose.svg" alt="1：全部を順番に見る、i件目を読むなら List（ArrayList）。2：キーで探すなら Map。並び順が要らなければ HashMap、入れた順なら LinkedHashMap、キーの順なら TreeMap。3：あるかどうかだけ調べるなら Set（HashSet）。中身はエンティティより ID のことが多い。4：取り出す順番が決まっているなら、受け付けた順は ArrayDeque、優先度の順は PriorityQueue。" caption="何をしたいかから、データ構造を選ぶ" %}

1. **全部を順番に見る・i 件目を読む** → `List`（`ArrayList`）
2. **キー（ID など）で探す** → `Map`。並び順が要らなければ `HashMap`、入れた順も要るなら `LinkedHashMap`、キーの順に並べたいなら `TreeMap`
3. **あるかどうかだけ調べる** → `Set`（`HashSet`）。中身はエンティティそのものより、ID（`String` など）にすることが多い
4. **取り出す順番が決まっている** → 受け付けた順なら `ArrayDeque`（キュー）、優先度の順なら `PriorityQueue`

### 使い分けの一覧

| やりたい処理（業務の例） | 向いているデータ構造 | 理由 | 学ぶ Day |
|---|---|---|---|
| DB の検索結果を、画面に順番どおりに一覧表示する | `List<OrderEntity>`（`ArrayList`） | 順番を保ち、i 件目をすぐ読める | Day 2 |
| 会員 ID から会員を引く | `Map<String, MemberEntity>`（`HashMap`） | 会員 ID（`String`）を手がかりに、会員（`MemberEntity`）を引ける。会員が増えても、1回引く手間は平均するとほぼ一定 | Day 4 |
| 商品コードから単価を引く | `Map<String, Integer>`（`HashMap`） | 商品コード（`String`）を手がかりに、単価（`Integer`）だけを引く。商品の情報をまとめて使うなら `Map<String, ProductEntity>` | Day 4 |
| 1件ずつ SQL を発行する代わりに、まとめて取って ID で引く（N+1 の解消） | `Map<String, MemberEntity>`（`HashMap`） | 取ってきた結果を、ID で引けるようにしておく | Day 4・10 |
| 会員ごとに注文をまとめる | `Map<String, List<OrderEntity>>` | 会員 ID をキーに、注文のリストを持つ | Day 4 |
| カテゴリ別の件数・売上を集計する | `Map<String, Integer>`（`HashMap`） | カテゴリをキーにして足していく | Day 4 |
| 取り込んだデータの重複チェック、処理済み ID の記録 | `Set<String>`（`HashSet`） | データが増えても、「もうあるか」を1回調べる手間は、平均するとほぼ一定 | Day 1・4 |
| 2つの一覧の突き合わせ（退会した会員の注文など） | `Set<String>`（`HashSet`） | 片方を ID の Set にすると、O(m × n) が O(m + n) になる | Day 1 |
| ORDER BY の順を保ったまま、ID でも引く | `LinkedHashMap<String, OrderEntity>` | 入れた順を覚えたまま、キーで引ける（次の節） | Day 4 |
| 日付順に集計を並べる、「5,000円以上は送料無料」のような区分表を引く | `TreeMap<LocalDate, Integer>`、`TreeMap<Integer, Integer>` | キーの順に並び、「この値以下で一番大きいキー」も引ける | Day 8 |
| 受け付けた順に処理する（メール送信・バッチ処理（※）の実行待ち） | メール送信なら `Queue<MailEntity>`（`ArrayDeque`） | 先頭から取り出しても O(1) | Day 3 |
| 元に戻す（Undo）、画面の「戻る」 | `Deque<…>`（`ArrayDeque`。スタックとして使う） | 最後に入れたものから取り出す | Day 3 |
| 期限の近い順・優先度の高い順に処理する、売上トップ10を出す | `PriorityQueue<TaskEntity>` | 一番小さい（大きい）ものを、すぐ取り出せる | Day 8 |
| 月別（12か月）・曜日別のように、数が決まった集計 | 配列（`int[12]` など） | 添字で直接書き込める | Day 2 |
| よく使う検索条件の列を速く引く（DB 側） | インデックス（B-tree） | 並んだ木をたどるので、全件を見ずに済む | Day 8 |

※ **バッチ処理** は、たくさんのデータを、まとめて処理することです。たとえば、1日分の注文を、夜にまとめて集計します。画面の操作に1件ずつ応える処理と区別して、こう呼びます。

`LinkedList` は、この一覧に入っていません。業務では、まず選ぶ場面がないからです（[Day 2](day2)・[Day 3](day3)）。

### 迷いやすい選択：ArrayList と LinkedHashMap

「DB から ORDER BY で取った注文を、画面には取った順に表示したい。同じ処理の中で、注文番号でも引きたい」という場面は、業務でよくあります。`ArrayList` も `LinkedHashMap` も順番を保つので、どちらにするか迷います。

2つは、得意なことが違います。

| | `ArrayList<OrderEntity>` | `LinkedHashMap<String, OrderEntity>` |
|---|---|---|
| 順番どおりに全部見る | ○ | ○（入れた順） |
| i 件目を読む | ○ O(1) | ×（i 件目を読む方法がない） |
| 注文番号で引く | × O(n)（先頭から探す） | ○ ほぼ O(1) |
| 同じ注文番号が2件ある | 2件とも持てる | 後から入れた1件で上書きされる |

次の2つを確かめて選びます。

1. **i 件目が要るか**（何件目かで読む、ページを分けて表示する、など）→ 要るなら `List` が必要
2. **キーが重なることがあるか**（1人の会員に注文が何件もある、など）→ 重なるなら、`Map<キー, エンティティ>` には1件ずつしか入らない（`Map<キー, List<エンティティ>>` にする）

迷ったら、**`List` で持ち、引くための `Map` を別に作る** のが安全です。引く用の `Map` は、キーが一意かどうかで形を変えます。

**キーが一意のとき**（注文番号が主キーで、重なることがない）は、`Map<String, OrderEntity>` にします。

```java
List<OrderEntity> orders = orderRepository.findAllOrderByDate();   // 表示用（順番どおり）
// 注文番号は主キーなので重ならない。重なったら put が上書きして1件が消えるので、例外にして気づけるようにする
Map<String, OrderEntity> byId = new HashMap<>();                    // 引く用（注文番号 → 注文）
for (OrderEntity order : orders) {
    if (byId.putIfAbsent(order.getOrderId(), order) != null) {
        throw new IllegalStateException("注文番号が重なっています: " + order.getOrderId());
    }
}
```

**キーが重なることがあるとき**（会員番号で、その会員の注文をすべて引きたい）は、`Map<String, List<OrderEntity>>` にします。1つのキーに、注文の `List` をぶら下げます。

```java
Map<String, List<OrderEntity>> byMember = new HashMap<>();          // 引く用（会員番号 → その会員の注文すべて）
for (OrderEntity order : orders) {
    byMember.computeIfAbsent(order.getMemberId(), k -> new ArrayList<>()).add(order);
}
```

`Map<String, OrderEntity>` に重なるキーを `put` すると、エラーにならずに後の1件で上書きされます。一覧には2件あるのに、引くと1件しか返らない、という食い違いになります。キーが一意だと言い切れないときは、`Map<String, List<OrderEntity>>` を選びます。

**`List` と `Map` が持っているのは、注文そのものではなく、注文を指す矢印（参照）です**（[Day 2](day2) の「参照」）。注文の実体は1件につき1つで、2つに複製されるわけではありません。
{: #shared-refs}

{% include figure.html src="overview/shared-refs.svg" alt="List（表示用）の [0]〜[2] が注文 A001・B002・C003 を矢印で指し、Map（引く用）のキー A001・B002 の欄が同じ注文 A001・B002 を指している図。C003 はあとから List にだけ足したので、Map には C003 の欄がない。" caption="List と Map は、同じ注文を指す別々の入れ物" %}

このため、次の2つで結果が変わります。

- **注文の中身を書き換えた**（`setStatus` など）→ どちらからたどっても、書き換わっている。実体は1つだから
- **入れ物に足した・消した**（`add`・`remove`・`put`）→ その入れ物だけが変わる。`List` に足しても、`Map` には自動では入らない

上の作例は、取ってきた一覧をその処理の中で読むだけの場面です。途中で注文を足したり消したりするなら、`List` と `Map` を一緒に更新します。

キーが重ならず、i 件目も要らないことが分かっているなら、`LinkedHashMap` 1つで済ませてもかまいません。

<div class="callout" markdown="1">
**もっと知りたい人へ**：参照のしくみや、入れ物だけを複製するか中身まで複製するか（シャローコピーとディープコピー）は、データ構造ではなく Java のオブジェクトのしくみの話です。別の教材「[オブジェクトとメモリ](https://kj-saito-com.github.io/object_memory/)」の [Day 1](https://kj-saito-com.github.io/object_memory/day1)（参照のしくみ）と [Day 4](https://kj-saito-com.github.io/object_memory/day4)（どこまで複製するか）で扱います。
</div>

### エンティティを入れるときの落とし穴

自分たちのクラスをデータ構造に入れると、`String` や `Integer` だけのときには起きない問題が起きます。たとえば、`equals`・`hashCode` を（親クラスにも）書いていないエンティティは、ID が同じでも、別のインスタンスなら `List` の `contains` や `HashSet` で「同じもの」と判定されません。各 Day の「エンティティを入れるときの落とし穴」の節で、その Day のデータ構造ごとに扱います。
