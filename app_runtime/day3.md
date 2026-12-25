---
layout: default
title: "Day 3: ビルドしたコードと設定は、どこへ行くか"
---
# Day 3: ビルドしたコードと設定は、どこへ行くか

備品申請アプリの画面の上の帯には、`備品申請 TEST1` のように、**環境の表示名** が出ます。検証担当の人が、どの環境を触っているかを間違えないためです。

2つ目の検証環境を作ることになりました。1つ目のフォルダをそのままコピーし、引き継ぎのメモのとおりに作業しました。

> 環境の表示名は、環境変数 `ENV_LABEL` で決まります。変えたら、アプリを起動し直してください。

**環境変数** は、プログラムを起動するときに外から渡せる、名前の付いた値です。`ENV_LABEL` を `TEST2` に変え、アプリを起動し直しました。ところが、画面を開き直しても、帯は **`TEST1` のまま** です。

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
`notes/day3.md`（ファイルがない人は、[GitHub にある同じファイル]({{ site.exercises_url }}/notes/day3.md)の中身を、自分のメモにコピーします）の「予想」に、次の2つを書いてください。

1. 帯の `TEST1` は、**いつ**、どこで読まれた値だと思うか
2. それを確かめるために、何を見るか
</div>

## この日のゴール

- 画面に出た値が、いつ読まれたものかを、実際に配られた内容を根拠に説明できる
- 設定を変えたあとに、何をやり直せばよいかを判断できる
- 公開してよい値と、サーバーの中だけで使う値を分けて、コードをレビューできる

## 1. 同じ状態を作る

帯の文字を出しているのは、ブラウザで動く JavaScript です。元のファイルは `web/src/env-label.js` で、コメントを除くと1行です。

```js
document.querySelector('#env-label').textContent = process.env.ENV_LABEL;
```

元のファイルから、ブラウザに配るファイルを作る作業を **ビルド** といいます。このアプリでは、`node web/build.mjs` を実行すると、`web/src` を読んで、`web/dist` に配るファイルを作ります。

アプリを動かせない人は、この節と2節の操作は読むだけにして、2節「配られた内容を見る」の折りたたみの記録で表を埋めます。

まだ準備をしていない人は、「[演習の準備](setup)」の3節「Node.js を入れる」を済ませます。

**(1) 1つ目の環境（TEST1）を作って、開く**

コマンドプロンプトで演習のフォルダに移動し、1行ずつ実行します。

```
.venv\Scripts\activate
set ENV_LABEL=TEST1
node web/build.mjs
python start.py
```

Mac では、1行目を `source .venv/bin/activate`、2行目を `export ENV_LABEL=TEST1` にします。

<http://localhost:8000/login> を開き、帯に `備品申請 TEST1` と出ることを確かめます。ブラウザのタブに出るページの題名も見ておきます。

**(2) 設定を TEST2 に変えて、起動し直す**

アプリを `Ctrl + C` で止め、同じコマンドプロンプトで続けます。**ビルドはしません。**

```
set ENV_LABEL=TEST2
python start.py
```

Mac では、1行目を `export ENV_LABEL=TEST2` にします。

`event=listening` の行が出たら、起動し直せています。`event=listen_failed`（待ち受けを始められなかった）と出たときは、「[演習の準備](setup)」の2節「アプリを起動してみる」の「うまくいかないとき」の手順で直します。止めた直後に出たときは、多くの場合、ブラウザのタブを閉じ、少し待ってから `python start.py` を実行し直せば起動できます。ポートを変えたときは、次の `F5` の代わりに、新しい番号の URL を開きます。このあとの再起動でも同じです。

ブラウザで、同じページを `F5`（Mac は `Command + R`）で開き直します。帯は `TEST1` のままでしょうか。題名はどうでしょうか。`notes/day3.md` の表の「起動し直したあと」に書きます。

## 2. 配られた内容を見る

画面の見た目だけでは、値がどこから来たかは分かりません。ブラウザに **実際に届いた内容** を見ます。

1. 開発者ツールの「ネットワーク」を開きます（`F12`。Mac は `Command + Option + I`。詳しくは「[記録の読み方](logs#devtools)」の5節「ブラウザの「ネットワーク」を開く」）。開いたまま、`F5`（Mac は `Command + R`）でページを開き直します。
2. `login` の行を選び、「レスポンス」（または「応答」）で、`<title>` の行を探します。これは、サーバーが返した HTML です。
3. `env-label.js` の行を選び、「レスポンス」を見ます。これは、サーバーが配った JavaScript です。
4. 元のファイル `web/src/env-label.js` と、届いた `env-label.js` を見比べ、違うところを書きます。
5. 2つの行の「ヘッダー」で `X-Request-ID` を見て、アプリを起動した画面のログから、同じ ID の `[access]` の行を探します。**いま見ている内容を配ったのは、起動し直したこのアプリだ** と確かめられます。
6. その上の `event=setting` の行を探します。起動したアプリが読んだ設定です。

<details markdown="1">
<summary>アプリを動かせないとき：この記録を読む</summary>

起動し直したあとの記録です。画面の帯は `備品申請 TEST1` のままでした。

ブラウザの「ネットワーク」

| 名前 | 状態コード | 応答ヘッダーの X-Request-ID |
|---|---|---|
| login | 200 | 43604f9d |
| env-label.js | 200 | d902670e |

アプリを起動した画面

<!-- log-check: day3 log -->
```text
2026-12-05 01:28:06.732 [start] INFO instance=local event=listening address=127.0.0.1:8000 pid=44664 session_store=memory request_list=fixed
2026-12-05 01:28:06.732 [start] INFO instance=local event=setting ENV_LABEL=TEST2
2026-12-05 01:28:08.167 [access] INFO instance=local request_id=43604f9d GET /login 200
2026-12-05 01:28:08.175 [access] INFO instance=local request_id=d902670e GET /assets/env-label.js 200
```

`login` のレスポンス（`<title>` の行）

<!-- log-check: day3 title -->
```html
<title>ログイン | 備品申請（TEST2）</title>
```

`env-label.js` のレスポンス

<!-- log-check: day3 before -->
```js
// 画面の上の帯に、環境の表示名を出す
document.querySelector('#env-label').textContent = "TEST1";
```

</details>

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
アプリを **止めずに**、`ENV_LABEL` を `TEST2` にしてビルドだけをやり直し、画面を開き直すと、帯と題名はどうなるでしょうか。理由と一緒に、`notes/day3.md` の「ビルドし直したら」に書いてください。
</div>

## 3. ビルドし直して、配り直す

アプリは動かしたまま、**コマンドプロンプトをもう1つ** 開き、演習のフォルダに移動して実行します。

```
set ENV_LABEL=TEST2
node web/build.mjs
```

Mac では、1行目を `export ENV_LABEL=TEST2` にします。環境変数は、設定したコマンドプロンプトと、そこから起動したプログラムにだけ渡るので、新しく開いたほうでも設定が要ります。

ブラウザでページを開き直し、帯・題名・届いた `env-label.js` を、表の「ビルドし直したあと」に書きます。さっきと同じように、`X-Request-ID` でアプリのログの行を探し、**同じプロセスが動き続けている**（新しい `event=listening` の行が出ていない）ことも確かめます。

<details markdown="1">
<summary>アプリを動かせないとき：この記録を読む</summary>

画面の帯は `備品申請 TEST2` になりました。

ブラウザの「ネットワーク」

| 名前 | 状態コード | 応答ヘッダーの X-Request-ID |
|---|---|---|
| login | 200 | 24f364ad |
| env-label.js | 200 | d93bb711 |

アプリを起動した画面に、起動し直したあとの記録に続けて出た行

<!-- log-check: day3 after-log -->
```text
2026-12-05 01:28:08.238 [access] INFO instance=local request_id=24f364ad GET /login 200
2026-12-05 01:28:08.242 [access] INFO instance=local request_id=d93bb711 GET /assets/env-label.js 200
```

`login` のレスポンス（`<title>` の行）

<!-- log-check: day3 after-title -->
```html
<title>ログイン | 備品申請（TEST2）</title>
```

`env-label.js` のレスポンス

<!-- log-check: day3 after -->
```js
// 画面の上の帯に、環境の表示名を出す
document.querySelector('#env-label').textContent = "TEST2";
```

</details>

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
表を埋めたら、アプリを起動し直しただけでは帯が変わらなかった理由を、`notes/day3.md` の「帯が変わらなかった理由（届いた内容を根拠に）」に書いてください。起動し直したあとと、ビルドし直したあとに **届いた `env-label.js`** を比べ、根拠にした行も書き添えます。
</div>

<details markdown="1">
<summary>理由を書いたら開く：値は、いつ読まれたか</summary>

同じ `ENV_LABEL` を、2つのプログラムが、別々の時点で読んでいました。

{% include figure.html src="day3/timing.svg" alt="上の段はビルドのとき。node web/build.mjs が ENV_LABEL を読み、値を書き込んだ env-label.js を web/dist に作る。ファイルの中の値は、次にビルドするまで変わらない。下の段はサーバーの起動のとき。python start.py が ENV_LABEL を読み、プロセスのメモリに持つ。値は、次に起動するまで変わらない。ブラウザには、帯のためのファイルと、題名の入った HTML が届く。" caption="図3-1　同じ設定を、2つの時点で読んでいた" %}

| 画面の場所 | 値を読むもの | 読む時点 | 変えたあとにやり直すこと |
|---|---|---|---|
| 題名 | サーバーのアプリ | アプリを起動したとき | アプリの再起動 |
| 帯 | ビルドのプログラム | ビルドしたとき | ビルドと、できたファイルの配り直し |

- 届いた `env-label.js` には、`process.env.ENV_LABEL` という文字はなく、**値そのもの** が入っていました。ビルドのプログラムが、そのときの値に置き換えて書き出したからです。
- 起動し直したアプリは、`TEST2` を読んでいました（`event=setting` の行と題名）。それでも帯が `TEST1` だったのは、アプリが、**前に作ったファイルをそのまま配っただけ** だからです。
- ビルドし直すと、アプリを起動し直さなくても、帯が変わりました。

冒頭では、1つ目のフォルダをコピーしたので、`TEST1` と書き込まれた `web/dist` も一緒に付いてきました。引き継ぎのメモには、「ビルドし直す」が抜けていました。

ブラウザには、サーバーの環境変数を読む方法がありません。ブラウザで動くコードの中の設定は、どこかの時点で、値として届けられたものです。**届いた内容を見れば、何が入っているかを確かめられます。**

</details>

`notes/day3.md` の「引き継ぎのメモを直す」に、メモの正しい書き方を書いてください。

## 4. レビュー：API キーをどこで使うか

申請を書く人が品名をそろえられるように、**契約先の備品カタログ** から、品名の候補を出す変更を作ることになりました。カタログを呼ぶには、会社に渡された **API キー** が要ります。API キーは、「この会社からの呼び出しだ」と相手に示す、合い言葉のような値です。

カタログは、品名のほかに **契約単価** も返します。契約単価は、申請する人には見せない約束です。

案が2つ出ました。カタログも API キーも、教材用の架空のものです。

**案A**：ブラウザから、カタログを直接呼ぶ（`web/src/suggest-a.js`）

```js
const CATALOG_URL = 'https://catalog.example/items';
const CATALOG_API_KEY = process.env.CATALOG_API_KEY;

export async function findItemNames(keyword) {
  const response = await fetch(`${CATALOG_URL}?q=${encodeURIComponent(keyword)}`, {
    headers: { 'X-Api-Key': CATALOG_API_KEY },
  });
  const items = await response.json();
  return items.map((item) => item.name);
}
```

**案B**：ブラウザは、備品申請アプリに聞く。カタログは、アプリが呼ぶ（`web/src/suggest-b.js` と、`bihin/web.py`・`bihin/catalog.py` から抜き出したもの）

```js
const response = await fetch(`/item-names?q=${encodeURIComponent(keyword)}`);
const names = await response.json();
```

```python
@app.get("/item-names")
def item_names():
    ...
    items = catalog.find_items(request.args.get("q", ""))
    return jsonify([item["name"] for item in items])
```

```python
def find_items(keyword):
    api_key = os.environ["CATALOG_API_KEY"]
    return _request_catalog(keyword, api_key)
```

案Aを書いた人は、「キーはコードに直接書かず、環境変数から読んでいるので安全です」と説明しています。

<div class="callout important" markdown="1">
<span class="box-title">先に書く</span>
`notes/day3.md` の「API キーのレビュー」に、案Aと案Bのそれぞれについて、「ブラウザ」「備品申請アプリ」「カタログ」の3つの箱を書き、箱の間を線でつないでください（紙に描いてもかまいません）。そして、**API キー**・**品名**・**契約単価** が、それぞれどの箱まで届くかを書き込みます。最後に、どちらの案にするかと、その理由を書きます。
</div>

## 5. 届いたものを確かめる

案ごとに、その案で配るファイルだけをビルドして、確かめます。契約先のカタログは架空のものなので、**案Aから実際にカタログを呼ぶことはできません**。案Aの契約単価がどこまで届くかは、コードと、「カタログは契約単価も返す」という前提から判断します。

### 5.1 案A

2つのコマンドプロンプトのうち、アプリのほうを `Ctrl + C` で止め、同じ画面で実行します。

```
set CATALOG_API_KEY=demo-catalog-key
node web/build.mjs a
python start.py
```

Mac では、1行目を `export CATALOG_API_KEY=demo-catalog-key` にします。`event=listening` の行が出たことを確かめてから、ブラウザに移ります。

<http://localhost:8000/assets/suggest-a.js> を開きます。案Aでブラウザに配られるファイルです。API キーの行を探し、`web/src/suggest-a.js` と見比べます。

### 5.2 案B

アプリは動かしたまま、もう1つのコマンドプロンプトで、案Bのファイルに作り直します。こちらには、API キーを設定しません。

```
node web/build.mjs b
```

案Bでは、画面に品名の候補が出ます。ただし、契約先のカタログにつながったわけではありません。演習のアプリでは、`bihin/catalog.py` が、カタログの代わりに **教材用のデータ** から候補を返します。このデータには、品名と契約単価の両方が入っています。

候補が出るかどうかは、案を選ぶ理由にしません。API キーと契約単価が、**どこまで届くか** で比べます。

1. <http://localhost:8000/assets/suggest-a.js> をもう一度開き、案Aのファイルが、もう配られていないこと（`404`）を確かめます。
2. <http://localhost:8000/login> を開き、`sato` / `demo` でログインしてから、<http://localhost:8000/suggest> を開きます。
3. 「ネットワーク」を開いたまま、ページを開き直し、「候補を探す」を押します。
4. `suggest-b.js` の「レスポンス」と、`item-names` の「ヘッダー」（送ったもの）・「レスポンス」（返ったもの）を見ます。API キーと契約単価が、どこかにあるかを探します。

<details markdown="1">
<summary>アプリを動かせないとき：この記録を読む</summary>

**案A**：配られた `suggest-a.js`（初めの部分）

<!-- log-check: day3 key -->
```js
// 案A：ブラウザから、契約先の備品カタログを直接呼ぶ（レビューの対象。教材用の架空の URL）
const CATALOG_URL = 'https://catalog.example/items';
const CATALOG_API_KEY = "demo-catalog-key";
```

**案B**：`suggest-a.js` は `404` になりました。配られた `suggest-b.js` の内容は、元の [`web/src/suggest-b.js`]({{ site.exercises_url }}/web/src/suggest-b.js) と同じで、値に置き換わったところはありません。

「候補を探す」を押したときに、ブラウザが送ったもの（Chrome の例。**すべてのヘッダー** を載せ、Cookie の値だけ省いています）

```text
GET /item-names?q=モニター
accept: */*
accept-encoding: gzip, deflate, br, zstd
accept-language: ja,en-US;q=0.9,en;q=0.8
connection: keep-alive
cookie: session_id=（値は省略）
host: localhost:8000
referer: http://localhost:8000/suggest
sec-fetch-dest: empty
sec-fetch-mode: cors
sec-fetch-site: same-origin
user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36
sec-ch-ua: "Chromium";v="158", "Not.A/Brand";v="24", "Google Chrome";v="158"
sec-ch-ua-mobile: ?0
sec-ch-ua-platform: "macOS"
```

返ったもの

<!-- log-check: day3 names -->
```json
["モニター（24インチ）","モニター（27インチ）","モニターアーム"]
```

</details>

<details markdown="1">
<summary>確かめたら開く：何が、どこまで届いたか</summary>

{% include figure.html src="day3/key.svg" alt="上は案A。備品申請アプリが、API キーの入ったファイルをブラウザに配る。ブラウザは、そのキーを付けてカタログを直接呼び、カタログからは品名と契約単価がブラウザに届く。下は案B。ブラウザは備品申請アプリに聞き、アプリがカタログを呼ぶ。API キーと契約単価はアプリまでで止まり、ブラウザに届くのは品名だけ。" caption="図3-2　API キーと契約単価が届く範囲" %}

- **案A** では、API キーがブラウザに届きます。コードに直接書かなくても、**ビルドのときに値に置き換わる** ので、帯の `TEST1` と同じように、配ったファイルに入ります。画面に出していなくても、開発者ツールで誰でも読めます。契約単価も、カタログの応答をブラウザが直接受け取るので、画面で品名だけに絞る前に届きます。
- **案B** では、API キーはアプリの中で読み、カタログを呼ぶときに使います。ブラウザに届くのは、アプリが選んで返した品名だけです。

「環境変数に入れたか」では、安全かどうかは決まりません。**どのプログラムが読み、その結果がどこへ届くか** で決まります。環境の表示名のように、利用者に見えてもよい値なら、ビルドのときに書き込んでもかまいません。

</details>

終わったら、アプリを `Ctrl + C` で止め、**2つのコマンドプロンプトを両方閉じます**。設定した環境変数も、一緒に消えます。

<div class="done-check" markdown="1">
<span class="box-title">完了チェック</span>

- 帯が変わらなかった理由を、届いた `env-label.js` の中身を指して説明できる
- 題名と帯で、値を読むプログラムと、読む時点の違いを言える
- 引き継ぎのメモを、次の人が間違えない形に直した
- 案Aと案Bで、API キー・品名・契約単価が届く範囲を図に書き、選んだ理由を言える
</div>

## もっと知りたい人へ

<details markdown="1">
<summary>実際の開発で使うビルドの道具</summary>

この教材の `build.mjs` は、しくみが見えるように小さくしたものです。実際の道具でも、ブラウザ向けのコードに入れてよい環境変数を、名前で区別するものがあります。たとえば Vite では `VITE_`、Next.js では `NEXT_PUBLIC_` で始まる名前の値が、ビルドのときにブラウザ向けのファイルに入ります。**この印を付けることは、「公開してよい」と決めること** です。API キーのような値には付けません。

</details>

<details markdown="1">
<summary>Maven・Gradle・npm は、何をする道具か</summary>

どれも「使う部品を書いておくと、取ってきて、決まった手順で成果物を作る」ために使われます。初めてのプロジェクトでは、次の3つを探すと、作り方が読めます。

| | Maven（Java など） | Gradle（Java など） | npm（JavaScript） |
|---|---|---|---|
| 使う部品を書くところ（依存の宣言） | `pom.xml` の `dependencies` | `build.gradle` などの `dependencies` | `package.json` の `dependencies`・`devDependencies` |
| よく使うビルドのコマンド | `mvn package` | `gradle build` | `npm run build`（中身は `package.json` の `scripts` に書く） |
| できるもの（成果物）の例 | `target` フォルダの JAR・WAR | `build/libs` フォルダの JAR・WAR | `dist` などのフォルダの JavaScript・CSS |

npm そのものは、部品の管理と、`scripts` に書いたコマンドの実行をします。ファイルを変換するのは、そこから呼ばれる道具です。

Java のサーバーのアプリでも、ビルドのときに JAR に入れた設定ファイルと、起動のときに渡す環境変数の、両方が使われることがあります。「変えたのに変わらない」ときは、今日と同じように、どちらの値が読まれているかを確かめます。

</details>
