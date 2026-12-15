---
layout: default
title: 演習の準備
---
# 演習の準備

使うソフトは、Day によって違います。**その Day の前に、必要なところだけ** 準備します。

| いつまでに | 準備すること | 使う Day |
|---|---|---|
| Day 1 の前 | 1節「演習のファイルを手に入れる」と2節「アプリを起動してみる」 | すべての Day |
| Day 3 の前 | 3節「Node.js を入れる」 | Day 3 |
| Day 4 の前 | 4節「コンテナを使えるようにする」 | Day 4・5 |

コマンドは、Windows では **コマンドプロンプト** で実行します（スタートメニューで `cmd` と入力すると見つかります。PowerShell では、同じように動かないものがあります）。Mac では **ターミナル** を使います。

<div class="callout" markdown="1">
<span class="box-title">準備でつまずいたとき</span>
会社のパソコンの設定などで動かせないときは、時間をかけすぎず、そのまま [Day 1](day1) に進んでください。各 Day の「アプリを動かせないとき」を開くと、同じ操作をしたときの記録を読んで進められます。記録ファイルを手に入れられないときは、GitHub の [notes フォルダ]({{ site.exercises_url }}/notes)で中身をコピーするか、自分のメモに書いてかまいません。環境は、あとから講師や情報システム担当の人と直せます。
</div>

## 1. 演習のファイルを手に入れる

### Git を使う場合（おすすめ）

`git --version` を実行して、バージョンが表示される人は、この方法を使います。教材のリポジトリから、この教材の演習のフォルダだけを取り出します。

```
mkdir C:\work
cd /d C:\work
git clone --filter=blob:none --sparse https://github.com/kj-saito-com/kj-saito-com.github.io.git app-runtime
cd app-runtime
git sparse-checkout set app_runtime/exercises
cd app_runtime\exercises
```

`mkdir` で「既に存在します」と表示されても、そのまま次に進んでかまいません。

Mac では、次のようにします。

```
mkdir -p ~/work
cd ~/work
git clone --filter=blob:none --sparse https://github.com/kj-saito-com/kj-saito-com.github.io.git app-runtime
cd app-runtime
git sparse-checkout set app_runtime/exercises
cd app_runtime/exercises
```

### Git を使わない場合

1. ブラウザで <https://github.com/kj-saito-com/kj-saito-com.github.io> を開き、緑色の「Code」ボタン →「Download ZIP」を押します。
2. ダウンロードした ZIP を `C:\work` に展開します。
3. コマンドプロンプトで、展開したフォルダの中の `app_runtime\exercises` に移動します。展開のしかたで、フォルダの場所は少し変わります。
   ```
   cd /d C:\work\kj-saito-com.github.io-main\app_runtime\exercises
   ```

Mac では、ダウンロードした ZIP をダブルクリックして展開し、ターミナルで移動します。「ダウンロード」フォルダに展開したときの例です。

```
cd ~/Downloads/kj-saito-com.github.io-main/app_runtime/exercises
```

この教材では、この `exercises` フォルダを **演習のフォルダ** と呼びます。`dir`（Mac では `ls`）を実行して、`start.py` が見えれば、正しい場所にいます。

| 中身 | 何に使うか |
|---|---|
| `start.py` と `bihin` フォルダ | 備品申請アプリ。`start.py` で起動する |
| `web` フォルダ | ブラウザに配るファイルの元と、それを作るプログラム（Day 3） |
| `notes` フォルダ | 予想や、調べたことを書く記録ファイル。メモ帳などで開いて書く |
| `day4`・`day5`・`db` フォルダ、`Dockerfile` | Day 4・5 で、コンテナで動かすときに使う |

## 2. アプリを起動してみる（Day 1 の前）

アプリは Python で書かれています。Python の書き方を知っている必要はありません。

### 2.1 Python を確かめる

```
py --version
```

Mac では `python3 --version` です。`Python 3.10` 以上なら、そのまま使えます。

入っていないときは、[Python の公式サイト](https://www.python.org/downloads/)から最新版を入れ、コマンドプロンプトを開き直して、もう一度確かめます。

### 2.2 アプリが使う部品を入れる

アプリは、**Flask**（Web アプリの土台になる部品）などを使います。演習のフォルダの中に、この教材専用の置き場所（`.venv`）を作って入れるので、パソコンのほかの Python には影響しません。

```
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Mac では、次のようにします。

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

行の先頭に `(.venv)` と出ていれば、専用の置き場所を使っている状態です。**コマンドプロンプトを開き直したときは、演習のフォルダに移動して、2行目の `activate` だけをもう一度実行します。**

> 会社のネットワークで部品を取得できないときは、プロキシ（社外への通信を中継するしくみ）の設定が必要なことがあります。講師に確認してください。

### 2.3 起動して、ページを開く

```
python start.py
```

次のような行が出たら、起動できています。この画面は、アプリを動かしている間、開いたままにします。

```text
2026-12-05 10:32:10.856 [start] INFO instance=local event=listening address=127.0.0.1:8000 pid=17920 session_store=memory request_list=fixed
```

ブラウザ（Edge か Chrome）で <http://localhost:8000/login> を開きます。`localhost` は「このパソコン自身」、`8000` は、アプリが待ち受けている番号（**ポート**）です。

備品申請のログイン画面が出て、コマンドプロンプトに次のような行が1つ増えれば、Day 1 の準備は完了です。まだログインはしなくてかまいません。

```text
2026-12-05 10:32:13.350 [access] INFO instance=local request_id=fd75bd5a GET /login 200
```

### 2.4 止める

コマンドプロンプトで `Ctrl + C` を押します（Mac も `control + C`）。`event=stopped` と出て、入力できる状態に戻れば、止まっています。

### うまくいかないとき

| 出てきたもの | すること |
|---|---|
| `event=listen_failed` | 指定したポートで、待ち受けを始められませんでした。多いのは、同じポートを、ほかのソフトか、前に起動したこのアプリが使っている場合です。まず、そのポートを使っているものを確かめます。`netstat -ano -p tcp` を実行し、「ローカル アドレス」がエラーの `address=` と同じポート（`127.0.0.1:8000` など）で、状態が `LISTENING` の行を探します。行の最後の数字が、使っているプロセスの番号（PID）です（Mac は `lsof -nP -iTCP:8000 -sTCP:LISTEN`。`8000` は、`address=` のポートに置き換えます）。前のコマンドプロンプトが残っていたら、そこで `Ctrl + C` を押します。止めた直後に出たときは、アプリの画面を開いているブラウザのタブを閉じ、少し待ってから起動し直します。ほかのソフトが使っているときは、同じ方法で使われていないことを確かめた番号（`8001` など）を、`set PORT=8001`（Mac は `export PORT=8001`）のように設定してから起動し、以後の URL の `8000` を、その番号に読み替えます。そういう行がなく、起動し直しても失敗するときは、ログの `address=` と `errno=` を控えて、講師に相談します |
| `No module named 'waitress'` | `(.venv)` が出ているかを確かめ、出ていなければ `activate` を実行します |
| ブラウザに「接続できません」と出る | アプリのコマンドプロンプトが開いたままで、`event=listening` の行が出ているかを確かめます |

## 3. Node.js を入れる（Day 3 の前）

**Node.js** は、ブラウザの外で JavaScript を動かすソフトです。Day 3 で、ブラウザに配るファイルを作るときに使います。

```
node --version
```

`v22` 以上なら、そのまま使えます。入っていないときは、[Node.js の公式サイト](https://nodejs.org/ja/download)から LTS（長く使える版）のインストーラを入れ、コマンドプロンプトを開き直します。

## 4. コンテナを使えるようにする（Day 4 の前） {#container}

**コンテナ** は、アプリを、必要な部品と一緒に、ほかから区切られた環境で動かすしくみです。Day 4・5 では、アプリとデータベースを、それぞれ別のコンテナで動かします。

### 4.1 コンテナを動かすソフト

```
docker version
docker compose version
```

両方とも、エラーにならずにバージョンが表示されることを確かめます。`docker version` では、次の2つを見ます。

- `Client` と `Server` の両方が出ている
- `Server` のほうの `OS/Arch` が、`linux/amd64` のように **`linux`** で始まっている（この教材のコンテナは、Linux 用です）

うまくいかないときは、次のようにします。

- 入っていないときは、[Docker Desktop](https://docs.docker.com/desktop/) を入れます。会社の規模によって有料の契約が必要なので、**会社で使ってよいソフトを、先に講師か情報システム担当の人に確かめてください**。別のソフト（Rancher Desktop など）でも、上の2つのコマンドが使えれば進められます。
- `Server` の `OS/Arch` が `windows` で始まるときは、Windows 用のコンテナを動かす設定になっています。画面右下の通知領域にある Docker のアイコンを右クリックし、「Switch to Linux containers...」を選びます。
- `Server` が出ず、つながらないというエラーになるときは、Docker Desktop が起動していません。スタートメニューから起動し、準備が終わるまで待ちます。

### 4.2 コンテナを、一度起動しておく

Day 5 の環境で試します。Day 4 で使うものも、一緒にそろいます。初めて起動するときは、データベースなどをダウンロードするので、数分から10分ほどかかります。先に済ませておくと、当日すぐに始められます。演習のフォルダで実行します。

```
cd day5
docker compose up --detach --build --wait
```

終わったら、ブラウザで <http://localhost:8090/login> を開きます。ログイン画面が出れば完了です。次のコマンドで止めて、演習のフォルダに戻ります。

```
docker compose down --volumes
cd ..
```

| 出てきたもの | すること |
|---|---|
| `port is already allocated` など、8090 が使われているというエラー | 8090 を使っているほかのソフトを止めます。止められないときは、`day5` フォルダの `compose.yaml` の `127.0.0.1:8090:80` を `127.0.0.1:8091:80` に直し（Day 4 では、`day4` フォルダの `compose.yaml` の `127.0.0.1:8090:8000` を `127.0.0.1:8091:8000` に直し）、以後の URL の `8090` を `8091` に読み替えます |
| ログイン画面は出るが、Day 4・5 の結果が教材と合わない | コマンドプロンプトに、前に設定した `DB_HOST`・`LIST_APP`・`SESSION_STORE` が残っていると、設定ファイルより優先されます。`set DB_HOST=`・`set LIST_APP=`・`set SESSION_STORE=`（Mac は `unset DB_HOST LIST_APP SESSION_STORE`）で消し、初期状態に戻してから起動します |
| イメージを取得できないというエラー | 会社のネットワークの制限が考えられます。出てきたエラーを講師に見せてください |
