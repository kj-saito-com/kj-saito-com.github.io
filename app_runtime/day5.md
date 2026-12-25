---
layout: default
title: "Day 5: 2インスタンスに増やすと、なぜログイン画面に戻るか"
---
# Day 5: 2インスタンスに増やすと、なぜログイン画面に戻るか

Day 1 の調査メモ（`notes/day1.md`）を、もう一度開いてください（ファイルがない人は、自分のメモを開きます）。ログインの直後に申請一覧を開くと、またログイン画面が出る、という報告の件です。手元では、症状が起きませんでした。

検証担当の人に、検証環境の動かし方を聞きました。

> 本番では全社員が使うので、負荷に備えて、アプリを2つ動かす予定です。検証環境も、本番を想定して、同じように **アプリを2つ** 動かしています。報告した症状は、この検証環境で出ました。

## この日のゴール

- ログインと一覧を、それぞれどのインスタンスが処理したかを、記録で示せる
- Cookie が運ぶものと、サーバー側に置くものを、図に描き分けられる
- 設定を1つだけ変えて比べ、その設定が結果に関わっているかを、記録から説明できる
- 似た症状の記録を読み、事実と仮説を分けて、次に確かめる場所を決められる

## 1. 2台にした検証環境

同じアプリを2つ起動し、それぞれを A・B と呼びます。起動して動いているアプリの1つ1つを、**インスタンス** といいます。A と B は、同じコードから起動した、**別々のプロセス** です。

利用者が開く URL は、1つのままです。**入口** の役目のソフト（**ロードバランサー** といいます）が、届いたリクエストを A か B に振り分けます。

{% include figure.html src="day5/setup.svg" alt="ブラウザは、いつも同じ入口 localhost:8090 に送る。入口は、1 ログインをアプリ A に、2 一覧をアプリ B に送る。A と B は同じコードから起動した別々のプロセスで、どちらも、申請一覧のデータがある同じ DB につながる。" caption="図5-1　2台にした検証環境" %}

この演習の入口は、最初に試す設定では、**ログインはいつも A、申請一覧はいつも B** に送ります。何度やっても同じ順になるように、学習用に決めたものです。実際のロードバランサーは、順番に送る・空いているほうに送るなど、構成によって振り分け方が違います。そのため、実際の現場では、症状が出たり出なかったりすることもあります。

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
A でログインし、申請一覧を B が処理します。結果は、手元で確かめたときと **同じ** になるでしょうか。次の2つを、`notes/day5.md`（ファイルがない人は、[GitHub にある同じファイル]({{ site.exercises_url }}/notes/day5.md)の中身を、自分のメモにコピーします）の「予想」に書いてください。

1. 申請一覧は開くか、ログイン画面に戻るか。そう考えた理由
2. それを確かめるには、どの記録の、どこを見ればよいか
</div>

## 2. 検証環境で、同じ操作をする

この日は、同じ操作を3回、設定を変えて動かし、記録を比べます。

| | 振り分け（ログイン → 一覧） | ほかの設定 | どこでするか |
|---|---|---|---|
| 条件1 | A → B | そのまま | 2節（この節） |
| 条件2 | A → A（ここだけ変える） | 条件1と同じ | 4節「振り分けだけを変えて…」 |
| 条件3 | A → B（条件1に戻す） | 1つだけ変える（何を変えるかは、5節で書きます） | 5節「振り分けを戻し…」 |

条件1を基準にします。条件2と条件3は、それぞれ条件1から設定を1つだけ変えたものです。結果は、表を埋めながら確かめます。

**アプリを動かせない人** は、2.1 と 2.2 は読むだけにして、2.3「記録を表にする」に進みます。条件1〜3のそれぞれに、同じ操作をしたときの記録を「アプリを動かせないとき」の折りたたみに載せてあり、表も問いも、その記録で埋められます。

動かす人で、まだ準備をしていない人は、「[演習の準備](setup#container)」の4節「コンテナを使えるようにする」を済ませます。Day 1〜3 のアプリが動いていたら、`Ctrl + C` で止めておきます。Day 4 のコンテナが残っていたら、`day4` フォルダで `docker compose down --volumes` を実行して消します。

コマンドプロンプトに、前に設定した `LIST_APP`・`SESSION_STORE` が残っていると、このあと指定する設定ファイルより優先され、比べる条件がずれます。起動の前に、`set LIST_APP=` と `set SESSION_STORE=` を実行して消しておきます（Mac は `unset LIST_APP SESSION_STORE`）。

### 2.1 検証環境を起動する

演習のフォルダの `day5` に移動して、起動します。このあとのコマンドは、すべて `day5` フォルダで実行します。

```
cd day5
docker compose down --volumes
docker compose --env-file settings/1-a-b-memory.env up --detach --build --wait
```

- 2行目は、前に動かした分を、DB の中身も含めて消し、**初期状態に戻す** コマンドです。初めてのときは、消すものがなくてもかまいません。
- 3行目は、入口・A・B・DB を起動し、使えるようになるまで待つコマンドです。DB には、申請一覧のデータが自動で登録されます。

`--env-file` で渡したファイルには、この環境の設定が2つ書いてあります。

```
LIST_APP=app-b
SESSION_STORE=memory
```

`LIST_APP` は、申請一覧を処理するアプリです。`SESSION_STORE` は、アプリが **セッション** を置く場所で、`memory` は、アプリのプロセスのメモリを表します。セッションは、「この人は、佐藤としてログインしている」のような、利用者ごとの状態です。

### 2.2 新しいブラウザの状態で操作する

前に操作したときの記録が残らないように、**InPrivate ウィンドウ**（Chrome では **シークレット ウィンドウ**）を使います。すでに開いているものを **全部閉じてから**、新しく1つ開きます（Edge は `Ctrl + Shift + N`、Mac の Chrome は `Command + Shift + N`）。1つでも残っていると、状態が引き継がれます。

1. 開発者ツールの「ネットワーク」を開き、「ログを保持」にチェックを付けます。
2. <http://localhost:8090/login> を開きます。ポートは、Day 1 の 8000 と違います。
3. `sato`・`demo` でログインし、「ログインしました」と出たら、「申請一覧を開く」を押します。

### 2.3 記録を表にする

次の表を、調査メモ（`notes/day1.md`）の最後に貼り付けて、**条件1** の列を埋めます。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：notes/day1.md の最後に足す表</summary>

```
## 検証環境（2インスタンス）での結果（Day 5）

| 見ること | 条件1 | 条件2 | 条件3 |
|---|---|---|---|
| 一覧を処理するアプリ（LIST_APP） | app-b | app-a | app-b |
| セッションの置き場所（SESSION_STORE） | memory | memory |  |
| ログインのリクエスト ID |  |  |  |
| ログインを処理したインスタンス |  |  |  |
| 一覧のリクエスト ID |  |  |  |
| 一覧を処理したインスタンス |  |  |  |
| 一覧のリクエストに、セッション用の Cookie はあったか |  |  |  |
| セッションは見つかったか |  |  |  |
| 一覧の応答コードと転送先 |  |  |  |
| 画面に出たもの |  |  |  |

- 原因の仮説と、根拠になった行：
- 検証担当への返事：
```

</details>
</div>

1. ブラウザの「ネットワーク」で、ログインを送った行（`login` の `POST`）と、一覧を開いた行（`requests`）の `X-Request-ID` を書き写します。一覧の行は、状態コードと、応答ヘッダーの `Location` も見ます。
2. A と B のログを、それぞれ表示します。
   ```
   docker compose logs --no-log-prefix app-a
   docker compose logs --no-log-prefix app-b
   ```
3. 書き写した ID を、**両方のログ** で探します。どちらに出たかで、処理したインスタンスが分かります。
4. 一覧のリクエストの `[app]` の行を読みます。

   | 書いてあること | 意味 |
   |---|---|
   | `event=session_lookup` | ログインしている人かどうかを調べた |
   | `cookie=present` / `absent` | ブラウザが、セッション用の Cookie を送ってきた / 送ってこなかった |
   | `result=found` / `not_found` | その Cookie の ID で、セッションが見つかった / 見つからなかった |

**Cookie** は、サーバーから受け取ってブラウザが覚えておき、次からのリクエストに付けて送る、小さなデータです。このアプリは、ログインに成功したときに、**セッション ID**（セッションを探すための番号）だけを Cookie に入れて渡します。

> **2つの ID を混ぜない**：リクエスト ID は、リクエストごとに変わり、ログを探すために使います。セッション ID は、ログインしている間は同じで、知られると他人になりすまされる、秘密の値です。だから、ログにはセッション ID の値を書かず、あったかどうかだけを書いています。

<details markdown="1">
<summary>アプリを動かせないとき：条件1の記録を読む</summary>

同じ操作をしたときの記録の例です。画面では、「申請一覧を開く」を押すと、**またログイン画面が出ました**。

ブラウザの「ネットワーク」（上から、起きた順）

| 名前 | メソッド | 状態コード | Location | X-Request-ID |
|---|---|---|---|---|
| login | GET | 200 | | 2cbc839b |
| login | POST | 200 | | 0d3332b4 |
| requests | GET | 302 | /login | b23132b7 |
| login | GET | 200 | | 70646bd1 |

A のログ（`docker compose logs --no-log-prefix app-a`）

<!-- log-check: 1-a-b-memory A -->
```text
2026-12-05 10:32:18.268 [start] INFO instance=A event=listening address=0.0.0.0:8000 pid=1 session_store=memory request_list=postgres
2026-12-05 10:32:21.749 [access] INFO instance=A request_id=2cbc839b GET /login 200
2026-12-05 10:32:21.977 [app] INFO instance=A request_id=0d3332b4 event=login_succeeded user=sato
2026-12-05 10:32:21.979 [access] INFO instance=A request_id=0d3332b4 POST /login 200
2026-12-05 10:32:22.089 [access] INFO instance=A request_id=70646bd1 GET /login 200
```

B のログ（`docker compose logs --no-log-prefix app-b`）

<!-- log-check: 1-a-b-memory B -->
```text
2026-12-05 10:32:18.225 [start] INFO instance=B event=listening address=0.0.0.0:8000 pid=1 session_store=memory request_list=postgres
2026-12-05 10:32:22.085 [app] INFO instance=B request_id=b23132b7 event=session_lookup cookie=present result=not_found
2026-12-05 10:32:22.085 [access] INFO instance=B request_id=b23132b7 GET /requests 302 location=/login
```

</details>

## 3. 原因の仮説を立てる

報告と同じ症状が出ました。表の条件1を見ながら、次を書きます。

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
1. ブラウザは、一覧を開くとき、Cookie を送っていましたか。B は、その ID のセッションを見つけましたか
2. ログインのときに作られたセッションは、**A と B の、どちらから見える** と思いますか。設定（`SESSION_STORE=memory`）と、A・B のログを根拠に考えます。`notes/day5.md` の「仮説の図」に、ブラウザ・A・B・DB を箱で描き（文字だけでもかまいません）、**Cookie** と **セッション** がある場所を書き込みます
3. 調査メモの「原因の仮説と、根拠になった行」を書きます
</div>

<details markdown="1">
<summary>書いたら開く：条件1で起きたこと</summary>

{% include figure.html src="day5/memory.svg" alt="ログインを処理したアプリ A のメモリに、セッションがある。ブラウザは、Cookie でセッション ID を送っている。一覧を処理するアプリ B のメモリには、その ID のセッションがない。B は 302 で /login へ転送する。" caption="図5-2　セッションを、プロセスのメモリに置いたとき" %}

1. ログインは **A** が処理し、セッションを **A のプロセスのメモリ** に置きました。ブラウザには、セッション ID を Cookie で渡しました。
2. 一覧のリクエストは **B** に届きました。`cookie=present` なので、ブラウザは Cookie を送っています。
3. B は、自分のメモリでその ID を探しました。B と A は別のプロセスで、**メモリも別** です。`result=not_found` になり、ログインしていないと判断しました。
4. B は `302` と `Location: /login` を返しました。ブラウザは、それに従ってログイン画面を開きました。「ネットワーク」に、もう1つ `login` の行が増えたのは、このためです。

Day 2 の件数の間違いと比べてみましょう。Day 2 では、1つのプロセスの中で、2人の処理を進めた別々のスレッドが、**同じフィールドを見てしまう** ことが問題でした。今回は、プロセスが2つに分かれたので、**A のメモリを B から見られない** ことが問題になりました。

{% include figure.html src="day5/processes.svg" alt="左は Day 2。同じプロセスの中で、佐藤さんと鈴木さんの処理を、別々のスレッドが進め、どちらも、1つだけの条件のフィールドを使う。右は Day 5。A と B は別々のプロセスで、ログインを処理した A のメモリにはセッションがあるが、一覧を処理する B のメモリにはない。" caption="図5-3　Day 2 と Day 5 の、見える範囲の違い" %}

**もし `cookie=absent` だったら**、別の原因を考えます。B のメモリを調べる前に、ブラウザが Cookie を受け取れたか、送る条件（URL のホスト名や、`https` かどうかなど）に合っていたかを確かめます。画面に出る症状は同じでも、次に見る場所が変わります。

</details>

## 4. 振り分けだけを変えて、仮説を確かめる

仮説が正しければ、**ログインも一覧も A が処理すれば、一覧は開く** はずです。振り分けだけを変えて、確かめます。

条件2の設定は、次のとおりです。条件1と違うのは、`LIST_APP` の1行だけです。

```
LIST_APP=app-a
SESSION_STORE=memory
```

1. 初期状態に戻してから、条件2で起動します。
   ```
   docker compose down --volumes
   docker compose --env-file settings/2-a-a-memory.env up --detach --build --wait
   ```
2. InPrivate（シークレット）ウィンドウを全部閉じて、新しく開き、2.2「新しいブラウザの状態で操作する」と同じ操作をします。
3. 調査メモの表の **条件2** を埋めます。

<details markdown="1">
<summary>アプリを動かせないとき：条件2の記録を読む</summary>

画面では、申請一覧が開き、8件の申請が表示されました。ログインの `X-Request-ID` は 6b129248、一覧は 12eda8d3 で、一覧の状態コードは 200 でした。

A のログ

<!-- log-check: 2-a-a-memory A -->
```text
2026-12-05 10:33:28.876 [start] INFO instance=A event=listening address=0.0.0.0:8000 pid=1 session_store=memory request_list=postgres
2026-12-05 10:33:32.426 [access] INFO instance=A request_id=95527877 GET /login 200
2026-12-05 10:33:32.571 [app] INFO instance=A request_id=6b129248 event=login_succeeded user=sato
2026-12-05 10:33:32.573 [access] INFO instance=A request_id=6b129248 POST /login 200
2026-12-05 10:33:32.664 [app] INFO instance=A request_id=12eda8d3 event=session_lookup cookie=present result=found
2026-12-05 10:33:32.744 [access] INFO instance=A request_id=12eda8d3 GET /requests 200
```

B のログ

<!-- log-check: 2-a-a-memory B -->
```text
2026-12-05 10:33:28.920 [start] INFO instance=B event=listening address=0.0.0.0:8000 pid=1 session_store=memory request_list=postgres
```

</details>

<details markdown="1">
<summary>表を埋めたら開く：条件2で分かること</summary>

A がログインも一覧も処理したので、A のメモリにあるセッションが見つかり、一覧が開きました。2台あっても、**セッションがあるほうに届けば** 開きます。手元で症状が起きなかったのも、同じ理由です。1つのプロセスが、両方のリクエストを処理していました。

では、いつも同じインスタンスに送れば解決でしょうか。同じ利用者を同じインスタンスに送り続ける設定（**スティッキーセッション**）は、実際のロードバランサーにもあります。ただし、そのインスタンスが止まったり、入れ替えのために再起動したりすると、プロセスのメモリと一緒に、セッションも失われます。

</details>

## 5. 振り分けを戻し、設定をもう1つ変える

今度は、振り分けを条件1と同じ A → B に戻し、**セッションの置き場所だけ** を変えます。

```
LIST_APP=app-b
SESSION_STORE=postgres
```

`postgres` にすると、アプリは、セッションを DB（PostgreSQL）の `sessions` テーブルに置きます。ログイン・Cookie・一覧の処理は変わりません。置き場所を決めているのは `bihin/sessions.py` で、どちらの置き場所でも、使い方が同じになるように作ってあります。

```python
class MemorySessionStore:                 # SESSION_STORE=memory
    def find(self, session_id):
        return self._users.get(session_id)            # このプロセスのメモリを見る

class PostgresSessionStore:               # SESSION_STORE=postgres
    def find(self, session_id):
        ...  # DB の sessions テーブルを見る
```

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
A でログインし、B が一覧を処理します。条件1と、同じ操作・同じ振り分けです。**一覧のログの `cookie=` と `result=`、応答コード** は、それぞれ条件1から変わるでしょうか。`notes/day5.md` の「条件3の予想」に書いてください。
</div>

1. 初期状態に戻してから、条件3で起動します。
   ```
   docker compose down --volumes
   docker compose --env-file settings/3-a-b-postgres.env up --detach --build --wait
   ```
2. InPrivate（シークレット）ウィンドウを全部閉じて、新しく開き、同じ操作をします。
3. 調査メモの表の **条件3** を埋めます。空けておいた「セッションの置き場所」の欄には、上の設定の値を書きます。
4. DB の `sessions` テーブルを見ます（セッション ID は秘密の値なので、表示しません）。
   ```
   docker compose exec db psql -U bihin -c "SELECT user_id, created_at FROM sessions"
   ```

<details markdown="1">
<summary>アプリを動かせないとき：条件3の記録を読む</summary>

画面では、申請一覧が開き、8件の申請が表示されました。ログインの `X-Request-ID` は c150b9f5、一覧は 4c591da4 で、一覧の状態コードは 200 でした。

A のログ

<!-- log-check: 3-a-b-postgres A -->
```text
2026-12-05 10:34:39.504 [start] INFO instance=A event=listening address=0.0.0.0:8000 pid=1 session_store=postgres request_list=postgres
2026-12-05 10:34:43.076 [access] INFO instance=A request_id=495edf30 GET /login 200
2026-12-05 10:34:43.290 [app] INFO instance=A request_id=c150b9f5 event=login_succeeded user=sato
2026-12-05 10:34:43.291 [access] INFO instance=A request_id=c150b9f5 POST /login 200
```

B のログ

<!-- log-check: 3-a-b-postgres B -->
```text
2026-12-05 10:34:39.552 [start] INFO instance=B event=listening address=0.0.0.0:8000 pid=1 session_store=postgres request_list=postgres
2026-12-05 10:34:43.475 [app] INFO instance=B request_id=4c591da4 event=session_lookup cookie=present result=found
2026-12-05 10:34:43.481 [access] INFO instance=B request_id=4c591da4 GET /requests 200
```

DB の `sessions` テーブル

```
 user_id |          created_at
---------+-------------------------------
 sato    | 2026-12-05 10:34:43.290234+09
(1 row)
```

</details>

<details markdown="1">
<summary>表を埋めたら開く：条件1と条件3の違い</summary>

{% include figure.html src="day5/shared.svg" alt="ログインを処理したアプリ A は、DB にセッションを置く。ブラウザは、Cookie でセッション ID を送る。一覧を処理するアプリ B は、DB からセッションを見つけ、200 で一覧を返す。" caption="図5-4　セッションを、A と B の両方から見える DB に置いたとき" %}

| | 条件1 | 条件3 |
|---|---|---|
| 操作・入口の URL | 同じ | 同じ |
| ログイン → 一覧の振り分け | A → B | A → B |
| 一覧のリクエストの Cookie | あり（`present`） | あり（`present`） |
| **セッションの置き場所** | **A のプロセスのメモリ** | **両方から見える DB** |
| B が探した結果 | `not_found` | `found` |
| 一覧の応答 | `302`、`/login` へ転送 | `200`、申請一覧 |

振り分け先は、どちらも同じように変わりました。違うのは、**B からセッションが見えるか** です。どのインスタンスが処理しても同じ結果になるように、インスタンスをまたいで使う状態は、どのインスタンスからも見える場所に置きます。

条件1と条件3を並べて、ログインから一覧の応答までを、1手ずつ追ってみましょう。**Cookie が B に届いているか** と、**B が探す場所にセッションがあるか** を、分けて見てください。DB にある申請一覧のデータは、図では省いています。

{% include session-trace.html %}

</details>

## 6. 冒頭の問いに答える

> 手元では動くのに、なぜ本番ではログイン画面に戻る？

この教材の最初の問いです。ただし、Day 1 で報告を受け、この日に記録で確かめたのは、**検証環境で出た症状** です。本番で実際に起きたことを、確かめたわけではありません。

それでも、この問いは本番に関わります。検証環境は、本番を想定して2インスタンスにしたものです。本番でも、振り分けとセッションの置き場所が条件1と同じなら、**同じ症状が起こり得ます**。

Day 1 の調査メモの「まだ分からないこと」に、いまなら答えられます。検証環境で確かめたことをもとに、検証担当の人への返事を、調査メモの「検証担当への返事」に書いてください。次の3つを入れます。

1. 症状が出た理由（手元との違いも）
2. 根拠になった記録
3. どう直すか。直したあとに、何を確かめたか

書けたら、環境を止めます。

```
docker compose down --volumes
cd ..
```

## 7. 応用：画像だけが表示されない

ここからは、記録だけを読む課題です。アプリは動かしません。記録は、この課題のために作ったものです。

ログインの件が直ったあと、備品申請に、**見積書の画像を添付する機能** が加わりました。検証環境は、A と B の2インスタンスのままです。セッションは DB に置いています。ところが、検証担当の人から、次の報告が届きました。

> 申請の詳細はいつも開けます。でも、見積書の画像が **出るときと、出ないとき** があります。同じ申請を開き直しただけです。

{% include figure.html src="day5/attachment-screens.svg" alt="申請番号1042、モニター27インチの詳細を、2回開いた画面。14時20分11秒に開いた画面では、見積書の画像が表示された。14時20分40秒に開き直した画面では、同じ詳細が開いたが、見積書の画像だけが表示されなかった。" caption="図5-5　同じ申請の詳細を、2回開いた画面" %}

ブラウザの「ネットワーク」（上から、起きた順）

| 時刻 | 名前 | メソッドとパス | 状態コード | X-Request-ID |
|---|---|---|---|---|
| 14:20:11 | 1042 | `GET /requests/1042` | 200 | 7c1e9a02 |
| 14:20:11 | 58 | `GET /attachments/58` | 200 | 5b8d03f4 |
| 14:20:40 | 1042 | `GET /requests/1042` | 200 | e09b6c71 |
| 14:20:40 | 58 | `GET /attachments/58` | 404 | 1fa47d2e |

詳細の画面を開くと、ブラウザは、その中の画像を **別のリクエスト** で取りに行きます。だから、1回開くごとに2行あります。

A のアクセスログ

```text
2026-12-08 14:20:11.402 [access] INFO instance=A request_id=5b8d03f4 GET /attachments/58 200
2026-12-08 14:20:40.118 [access] INFO instance=A request_id=e09b6c71 GET /requests/1042 200
```

B のアクセスログ

```text
2026-12-08 14:20:11.327 [access] INFO instance=B request_id=7c1e9a02 GET /requests/1042 200
2026-12-08 14:20:40.196 [access] INFO instance=B request_id=1fa47d2e GET /attachments/58 404
```

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
いま手元にある記録は、これだけです。`notes/day5.md` の「添付画像の課題」に、次の4つを書いてください。

1. **分かった事実**：記録から、確かに言えること
2. **根拠になった一行**：事実を示している、ログの行
3. **原因の仮説**：こうではないか、と考えること
4. **次に確かめる場所**：仮説が正しいかどうかを、何を見て確かめるか
</div>

書けたら、[解答例](answers/day5#attachment)で、続きの調査と、画像の置き場所を確かめます。最後に、「画像の本体をどこに置けば、何が変わるか」も、自分の言葉で書いてください。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 条件1〜3の表を埋め、ログインと一覧を処理したインスタンスを、リクエスト ID で示せる
- Cookie にあるものと、サーバー側に置いてあるものを、図に描き分けた
- 条件1と条件3で、変えたもの1つと、変えなかったものを言える
- 検証担当の人への返事を、根拠になった記録と一緒に書いた
- 添付画像の課題で、事実と仮説を分けて書き、画像の本体の置き場所を変えると何が変わるかを説明できる
</div>

## もっと知りたい人へ

<details markdown="1">
<summary>セッションの置き場所は、DB だけか</summary>

どのインスタンスからも見える場所なら、DB でなくてもかまいません。読み書きの速い **Redis** などの保存先も、よく使われます。また、ログインの情報そのものに改ざんを防ぐ署名を付けて、Cookie に入れる方式もあります（この教材のアプリの Flask が標準で持つしくみも、この方式です）。その場合、ほかのプロセスのメモリにあるセッションを探す必要はなくなります。ただし、どのインスタンスにも **同じ署名の鍵** を設定しておかないと、別のインスタンスでは署名を確かめられず、やはりログイン画面に戻ります。また、サーバー側からログインを取り消しにくい、Cookie の中身を本人が読める、などの注意点もあります。

引き継いだアプリがどの方式かは、設定とコードで確かめます。

</details>

<details markdown="1">
<summary>再起動したときにも、ログイン画面に戻ることがある</summary>

セッションをプロセスのメモリに置いていると、インスタンスが1つでも、アプリを再起動しただけで、全員がログイン画面に戻ります。プロセスが終わると、そのメモリの中身もなくなるからです。

今回の症状がこれではないことは、起動ログで分かります。ログインから一覧までの間に、`event=listening` の行が増えていません。症状が似ているときは、記録で原因を分けます。

</details>
