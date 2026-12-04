---
layout: default
title: 演習の準備
---
# 演習の準備

Day 1 の前に、演習で使う Java のプロジェクトを Eclipse に取り込みます。8日分の演習は、すべてこの1つのプロジェクトに入っています。

> **Mac を使う場合**
> この教材は Windows を前提に書いています。Mac では、`C:\work` のようなパスを `~/work` に、Eclipse のショートカットの `Ctrl` を `Command` に読み替えてください（入力の候補を出す `Ctrl + Space` だけは Mac でも `Ctrl + Space` のままです）。

## 1. 必要なもの

| ソフト | バージョン | 確かめ方 |
|---|---|---|
| Eclipse（Pleiades All in One） | 2025-12 以降で、Java 21 が入っているもの | Eclipse を起動し、「ヘルプ」（Mac は「Eclipse」）→「Eclipse IDE について」でバージョンを見る |
| JDK | 21 | Pleiades に入っている JDK 21 を使う |
| Git | 2.39 以上（2節「プロジェクトを手に入れる」の方法Aで使う） | コマンドプロンプトで `git --version` |

Maven（ライブラリの取得やテストの実行をするツール）は Eclipse に組み込まれているので、別に入れる必要はありません。

- **Eclipse が入っていない、または 2025-12 より古いとき**：最新版を入れます。演習のテストは JUnit 6 を使うので、古い Eclipse では動かないことがあります。
  - **Windows**：「Pleiades All in One」で検索して配布サイト（willbrains.jp）を開き、最新版の **Java の Full Edition**（JDK も入っているもの）をダウンロードして、`C:\pleiades` のような短いパスに展開します。
  - **Mac（Apple シリコン）**：同じ配布サイトから Mac 用の Full Edition をダウンロードし、アプリケーションフォルダに入れます。初めて開くときに「開発元を検証できないため開けません」などと表示されたら、配布サイトからダウンロードしたものであることを確かめたうえで、「システム設定」→「プライバシーとセキュリティ」の下のほうにある「このまま開く」を押します。会社のパソコンで許可できないときは、講師か情報システム担当の人に相談してください。
  - **Mac（Intel）**：Pleiades の Intel 用は 2023 年版で終わっています。Eclipse の公式サイトの「Eclipse IDE for Java Developers」の最新版と、「Eclipse Temurin」の JDK 21 を入れ、Eclipse の設定の「Java」→「Installed JREs」に、入れた JDK 21 を追加してチェックを付けます。メニューは英語になります。
- **Git が入っていない、または 2.39 より古いとき**：Windows では、「Git for Windows」で検索して公式サイトからインストーラをダウンロードし、選択肢は初期値のまま入れます（入れたあとは、コマンドプロンプトを開き直します）。Mac では、ターミナルで `xcode-select --install` を実行し、出てきた画面に従います（前に入れたものが古いときは、「システム設定」の「ソフトウェアアップデート」で「Command Line Tools」を更新します）。Git を入れずに、2節「プロジェクトを手に入れる」の方法Bで始めることもできます。

## 2. プロジェクトを手に入れる

演習のプロジェクトは、GitHub の [`object_memory/exercises`]({{ site.exercises_url }}) にあります。次のどちらかの方法で、自分のパソコンに持ってきます。

### 方法A：git clone する（おすすめ）

自分の書いたコードを Git で管理できるので、こちらがおすすめです。

演習のプロジェクトは、教材サイトのリポジトリ（ほかの教材やサイトの部品も入っている）の中にあります。全部を持ってくる必要はないので、**sparse checkout**（スパースチェックアウト。リポジトリの中の、指定したフォルダだけを取り出す Git の機能）で、演習に必要なフォルダだけを取り出します。

1. コマンドプロンプトを開き、作業用のフォルダに移動します。`C:\work` がなければ、先に作ります（すでにある場合、`mkdir` は「既に存在します」と表示されますが、そのまま次に進んでかまいません）。`cd` に `/d` を付けると、コマンドプロンプトを `D:` などほかのドライブで開いていても、`C:` に切り替えて移動できます。
   ```
   mkdir C:\work
   cd /d C:\work
   ```
   Mac では、ターミナルで次を実行します（`-p` を付けると、すでにあってもエラーになりません）。
   ```
   mkdir -p ~/work
   cd ~/work
   ```
2. リポジトリを clone（自分のパソコンにコピー）します。最後の `object-memory` は、作るフォルダの名前です。
   ```
   git clone --filter=blob:none --sparse https://github.com/kj-saito-com/kj-saito-com.github.io.git object-memory
   ```
   - `--sparse`：この時点では、リポジトリの一番上にあるファイル（`README.md` など）だけを取り出し、フォルダの中身は取り出しません。
   - `--filter=blob:none`：ファイルの中身は、取り出すときに必要な分だけダウンロードします。ほかの教材のファイルまでダウンロードしないので、早く終わります。
3. 演習に必要なフォルダを取り出します。
   ```
   cd object-memory
   git sparse-checkout set object_memory/exercises
   ```
   `C:\work\object-memory\object_memory\exercises` の中に `pom.xml` があれば成功です（3節「Eclipse に取り込む」では、このフォルダを選びます）。リポジトリの一番上の `README.md` や、`object_memory` の中の教材のページ（`day1.md` など）も一緒に取り出されますが、これは sparse checkout の仕組みによるもので、そのままでかまいません。ほかの教材のフォルダは、手元にはできません（なくて正しい状態です）。
4. 自分用のブランチを作ります。演習のコードは、このブランチにコミットしていきます。
   ```
   git switch -c my-object-memory
   ```
5. このパソコンで初めて Git を使う人は、自分の名前とメールアドレスを設定します（コミットに記録されます。設定していないと、コミットが `Please tell me who you are` というエラーになります）。先に `git config user.name` と `git config user.email` を実行し、**両方とも表示されれば**、設定済みなので飛ばしてかまいません。何も表示されなかったものを、次のコマンドで設定します（名前とメールアドレスは、自分のものに置き換えます）。
   ```
   git config --global user.name "Yamada Taro"
   git config --global user.email "taro.yamada@example.com"
   ```

**1日の終わりに、コミットする**

その日の演習と記録ファイルが書けたら、コマンドプロンプトで次を実行します（Mac は、1行目を `cd ~/work/object-memory` にします）。`Day 1` は、その日の番号に変えます。

```
cd /d C:\work\object-memory
git add object_memory/exercises
git commit -m "Day 1 の演習"
```

> このブランチは、GitHub には push しません（教材のリポジトリには書き込めないので、push しても失敗します）。講師の確認は、自分のパソコンで受けます（[進め方](guide#done)）。

<div class="callout" markdown="1">
**「アルゴリズムとデータ構造」の演習で、同じリポジトリを clone 済みの人へ**：そのフォルダは使わず、上の手順で別のフォルダ（`object-memory`）に clone してください。同じフォルダでブランチを切り替えると、前の教材で書いたコードが、切り替えている間は見えなくなるためです。
</div>

### 方法B：ZIP でダウンロードする

1. ブラウザで <https://github.com/kj-saito-com/kj-saito-com.github.io> を開きます。
2. 緑色の「Code」ボタン →「Download ZIP」を押します。
3. ダウンロードした ZIP を `C:\work` に展開します。

ZIP で始めた場合は Git の履歴がないので、コミットはできません。講師の確認は、記録ファイルとテストの結果を自分のパソコンで見せて受けます（[進め方](guide#done)）。

## 3. Eclipse に取り込む

1. Eclipse のメニューで「ファイル」→「インポート」を選びます。
2. 「Maven」→「既存 Maven プロジェクト」を選び、「次へ」を押します。
3. 「ルート・ディレクトリー」の「参照」を押し、2節「プロジェクトを手に入れる」で持ってきたフォルダの中の `object_memory\exercises` を選びます。
4. `pom.xml` にチェックが付いていることを確かめて、「完了」を押します。
5. プロジェクト `object-memory-exercises` ができます。初めてのときは、JUnit などのライブラリのダウンロードで少し時間がかかります。右下の進み具合の表示が消えるまで待ちます。

> 会社でプロキシ（社外への通信を中継する仕組み）を使っている場合、ライブラリのダウンロードに設定が必要なことがあります。エラーになったら講師に確認してください。

## 4. テストを実行してみる

準備ができたことを確かめるためのテスト `SetupTest` を動かします。

1. パッケージ・エクスプローラーで、`src/test/java` の `com.example.objmem` パッケージにある `SetupTest.java` を右クリックし、「実行」→「JUnit テスト」を選びます。
2. JUnit のビューに、緑（成功）の結果が1件出れば、準備は完了です。

<div class="callout important" markdown="1">
<span class="box-title">重要</span>
**ほかのテストは、まだ動かさないでください。** 各 Day では、先に自分でコードの動きを予想します。テストの名前や失敗のメッセージを先に見ると、予想の答えが分かってしまいます。
</div>

各 Day の演習のテストは、最初は一部が赤（失敗）になります。これで正しい状態です。演習の雛形には、わざと「どこもおかしく見えないのに、おかしな動きをするコード」を入れてあり、演習で直すと緑に変わります。

## 5. プロジェクトの中身

```
exercises/
├── pom.xml                         プロジェクトの設定（Java 21、JUnit、Day 6 で使う Spring、Day 8 で使う Micrometer）
├── notes/
│   └── day1.md  …                  各 Day の記録ファイル（予想や答えを書く）
└── src/
    ├── main/java/com/example/objmem/
    │   └── day1/  …                各 Day の演習（ここに TODO がある）
    └── test/java/com/example/objmem/
        ├── SetupTest.java          準備を確かめるテスト
        └── day1/  …                各 Day のテスト（変更しない）
```

- 演習で書き換えるのは、`src/main/java` の中の `// TODO:` がある場所だけです。
- `src/test/java` のテストは変更しません。演習ごとに使うテストクラスが決まっていて、そのテストクラスがすべて緑になれば、そのコードの演習は完成です。
- `Exercise1Main` のように `Main` で終わるクラスは、動きを確かめるためのプログラムです。右クリック →「実行」→「Java アプリケーション」で実行します。
- 予想や答えは、`notes` フォルダの記録ファイル（`notes/day1.md` など）に書きます。
- その Day を終えたかどうかは、各 Day のページの末尾の「完了チェック」で判断します。
- 完成版（解答例）のプロジェクトは、GitHub の `object_memory/solutions` にあります。演習を終えるまでは見ないでください。
