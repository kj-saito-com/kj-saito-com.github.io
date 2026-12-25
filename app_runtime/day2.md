---
layout: default
title: "Day 2: 同じプロセスで同時に処理すると、何を共有するか"
---
# Day 2: 同じプロセスで同時に処理すると、何を共有するか

Day 1 では、1人で順番に操作しました。実際のアプリは、何人もが同時に使います。今日は、改修のレビューを頼まれた場面から、**1つのプロセスの中で、処理どうしが何を共有するか** を確かめます。

## この日のゴール

- 1つのプロセスの中で、いくつかのスレッドが同時に処理を進めることを、記録を指して説明できる
- 同時に進む処理が、どの部品と、どの値を共有しているかを見分けられる
- 改修のコードを読み、起きることと直し方を、記録を添えてレビューの言葉で伝えられる

## 1. レビューを頼まれた改修

備品申請アプリに、**状態ごとの件数** を出す改修の依頼が来ました。総務の佐藤さんは「承認待ち」の件数を、購買の鈴木さんは「承認済み」の件数を見ます。選んだ状態の件数を返す、小さな機能です。

開発した人は、数える部品 `RequestCounter` を作りました。説明には、こう書いてあります。

> このあと、件数のほかに、合計や最も古い申請日も返す予定です。どの計算にも同じ条件を使うので、最初に1回 `set_status` で条件を入れておき、計算のたびに渡さなくて済むようにしました。手元で、承認待ち・承認済みの両方の件数が正しいことを確かめています。

```python
class RequestCounter:
    """アプリの起動時に1つだけ作り、どのリクエストの処理からも使う。"""

    def __init__(self, request_list):
        self.request_list = request_list
        self.status = ""   # 数える条件

    def set_status(self, status):
        self.status = status

    def count(self):
        return len(self.request_list.search(LABELS[self.status]))
```

`self.status` は、この部品が持っている値です。このような、部品の中に持つ値を **フィールド** といいます（Python では「属性」ともいいます）。`LABELS` は、`pending` を「承認待ち」、`approved` を「承認済み」に読み替える表です。

件数を返す処理は、リクエストが届くたびに、次の順に動きます。`counter` は、起動時に1つだけ作った `RequestCounter` です。

```python
counter.set_status(status)     # ① 選ばれた条件を入れる
number = counter.count()       # ② 数える
```

申請のデータは Day 1 と同じ8件で、承認待ちは5件、承認済みは2件です。

## 2. 2人が同時に見たら

佐藤さんが **承認待ち**、鈴木さんが **承認済み** を、ほとんど同時に選びました。2人の処理が、次の順に進んだとします。

| 順番 | 佐藤さんの処理 | 鈴木さんの処理 |
|---|---|---|
| 1 | ① 条件を入れる（承認待ち） | |
| 2 | | ① 条件を入れる（承認済み） |
| 3 | ② 数える | |
| 4 | | ② 数える |

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
`notes/day2.md`（ファイルがない人は、[GitHub にある同じファイル]({{ site.exercises_url }}/notes/day2.md)の中身を、自分のメモにコピーします）の「予想」に、次の2つを書いてください。

1. 佐藤さんと鈴木さんの画面には、それぞれ何件と出るか
2. そう考えた理由。`counter` と `status` は、それぞれいくつあると考えたか
</div>

## 3. 同じ順で動かす

処理の進む順番は、実際にはそのときしだいです。ここでは、**いつも上の表の順に進むように待ち合わせる** 観察用のプログラムを使います。プログラムは、アプリを起動し、佐藤さんと鈴木さんの役として、2つのリクエストを送ります。

演習のフォルダで実行します（先頭に `(.venv)` が出ていなければ、Windows では `.venv\Scripts\activate`、Mac では `source .venv/bin/activate` を先に実行します）。

```
python day2/run.py field
```

ログが出たら、`notes/day2.md` の「field の記録」の表を埋めます。

1. 最後の「画面に出た結果」から、2人の **リクエスト ID** と件数を書き写します。
2. リクエスト ID を使って、それぞれの `event=status_received`（条件を受け取った）と `event=counted`（数えた）の行を探し、`status=` を書き写します。`counted` の `status=` は、**実際に数えるときに使った条件** です。
3. `thread=` と `counter=` を、2人で比べます。`thread=` は、処理を進めたスレッドの名前です。`counter=` は、使った部品を見分ける番号で、**同じ番号なら、同じ1つの部品** です。

**スレッド** は、プロセスの中で処理を進める流れです。このアプリを動かすソフト（Waitress）は、1つのプロセスの中にスレッドをいくつか用意しておき、届いたリクエストを空いているスレッドに任せます。だから、2人の処理が同時に進みます。

<details markdown="1">
<summary>アプリを動かせないとき：この記録を読む</summary>

<!-- log-check: day2 field -->
```text
2026-12-05 10:41:41.916 [start] INFO instance=local event=listening pid=35527
2026-12-05 10:41:41.926 [app] INFO instance=local request_id=444d06cb event=status_received thread=waitress-1 counter=0x106d2f0e0 status=pending
2026-12-05 10:41:41.926 [app] INFO instance=local request_id=464e37f4 event=status_received thread=waitress-0 counter=0x106d2f0e0 status=approved
2026-12-05 10:41:41.926 [app] INFO instance=local request_id=444d06cb event=counted thread=waitress-1 counter=0x106d2f0e0 status=approved number=2
2026-12-05 10:41:41.926 [access] INFO instance=local request_id=444d06cb GET /count 200
2026-12-05 10:41:41.936 [app] INFO instance=local request_id=464e37f4 event=counted thread=waitress-0 counter=0x106d2f0e0 status=approved number=2
2026-12-05 10:41:41.936 [access] INFO instance=local request_id=464e37f4 GET /count 200

画面に出た結果
  佐藤さん（リクエスト ID：444d06cb）：pending（承認待ち）を選んだ → 2件
  鈴木さん（リクエスト ID：464e37f4）：approved（承認済み）を選んだ → 2件
```

</details>

<details markdown="1">
<summary>表を埋めたら開く：何が起きたか</summary>

佐藤さんは承認待ちを選んだのに、**2件** と出ました。本当は5件です。エラーは出ていません。

{% include figure.html src="day2/field.svg" alt="1つのプロセスの中に、佐藤さんの処理のスレッドと、鈴木さんの処理のスレッドがある。どちらも、1つだけの RequestCounter を使う。1：佐藤さんの処理が、status に pending を入れる。2：鈴木さんの処理が、同じ status を approved に上書きする。3：佐藤さんの処理が数えると、approved が使われ、2件になる。4：鈴木さんの処理も approved で数え、2件になる。" caption="図2-1　1つの部品のフィールドを、2つの処理が使った" %}

- 2人の処理は、**別のスレッド** で進みました（`thread=` が違う）。
- 使った部品は、**同じ1つ** でした（`counter=` が同じ）。部品が1つなら、その中の `status` も1つです。
- 佐藤さんの処理は、`pending` を受け取りました。しかし、数える前に、鈴木さんの処理が `status` を `approved` に上書きしました。佐藤さんの `counted` の行は、`status=approved` です。

開発した人の確かめ方では、見つかりません。1人で順番に操作すると、条件を入れた直後に数えるので、いつも正しい件数になります。実際の環境でも、条件を入れてから数えるまでの間に、たまたまほかの処理が入ったときだけ間違うので、**あとから再現するのは難しい** 不具合です。

</details>

## 4. 直した案を、同じ順で動かす

直した案では、部品に条件を覚えさせず、数えるたびに **引数** で渡します。

```python
class RequestCounter:
    """アプリの起動時に1つだけ作り、どのリクエストの処理からも使う。"""

    def __init__(self, request_list):
        self.request_list = request_list

    def count(self, status):
        return len(self.request_list.search(LABELS[status]))
```

```python
number = counter.count(status)   # 選ばれた条件を、そのまま渡して数える
```

部品は、今度も1つだけ作って、みんなで使います。

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
3節「同じ順で動かす」と同じ順に進めると、2人の画面には何件と出るでしょうか。部品は1つのままなのに、そうなると考えた理由は何でしょうか。`notes/day2.md` の「argument の予想」に書いてください。
</div>

```
python day2/run.py argument
```

「argument の記録」の表を埋めて、予想と比べます。プログラムを動かすたびに、アプリは新しく起動します。スレッドの名前や部品の番号が、前の記録とたまたま同じになることもありますが、意味はありません。前の記録の番号とは比べず、**1回の記録の中で、2人を比べて** ください。

<details markdown="1">
<summary>アプリを動かせないとき：この記録を読む</summary>

<!-- log-check: day2 argument -->
```text
2026-12-05 10:52:42.013 [start] INFO instance=local event=listening pid=35544
2026-12-05 10:52:42.020 [app] INFO instance=local request_id=48bd4036 event=status_received thread=waitress-1 counter=0x107596f90 status=pending
2026-12-05 10:52:42.020 [app] INFO instance=local request_id=3e05fe3f event=status_received thread=waitress-0 counter=0x107596f90 status=approved
2026-12-05 10:52:42.020 [app] INFO instance=local request_id=48bd4036 event=counted thread=waitress-1 counter=0x107596f90 status=pending number=5
2026-12-05 10:52:42.020 [access] INFO instance=local request_id=48bd4036 GET /count 200
2026-12-05 10:52:42.020 [app] INFO instance=local request_id=3e05fe3f event=counted thread=waitress-0 counter=0x107596f90 status=approved number=2
2026-12-05 10:52:42.020 [access] INFO instance=local request_id=3e05fe3f GET /count 200

画面に出た結果
  佐藤さん（リクエスト ID：48bd4036）：pending（承認待ち）を選んだ → 5件
  鈴木さん（リクエスト ID：3e05fe3f）：approved（承認済み）を選んだ → 2件
```

</details>

<details markdown="1">
<summary>表を埋めたら開く：何が変わったか</summary>

佐藤さんは5件、鈴木さんは2件で、どちらも正しくなりました。

{% include figure.html src="day2/argument.svg" alt="1つのプロセスの中に、佐藤さんの処理のスレッドと、鈴木さんの処理のスレッドがある。どちらも、1つだけの RequestCounter を使う。条件は、佐藤さんの処理が pending、鈴木さんの処理が approved を、それぞれ別に持っている。数えるときに引数で渡すので、佐藤さんは5件、鈴木さんは2件になる。" caption="図2-2　条件は、それぞれの処理が持ち、引数で渡す" %}

進む順番も、スレッドが別なことも、部品が1つなことも、前と同じです。変わったのは、**条件の置き場所** です。`status` は、リクエストごとの処理がそれぞれ持っているので、ほかの処理に上書きされません。

2つの案を並べて、2節「2人が同時に見たら」の表と同じ順に、1手ずつ追ってみましょう。佐藤さんが選んだ `pending` が、それぞれの案でどこにあるかを見てください。

{% include condition-trace.html %}

部品を1つだけ作って使い回すこと自体は、悪くありません。`request_list` のように、**どのリクエストでも同じで、変わらないもの** は、共有する部品に持たせてかまいません。**リクエストごとに違う値** は、引数で渡します。

</details>

## 5. レビューのコメントを書く

開発した人に返すコメントを、`notes/day2.md` の「レビューのコメント」に書きます。次の3つを入れてください。

1. どの行で、どんな使われ方をしたときに、何が起きるか
2. 根拠になった記録の行
3. どう直すとよいか

「フィールドを使ってはいけない」だけでは、相手は、なぜ直すのか、どこまで直すのかを判断できません。

> Day 5 では、アプリのプロセスを **2つ** に増やします。今日は、1つのプロセスの中で「見えてしまう」ことが問題でした。プロセスが分かれると、何が見えて、何が見えなくなるでしょうか。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 2つのリクエストの行を、リクエスト ID で分けて、進んだ順番を説明できる
- 別のスレッドが同じ部品を使ったことを、`thread=` と `counter=` を指して言える
- 佐藤さんの画面に、その件数が出た理由を、`status` の変わり方で説明できる
- レビューのコメントに、起きること・根拠・直し方を書いた
</div>

## もっと知りたい人へ

<details markdown="1">
<summary>スレッドごとに値を持つ ThreadLocal</summary>

Java には、スレッドごとに別々の値を持てる **ThreadLocal** というしくみがあります（Python にも `threading.local` があります）。引数で渡しにくいところまで値を届けたいときに使われ、フレームワークの中でもよく使われています。

ただし、アプリを動かすソフトの多くは、終わったスレッドを捨てずに、**次のリクエストの処理に使い回します**。前の処理が値を消し忘れると、次に同じスレッドで動いた、別の人の処理から読めてしまうことがあります。使うときは、処理の終わりに必ず消します。まず引数で渡せないかを考えるほうが、間違いが少なくなります。

</details>

<details markdown="1">
<summary>Java のアプリでも、同じことが起きるか</summary>

起きます。たとえば Spring では、`@Service` を付けたクラスの実体は、特に指定しなければ1つだけ作られ、どのリクエストの処理からも使われます。そのフィールドに検索条件を入れると、今日と同じ間違いになります。

「1つのリクエストは、初めから終わりまで、いつも同じ1つのスレッドで処理される」とは限りません。途中の処理を別のスレッドに任せる書き方もあります。リクエストごとの値が、どこにあり、誰から見えるかで考えます。

</details>
