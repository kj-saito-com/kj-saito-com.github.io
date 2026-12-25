---
layout: default
title: "Day 4: コンテナに移すと、接続先はどう変わるか"
---
# Day 4: コンテナに移すと、接続先はどう変わるか

Day 1〜3 で動かしたアプリは、申請一覧に、アプリの中に書いた固定のデータを使っていました（起動ログの `request_list=fixed`）。手元で試すための構成です。ここからは、その手元版を離れ、開発した人が DB につないでいた構成を調べます。

本番や検証環境では、申請一覧のデータを **DB**（データベース）に置き、アプリも DB も **コンテナ** で動かします。開発した人が、その準備をしています。

> 手元では、アプリも DB も、同じパソコンで直接動かしていました。DB の接続先は `localhost` で、一覧は問題なく出ていました。
>
> 今日、アプリと DB を、それぞれコンテナに移しました。接続先の設定は、動いていたものをそのまま使っています。ログインはできますが、**申請一覧を開くとエラーになります**。

**コンテナ** は、プログラムを、必要な部品と一緒に、ほかから区切って動かすしくみです。区切られた中には、専用のファイルの置き場所と、専用のネットワークの出入り口があります。

## この日のゴール

- 接続先の名前が、どこから見たものかを、図に書き分けられる
- 失敗したリクエストを、ブラウザ・アクセスログ・アプリケーションログの順に追える
- 例外の記録から、どの接続が失敗したかを読み、次に見る設定を決められる

## 1. コンテナでの動かし方

演習のフォルダの `day4/compose.yaml` に、動かし方が書いてあります。大事なところだけを抜き出しました。

```yaml
services:
  app:
    ports:
      - "127.0.0.1:8090:8000"   # 外から届く 8090 番を、コンテナの中の 8000 番につなぐ
    environment:
      DB_HOST: ${DB_HOST:-localhost}
      DB_PORT: "5432"
  db:
    image: postgres:18
```

`services` の下の `app` と `db` は、動かすものに付けた **サービス名** です。ここでは、1つのサービスが、コンテナ1つになります。`DB_HOST` と `DB_PORT` は、アプリが読む設定で、DB の接続先の **ホスト名**（相手を指す名前）と **ポート**（相手が待ち受けている番号）です。`DB_HOST` の値は、起動するときに渡すファイルで決めます。1つ目の設定は、手元で動いていた `localhost` です。

{% include figure.html src="day4/setup.svg" alt="パソコンの中に、ブラウザと、2つのコンテナがある。コンテナ app では備品申請アプリが 8000 番で待ち受け、コンテナ db では DB が 5432 番で待ち受けている。接続は2つある。接続1は、ブラウザからアプリへ。接続2は、アプリから DB へ。矢印は、つなぎたい相手を示す。" caption="図4-1　2つのコンテナと、つなぎたい相手" %}

一覧を出すには、2つの接続が要ります。**接続1** は、ブラウザからアプリへ。**接続2** は、アプリから DB へです。図の矢印は「つなぎたい相手」で、いまの設定で、そこに届くとは限りません。

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
`localhost` は「自分自身」を表す名前です。次の2つを、`notes/day4.md`（ファイルがない人は、[GitHub にある同じファイル]({{ site.exercises_url }}/notes/day4.md)の中身を、自分のメモにコピーします）の「予想」に書いてください。

1. ブラウザが `localhost:8090` を開くとき、アプリが `localhost:5432` につなぐとき、DB の中で `localhost` を使うとき、それぞれの `localhost` は、どこを指すか
2. 一覧がエラーになったのは、接続1と接続2の、どちらが失敗したからだと思うか
</div>

## 2. 失敗を起こして、記録を追う

**アプリを動かせない人** は、2.1 は読むだけにして、2.2「3つの記録を順に見る」の折りたたみの記録で進みます。

動かす人で、まだ準備をしていない人は、「[演習の準備](setup#container)」の4節「コンテナを使えるようにする」を済ませます。

### 2.1 起動して、操作する

演習のフォルダの `day4` に移動して、起動します。このあとのコマンドは、すべて `day4` フォルダで実行します。

2行目は、コマンドプロンプトに `DB_HOST` が残っていたときに消すものです（残っていると、設定ファイルより優先されます）。Mac では `unset DB_HOST` にします。

```
cd day4
set DB_HOST=
docker compose down --volumes
docker compose --env-file settings/1-localhost.env up --detach --build --wait
```

3行目は、前に動かした分を消して、初期状態に戻すコマンドです。4行目で、アプリと DB が起動し、DB には申請一覧のデータが自動で登録されます。

1. ブラウザで開発者ツールの「ネットワーク」を開き、「ログを保持」にチェックを付けます（開き方は、「[記録の読み方](logs#devtools)」の5節「ブラウザの「ネットワーク」を開く」）。
2. <http://localhost:8090/login> を開き、`sato`・`demo` でログインします。
3. 「申請一覧を開く」を押します。「画面を表示できませんでした」と出ます。

### 2.2 3つの記録を順に見る

`notes/day4.md` の「失敗の記録」を、次の順に埋めます。

1. **ブラウザ**：「ネットワーク」の `requests` の行で、状態コードと `X-Request-ID` を見ます。
2. **アクセスログ**：アプリのログを表示し、同じリクエスト ID の `[access]` の行を探します。
   ```
   docker compose logs --no-log-prefix app
   ```
3. **アプリケーションログ**：同じ ID の、`ERROR` の行を探します。その下に、`Traceback` から始まる **例外の記録** が続きます。**例外** は、処理の途中で起きた異常を知らせるしくみです。
4. DB が動いているかを見ます。`STATUS` に `healthy` とあれば、起動して、**自分のコンテナの中では** 接続を受け付けています。
   ```
   docker compose ps
   ```

例外の記録は、長くても、読むのは次の3か所です。

| 読むところ | 分かること |
|---|---|
| 下のほうの、`psycopg.OperationalError:` で始まる行（psycopg は、DB につなぐ部品） | **何が** 起きたか。つなごうとした **ホストとポート** も書いてある |
| 途中の `File "…"` の行のうち、`/srv/bihin/bihin/` で始まるもの | 失敗したときに通っていた、**このアプリのコード**。下にあるものほど、失敗した場所に近い |
| 最初の `event=unhandled_error` の行 | どのリクエストの処理だったか（リクエスト ID） |

`site-packages` と書いてある行は、Flask などの部品の中なので、まずは読み飛ばします。`psycopg.OperationalError` の下には、試した住所ごとに、同じ内容が繰り返されることがあります。

<details markdown="1">
<summary>アプリを動かせないとき：この記録を読む</summary>

ブラウザの「ネットワーク」

| 名前 | メソッド | 状態コード | 応答ヘッダーの X-Request-ID |
|---|---|---|---|
| login | GET | 200 | e0688ed5 |
| login | POST | 200 | ff169dea |
| requests | GET | 500 | 87418e33 |

アプリのログ（途中を省いています）

<!-- log-check: day4 1-localhost -->
```text
2026-12-05 01:32:20.465 [start] INFO instance=app event=listening address=0.0.0.0:8000 pid=1 session_store=memory request_list=postgres
2026-12-05 01:32:23.468 [access] INFO instance=app request_id=e0688ed5 GET /login 200
2026-12-05 01:32:23.614 [app] INFO instance=app request_id=ff169dea event=login_succeeded user=sato
2026-12-05 01:32:23.616 [access] INFO instance=app request_id=ff169dea POST /login 200
2026-12-05 01:32:23.705 [app] INFO instance=app request_id=87418e33 event=session_lookup cookie=present result=found
2026-12-05 01:32:23.792 [app] ERROR instance=app request_id=87418e33 event=unhandled_error error=OperationalError
Traceback (most recent call last):
（途中を省略）
  File "/srv/bihin/bihin/web.py", line 92, in show_requests
    rows = requests_source.search(status)
  File "/srv/bihin/bihin/request_list.py", line 25, in search
    with db.connect() as conn:
  File "/srv/bihin/bihin/db.py", line 7, in connect
    return psycopg.connect(
（途中を省略）
psycopg.OperationalError: connection failed: connection to server at "127.0.0.1", port 5432 failed: Connection refused
（途中を省略）
2026-12-05 01:32:23.792 [access] INFO instance=app request_id=87418e33 GET /requests 500
```

`docker compose ps`（必要な列だけ）

```text
SERVICE   STATUS                   PORTS
app       Up 3 seconds (healthy)   127.0.0.1:8090->8000/tcp
db        Up 6 seconds (healthy)   5432/tcp
```

</details>

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
記録を根拠に、`notes/day4.md` の「失敗の記録」の下の3つを書いてください。

1. 接続1は、成功したか。接続2は、成功したか。それぞれの根拠になる行
2. アプリは、**どこの** 5432 番につなごうとしたか
3. 次に、どの設定の、どこを見るか
</div>

<details markdown="1">
<summary>書いたら開く：失敗したのは、どの接続か</summary>

- **接続1は、成功しています。** ログインの画面が返り、一覧のリクエストも、アプリのアクセスログに出ています。`500` は、アプリが受け取って処理し、失敗したと **返した** 応答です。一覧を返す処理は例外で中断し、代わりに、アプリがエラーの画面を返しました。
- **接続2が、失敗しています。** 例外の記録に、`127.0.0.1` の 5432 番への接続を断られた（`Connection refused`）とあります。接続を始めたのは、`bihin/db.py` の `connect` です。
- `127.0.0.1` は、`localhost` を住所で書いたもので、「自分自身」です。接続を始めたのはアプリなので、指しているのは **アプリのコンテナの中** です。そこには、5432 番で待ち受けているものがありません。

{% include figure.html src="day4/localhost.svg" alt="ブラウザが使う localhost はパソコンを指す。パソコンの 8090 番はアプリのコンテナの 8000 番につながっているので、接続1は届く。アプリが使う localhost は、アプリのコンテナ自身を指す。そこには 5432 番で待ち受けるものがなく、接続2は断られる。DB は、別のコンテナで動いている。" caption="図4-2　同じ localhost でも、使う側によって指すものが違う" %}

DB のほうは、`healthy` なので、自分のコンテナの中では接続を受け付けています。アプリは、その DB ではなく、自分自身につなごうとして断られました。だから、**DB を起動し直しても、アプリがつなぐ相手は変わりません。** 次に見るのは、アプリが読む接続先の設定、`DB_HOST` です。DB から一覧を読めるかどうかは、接続先を直したあとに確かめます。

手元で動いていたときは、アプリも DB も、同じパソコンで直接動いていました。だから、アプリから見た「自分自身」に、DB がいたのです。

</details>

## 3. 接続先を変える

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
`DB_HOST` を、何に変えればよいでしょうか。1節「コンテナでの動かし方」の `compose.yaml` から探し、`notes/day4.md` の「接続先を変える」に、理由と一緒に書いてください。`DB_PORT` と、ブラウザで開く URL は、変える必要があるでしょうか。
</div>

**アプリを動かせない人** は、予想を書いたら、下の「アプリを動かせないとき」の記録に進み、「変えたあとの記録」を書きます。そのあと、折りたたみの下の「先に書く」で、2つの接続を図に描きます。

動かす人は、2つ目の設定ファイル `settings/2-changed.env` で起動し直します。違うのは、`DB_HOST` の1行だけです。

```
docker compose down --volumes
docker compose --env-file settings/2-changed.env up --detach --build --wait
```

ブラウザの「ネットワーク」に、さっきの記録が残っています。混ざらないように、左上の消去ボタン（丸に斜線の印）を押して、空にします。

もう一度 <http://localhost:8090/login> を開き、ログインして、一覧を開きます（起動し直したので、ログインからやり直します）。画面、`requests` の行の状態コード、同じリクエスト ID のログを見て、`notes/day4.md` の「変えたあとの記録」に書きます。

アプリに渡った設定も見ておきます。

```
docker compose exec app printenv DB_HOST
```

記録を書いたら、次の折りたたみは飛ばして、その下の「先に書く」に進みます。

<details markdown="1">
<summary>アプリを動かせないとき：この記録を読む</summary>

画面には、8件の申請一覧が出ました。アプリに渡った設定は、次のとおりです（`docker compose exec app printenv DB_HOST`）。

```text
db
```

ブラウザの「ネットワーク」と、アプリのログは、次のとおりです。

| 名前 | メソッド | 状態コード | 応答ヘッダーの X-Request-ID |
|---|---|---|---|
| login | GET | 200 | 9de0d72f |
| login | POST | 200 | 3ef22fce |
| requests | GET | 200 | 3cae17c6 |

<!-- log-check: day4 2-changed -->
```text
2026-12-05 01:32:30.630 [start] INFO instance=app event=listening address=0.0.0.0:8000 pid=1 session_store=memory request_list=postgres
2026-12-05 01:32:33.536 [access] INFO instance=app request_id=9de0d72f GET /login 200
2026-12-05 01:32:33.677 [app] INFO instance=app request_id=3ef22fce event=login_succeeded user=sato
2026-12-05 01:32:33.679 [access] INFO instance=app request_id=3ef22fce POST /login 200
2026-12-05 01:32:33.765 [app] INFO instance=app request_id=3cae17c6 event=session_lookup cookie=present result=found
2026-12-05 01:32:33.854 [access] INFO instance=app request_id=3cae17c6 GET /requests 200
```

</details>

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
変えたあとの2つの接続を、`notes/day4.md` の「2つの接続」に、図で描いてください。アプリを動かした人も、記録を読んだ人も、同じ図を描きます。

1. ブラウザ・アプリ・DB を、それぞれ箱にする
2. 接続ごとに、接続を始める側から相手へ、矢印を引く
3. 矢印のそばに、始める側が使うホスト名とポートを書く
4. 矢印の先に、届く先（どこの、何番のポートか）を書く

箱は `[ブラウザ]`、矢印は `-->` のように、文字だけで描いてかまいません。紙に描いてもかまいません。記録用紙の表は、描く前に整理したい人のためのもので、書かなくてもかまいません。

描けたら、図の下に、誰から見た接続先を変えたかを一言で書きます。
</div>

<details markdown="1">
<summary>図を描いたら開く：誰から見た接続先を変えたか</summary>

`settings/2-changed.env` の中身は、次の1行です。

```
DB_HOST=db
```

`db` は、`compose.yaml` の `services` に書いた、DB の **サービス名** です。Compose は、一緒に動かすコンテナを、同じネットワークにつなぎます。その中では、サービス名を、接続先のホスト名として使えます（`docker compose ps` の `NAME` に出る、コンテナの名前とは別です）。

{% include figure.html src="day4/db.svg" alt="ブラウザは、これまでと同じ localhost:8090 でアプリに届く。アプリは、db の 5432 番につなぎ、DB のコンテナに届く。変えたのは、アプリから見た DB の接続先だけ。" caption="図4-3　アプリから見た接続先を、db に変えた" %}

| 接続 | 始める側 | 使う名前とポート | 届く先 |
|---|---|---|---|
| 接続1 | ブラウザ（パソコン） | `localhost:8090` | アプリのコンテナの 8000 番 |
| 接続2 | アプリ（コンテナ `app`） | `db:5432` | DB のコンテナの 5432 番 |

変えたのは、**アプリから見た、DB の接続先** だけです。DB も、待ち受けるポートも、ブラウザで開く URL も、変えていません。

`db` は、この Compose のネットワークの中で通じる名前です。パソコンのブラウザで `http://db:8090` を開いても、備品申請アプリには届きません。接続先は、いつも **「誰が接続を始めるか」** と組にして書きます。

</details>

動かした人は、終わったら環境を消して、演習のフォルダに戻ります。Day 5 でも同じ 8090 番を使うので、必ず消しておきます。

```
docker compose down --volumes
cd ..
```

> Day 5 では、このアプリのコンテナを **2つ** に増やします。データは、どちらのアプリからも同じ DB を見ます。では、ログインしている人の情報は、どこにあるでしょうか。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 失敗した一覧のリクエストを、同じリクエスト ID で、ブラウザ・アクセスログ・アプリケーションログの順に指し示せる
- 例外の記録から、つなごうとしたホストとポートと、接続を始めたコードを読める
- 一覧が開くようになった記録を指して、「誰から見た接続先を変えたか」を説明できる
- 2つの接続を、箱と矢印の図に描き、それぞれに、接続を始める側・使うホスト名とポート・届く先を示した（文字だけの図でもよい。表は書かなくてよい）
</div>

## もっと知りたい人へ

<details markdown="1">
<summary>プロセス・コンテナ・仮想マシン（VM）の関係</summary>

{% include figure.html src="day4/vm.svg" alt="左は、パソコンで直接動かす場合。1つの OS の上で、アプリと DB のプロセスが動き、ネットワークの出入り口を共有する。中央は、コンテナの場合。1つの OS の中心部分を共有し、アプリのプロセスと DB のプロセスが、それぞれ区切られた中で動く。右は、仮想マシンの場合。1台の機械の上で、仮想マシンごとに別の OS が動き、その中でプロセスが動く。" caption="図4-4　プロセスを、どこで区切るか" %}

- **プロセス** は、実行中のプログラムです。どの動かし方でも、実際に処理をするのはプロセスです。
- **コンテナ** は、OS の中心部分（カーネル）を共有したまま、プロセスを、ファイルの置き場所やネットワークごと区切ります。
- **仮想マシン** は、機械1台分をソフトで用意し、その中で別の OS を動かします。

Windows や Mac の Docker Desktop は、内側で Linux を動かし、その中でコンテナを動かしています。

</details>

<details markdown="1">
<summary>Java のアプリと、コンテナのメモリの上限</summary>

コンテナには、使えるメモリの上限を決められます。Java のアプリでは、**JVM**（Java のプログラムを動かすソフト）にも、**ヒープ**（オブジェクトを置く場所）の上限があります。この2つは、別の上限です。

{% include figure.html src="day4/memory.svg" alt="外側の大きな枠が、コンテナ全体のメモリの上限。その中に、JVM のヒープがあり、ヒープには、それより小さい上限がある。ヒープのほかに、クラスの情報、スレッドごとの領域、JVM 自身が使う分などがあり、全部の合計がコンテナの上限に収まる必要がある。" caption="図4-5　ヒープの上限と、コンテナ全体の上限" %}

| 越えた上限 | 起きること（例） |
|---|---|
| ヒープの上限（`-Xmx` など） | ヒープが足りなくなると、アプリのログに `java.lang.OutOfMemoryError: Java heap space` が出る |
| コンテナ全体の上限 | OS がプロセスを強制的に止める。**アプリのログには、何も残らないことが多い**。`docker inspect` の `OOMKilled` などで確かめる |

ヒープの上限を、コンテナの上限と同じ大きさにすると、ヒープ以外の分が入らず、強制的に止められることがあります。

</details>

<details markdown="1">
<summary>JAR・WAR・Tomcat・Spring Boot は、どう動くか</summary>

Java の Web アプリでも、最後に動くのは、ポートで待ち受ける1つのプロセスです。

| 形 | 動かし方 | 待ち受けるもの |
|---|---|---|
| **WAR** を配る | 先に用意した **Tomcat**（Web アプリを動かすサーバー）に、WAR を置く | Tomcat のプロセス。1つの Tomcat に、いくつかのアプリを置くこともできる |
| **実行できる JAR** を配る（**Spring Boot** でよく使う形） | `java -jar アプリ.jar` で起動する | アプリのプロセス。JAR の中に、Tomcat などが部品として入っている |

この演習の `python start.py` は、2つ目に近い形です。アプリのプログラムの中で、待ち受ける部品（Waitress）を動かしています。

</details>

<details markdown="1">
<summary>OS に入れる部品：yum・dnf・apt</summary>

アプリの部品とは別に、OS の側にも、証明書や調べるための道具などを入れることがあります。Linux では、**パッケージ管理** のコマンドを使います。Red Hat 系の Linux では `yum`（新しい版では `dnf`）、Debian や Ubuntu では `apt` です。

Day 3 の Maven・Gradle・npm や、演習で使った `pip` は、**アプリ** が使う部品をそろえる道具です。どちらで入れたものかが分かると、足りないときに直す場所（`Dockerfile` の OS の準備か、アプリの依存の宣言か）が分かります。

</details>
