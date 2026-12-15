---
layout: default
title: "Phase0: 開発環境の準備"
---
# Phase0: 開発環境の準備

カリキュラムを始める前に、パソコンに開発用のソフトを入れます。
このページの手順を上から順に進めると、Day1〜20で使うものがすべてそろいます。所要時間の目安は2〜3時間です（ダウンロードの速さによって変わります）。

使うソフトとバージョンは [カリキュラム統一仕様](../spec) の「2. 使う技術とバージョン」に合わせています。

> **Macを使う場合**
> 教材は Windows を前提に書いています。このページには Mac の手順も書いていますが、各 Day のページでは次のように読み替えてください。
>
> | 教材の書き方（Windows） | Mac での読み替え |
> |---|---|
> | コマンドプロンプト | ターミナル |
> | パスの区切りの `\`（例：`（リポジトリ）\todo`） | `/`（例：`（リポジトリ）/todo`） |
> | A5:SQL Mk-2 | pgAdmin 4（5節「データベースを画面で操作するツールを入れる」で入れます） |
> | `startup.bat`・`shutdown.bat` などの `.bat` | `startup.sh`・`shutdown.sh` などの `.sh` |
> | Eclipse の `Ctrl` を使うショートカット（例：`Ctrl + Shift + O`、`Ctrl + 1`） | `Command`（例：`Command + Shift + O`、`Command + 1`）。ただし、入力の候補を出す `Ctrl + Space` だけは Mac でも `Ctrl + Space` のまま |
>
> 読み替えても分からないところがあれば、講師に相談してください。

> **会社のパソコンを使う場合**
> ソフトのインストールに申請が必要な会社もあります。始める前に、講師か情報システム担当の人に確認してください。

## このページで入れるもの

| ソフト | 何に使うか | 使い始めるDay |
|---|---|---|
| Eclipse（Pleiades All in One） | Javaのプログラムを書いて動かす。JDKも一緒に入る | Day1 |
| Git | 作ったプログラムを記録・共有する（[Gitによる資産管理](git) で詳しく学びます） | Day1 |
| PostgreSQL 18 | データベース | Day6 |
| A5:SQL Mk-2（Windows）／ pgAdmin 4（Mac） | データベースの中身を画面で見たり、SQLを実行したりする | Day6 |
| Maven 3.9 | 必要なライブラリを集め、プロジェクトを作る・ビルドする | Day11 |
| Apache Tomcat 11 | Webアプリを動かすサーバ | Day12 |

---

## 1. Eclipse（Pleiades All in One）を入れる

Eclipseは、プログラムを書く・実行する・デバッグするための道具（IDE：統合開発環境）です。
「Pleiades All in One」は、Eclipseを日本語化し、JDK（Javaを動かすためのソフト）などを一緒に詰め込んだものです。

1. ブラウザで「Pleiades All in One」と検索し、配布サイト（willbrains.jp）を開きます。
2. 一番新しいバージョンを選び、自分のOS（Windows／Mac）の **Java の Full Edition** をダウンロードします。
   - 「Full Edition」にはJDKが入っています。「Standard Edition」には入っていないので注意してください。
3. ダウンロードしたファイルを展開（Windowsならzipを解凍）します。
   - **Windows**：`C:\pleiades` のように、**短くて日本語や空白を含まないパス** に置いてください。デスクトップやダウンロードフォルダに置いたままにすると、パスが長すぎてエラーになることがあります。
   - 展開すると、`C:\pleiades` の中に、Pleiades のバージョンの名前のフォルダ（例：`2026-03`）ができることがあります。このページでは、`eclipse` フォルダや `java` フォルダが入っているフォルダを「**Pleiades を展開したフォルダ**」と呼びます（例：`C:\pleiades\2026-03`）。展開した場所とバージョンによって、人ごとに違います。エクスプローラーで開いて確かめてください。
   - **Mac**：ダウンロードした `.dmg` を開き、アプリケーションフォルダに入れます。
4. Eclipseを起動します（Windowsは、Pleiades を展開したフォルダの中の `eclipse\eclipse.exe`）。「ワークスペース」（Eclipse が自分の設定や作業の記録を置くフォルダ）を聞かれたら、`C:\work\workspace` のように入力して、「起動」を押します（Macは、`~` を使った書き方は使えないので、「参照」を押し、ホームフォルダの中に `work` フォルダと、その中に `workspace` フォルダを作って選びます）。
   - [Gitによる資産管理](git)で作る、提出用のリポジトリ（`C:\work\training`）の **中は指定しないでください**。ワークスペースには、Eclipse の設定のフォルダ（`.metadata`）ができるので、提出するファイルと混ざらないように、リポジトリの外にします。

**確認**：メニューの「ウィンドウ」→「設定」（Macは「Eclipse」→「設定」）→「Java」→「インストール済みのJRE」に、Java 21 があることを確認します。一覧に名前が `21` を含むもの（例：`JavaSE-21`、`java21`）があれば、それを選んで「編集」を押し、「JRE ホーム」が Pleiades を展開したフォルダの中の `java\21`（例：`C:\pleiades\2026-03\java\21`）になっていることを確かめます（名前は自由に付けられるので、名前だけでは中身が Java 21 か分かりません）。確かめたら「取消」で閉じます。

一覧に Java 21 がないとき、または「JRE ホーム」がこの PC にない場所や別のフォルダになっているときは、次の手順で追加します。

1. 「追加」を押し、「標準 VM」を選んで「次へ」を押します。
2. 「JRE ホーム」の右の「ディレクトリー」を押し、Pleiades を展開したフォルダの中の `java\21` を選びます（例：`C:\pleiades\2026-03\java\21`）。中に `bin` と `lib` のフォルダがあるフォルダです。**`bin` フォルダの中ではなく、その1つ上** を選びます。
   - Macは、2節「コマンドでJavaを使えるようにする」のMacの手順1で確かめる、21 の `Home` フォルダを選びます。
3. 「JRE 名」を、一覧のほかの名前と重ならない名前（例：`Pleiades JDK 21`）に書き換えて、「完了」を押します。自動で入る名前は、古い登録と同じだったり（同じ名前だと「完了」を押せません）、Macでは `Home` になったりするためです。
4. 一覧に戻ったら、追加した Java 21（例：`Pleiades JDK 21`）にチェックを付けて、「適用して閉じる」を押します。Day12 で Tomcat の JRE を選ぶときも、この名前を選びます。

うまく追加できないときは、講師に相談してください。

> **用語：JDKとJRE**
> JDK（Java Development Kit）は、Javaのプログラムを作るための道具一式です。JRE（Java Runtime Environment）はJavaのプログラムを動かすためのもので、JDKの中に含まれています。開発ではJDKを使います。

## 2. コマンドでJavaを使えるようにする

Day11以降は、Eclipseの外（コマンドプロンプトやターミナル）でもJavaを使います。そのために「環境変数」を設定します。

> **用語：環境変数**
> パソコン全体で使う設定値のことです。`JAVA_HOME` に「JDKがどこにあるか」を設定しておくと、MavenなどのソフトがJDKを見つけられるようになります。

**Windows**

1. Pleiades を展開したフォルダ（1節「Eclipse（Pleiades All in One）を入れる」の手順3）の中の、`java\21` フォルダを探します。例：`C:\pleiades\2026-03\java\21`（展開した場所と Pleiades のバージョンによって変わるので、エクスプローラーで `java` フォルダの中を見てください）。中に `bin` フォルダがあるフォルダです。
2. スタートメニューで「環境変数」と検索し、「システム環境変数の編集」→「環境変数」を開きます。
3. 「ユーザー環境変数」で「新規」を押し、次のように入力します。
   - 変数名：`JAVA_HOME`
   - 変数値：1で見つけたフォルダ（例：`C:\pleiades\2026-03\java\21`。`bin` フォルダの中ではなく、その1つ上）
4. 「ユーザー環境変数」の `Path` を選んで「編集」→「新規」で `%JAVA_HOME%\bin` を追加します。
5. 新しくコマンドプロンプトを開き、次のコマンドを実行します。

```
java -version
```

`openjdk version "21.…"` のように21が表示されればOKです。

**Mac**

1. ターミナルを開き、JDK 21の場所を確認します。

   ```
   /usr/libexec/java_home -V
   ```

   一覧に21がない場合は、Pleiadesに入っているJDKを使います。Finderでアプリケーションフォルダの Eclipse を右クリック →「パッケージの内容を表示」で中を開き、`java` フォルダの中にある 21 の `Home` フォルダの場所を使います（場所が分からなければ講師に確認してください）。

2. 次のコマンドで設定を追加します（`ここにパス` は1で確認した場所に置き換えます）。

```
echo 'export JAVA_HOME="ここにパス"' >> ~/.zshrc
echo 'export PATH="$JAVA_HOME/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
java -version
```

## 3. Gitを入れる

- **Windows**：「Git for Windows」で検索して公式サイトからインストーラをダウンロードし、実行します。途中の選択肢はすべて初期値のままで大丈夫です。
- **Mac**：ターミナルで `git --version` を実行します。入っていなければインストールを勧める画面が出るので、それに従います。

```
git --version
```

バージョンが表示されればOKです。初期設定は [Gitによる資産管理](git) で行います。

## 4. PostgreSQLを入れる（Day6までに）

PostgreSQLは、データを保存・検索するためのソフト（データベース）です。

**Windows**

1. 「PostgreSQL download Windows」で検索し、公式サイトから **バージョン18** のインストーラをダウンロードします。
2. インストーラを実行します。途中で次のことを聞かれます。
   - パスワード：`postgres` ユーザー（管理者）のパスワードです。**忘れないようにメモしてください。**
   - ポート番号：初期値の `5432` のままにします。
   - 「Stack Builder」を起動するか聞かれたら、チェックを外して終了します。

**Mac**

「Postgres.app」で検索して公式サイトを開き、**PostgreSQL 18 を含む版** をダウンロードします。アプリケーションフォルダに入れて起動し、「Initialize」を押すとPostgreSQLが起動します。

続けて、ターミナルで `psql` や `pg_dump`（Phase3で使うコマンド）を使えるようにします。Postgres.app を入れただけでは、ターミナルからこれらのコマンドが見つかりません（`command not found` になります）。2節「コマンドでJavaを使えるようにする」の `JAVA_HOME` と同じやり方で、コマンドのあるフォルダを `PATH` に足します。

```
echo 'export PATH="/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
psql --version
```

`psql (PostgreSQL) 18.…` と表示されればOKです。

**確認**：次のとおりに `psql`（SQLを打って実行するツール）を開きます。

- **Windows**：スタートメニューの「SQL Shell (psql)」を開きます。`Server`・`Database`・`Port`・`Username` を順に聞かれるので、何も打たずに `Enter` を押します。最後に、インストールのときに決めた `postgres` ユーザーのパスワードを打ちます（打っても画面には出ません）。
- **Mac**：Postgres.appの画面で `postgres` をダブルクリックします。

`postgres=#` と表示されたら、次のSQLを打って `Enter` を押します。

```sql
SELECT version();
```

`PostgreSQL 18.…` と表示されればOKです。

**Phase3で使うデータベースを作る**

同じ画面で続けて次のSQLを実行し、ToDoアプリ用のユーザーとデータベースを作っておきます。

```sql
CREATE USER todo WITH PASSWORD 'todo';
CREATE DATABASE todo OWNER todo ENCODING 'UTF8';
```

> 研修用なのでパスワードを簡単にしています。本番のシステムでは、このような簡単なパスワードは使いません。

## 5. データベースを画面で操作するツールを入れる（Day6までに）

SQLを書いて実行したり、テーブルの中身を一覧で見たりするためのツールです。

- **Windows**：「A5:SQL Mk-2」で検索して公式サイトからダウンロードし、展開して起動します。「データベースの追加と削除」→「追加」→「PostgreSQL（直接接続）」を選び、サーバー名 `localhost`、ポート `5432`、ユーザー `postgres`、パスワード（4で決めたもの）を入力します。
- **Mac**：A5:SQL Mk-2 はWindows専用です。代わりに「pgAdmin 4」を公式サイトから入れます。起動後、「Register」→「Server」を開き、「Connection」タブに次のとおり入力します。Postgres.app の初期設定では、**Macのログインユーザー名で、パスワードなし** で接続します（Windowsの `postgres` ユーザーとは違うので注意してください）。

| 項目 | 入力する値 |
|---|---|
| Host name/address | `localhost` |
| Port | `5432` |
| Maintenance database | `postgres` |
| Username | Macのログインユーザー名（ターミナルで `whoami` と打つと表示される名前） |
| Password | 空欄のまま |

Phase2の教材はA5:SQL Mk-2の画面で説明していますが、pgAdminでも同じSQLを実行できます。

## 6. MavenとTomcatを入れる（MavenはDay11、TomcatはDay12までに）

### Maven

Mavenは、Javaのプロジェクトを作ったり、必要なライブラリを自動でダウンロードしたりするツールです。

1. 「Apache Maven download」で検索して公式サイトを開き、**3.9系** の「Binary zip archive」（Macは「Binary tar.gz archive」）をダウンロードします。
2. 展開して、`C:\maven` などの短いパスに置きます（Macは `~/tools/maven` など）。
3. 2節「コマンドでJavaを使えるようにする」と同じやり方で、`MAVEN_HOME` に展開したフォルダを設定し、`Path` に `%MAVEN_HOME%\bin`（Macは `$MAVEN_HOME/bin`）を追加します。
   - Macでは、Homebrewを使っているなら `brew install maven` でも入れられます。
4. 新しいコマンドプロンプト／ターミナルで確認します。

```
mvn -v
```

`Apache Maven 3.9.…` と、`Java version: 21…` が表示されればOKです。

> **会社のネットワークでうまくいかない場合**
> Mavenはインターネットからライブラリをダウンロードします。会社でプロキシ（社外への通信を中継する仕組み）を使っている場合は設定が必要です。講師に確認してください。

### Tomcat

Tomcatは、作ったWebアプリを動かすサーバです。Spring 7（TERASOLUNA 5.11）を動かすには **Tomcat 11** が必要です。

1. Pleiades を展開したフォルダ（1節「Eclipse（Pleiades All in One）を入れる」の手順3）の中に、`tomcat\11` フォルダがあるかを、エクスプローラーで確かめます（例：`C:\pleiades\2026-03\tomcat\11`。展開した場所と Pleiades のバージョンによって変わります）。中に `bin` と `lib` のフォルダがあれば、それを使えます。
2. なければ、「Apache Tomcat 11 download」で検索して公式サイトから「Core」のzip（Macはtar.gz）をダウンロードし、`C:\tomcat11` などの短いパスに展開します（Pleiades のフォルダの中には置きません。Pleiades に入っている Tomcat と取り違えないようにするためです）。展開したフォルダの中に、`bin` と `lib` のフォルダがあることを確かめます（展開のしかたによっては、`C:\tomcat11\apache-tomcat-11.0.…` のように、もう1段フォルダができます。そのときは、`bin` と `lib` が入っているほうのフォルダを使います）。
3. Eclipseとつなぐ設定はDay12で行います。

---

## 確認チェックリスト

最後に、新しく開いたコマンドプロンプト（Macはターミナル）で次のコマンドを実行し、すべてバージョンが表示されることを確認してください。

| コマンド | 表示されるもの |
|---|---|
| `java -version` | `21` を含むバージョン |
| `git --version` | Gitのバージョン |
| `mvn -v` | `3.9` と `Java version: 21` |
| `psql --version` | `18` を含むバージョン |

`psql` が見つからないと言われる場合は、次のようにします。

- **Windows**：PostgreSQLのインストール先の `bin` フォルダ（例：`C:\Program Files\PostgreSQL\18\bin`）を `Path` に追加します。
- **Mac**：4節「PostgreSQLを入れる」のMacの手順の最後にある、`PATH` に Postgres.app のフォルダを足す設定をしたか確認します。設定したあとは、新しいターミナルを開き直します。

表示されないものがあれば、そのソフトを入れた節の手順をもう一度確認してください。それでも解決しないときは、**表示されたメッセージをそのままコピーして** 講師に相談してください。エラーメッセージは、問題を解決するための一番の手がかりです。

次は [Gitによる資産管理](git) に進みます。
