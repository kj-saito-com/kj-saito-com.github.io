---
layout: default
title: "Day 12: TERASOLUNAの全体像とブランクプロジェクトの起動"
---
# Day 12: TERASOLUNAの<span class="nowrap-phrase">全体像と</span>ブランクプロジェクトの起動

## 学習の目的と背景

今日から、ToDoを管理するWebアプリを作り始めます。Day12〜16（1周目）で、TERASOLUNA公式の「Todoアプリ チュートリアル」と「セキュリティチュートリアル」と同じ範囲を、下の層から順に作ります。

今日は、アプリの **土台づくり** です。

1. TERASOLUNAが何で、アプリがどんな層に分かれているかを知る
2. 作るアプリの仕様を確認する
3. TERASOLUNAの **ブランクプロジェクト**（アプリの雛形）を作る
4. データベースを、ブランクプロジェクトの初期設定（H2）から PostgreSQL に切り替え、`todo` テーブルを作る
5. Tomcatで起動して、ブラウザで表示する

今日の終わりには、ブラウザに `Hello world!` と表示されます。見た目は地味ですが、Spring MVC・MyBatis・Spring Security・PostgreSQLへの接続が、すべて組み込まれたアプリが動いている状態です。

**前提**

- [開発環境の準備](../phase0/setup.md)が終わっていること（Java 21、Maven 3.9、PostgreSQL 18、Tomcat 11）。特に「Phase3で使うデータベースを作る」で、ユーザー `todo`（パスワード `todo`）とデータベース `todo` を作っていること
- Day11の内容（HTTP、MVC、DI）

---

## 1. TERASOLUNAとは

**TERASOLUNA Server Framework for Java**（以下 TERASOLUNA）は、NTTデータが公開している、Javaの業務Webアプリを作るための開発基盤です。中身は、次のような広く使われているライブラリの組み合わせです。

| ライブラリ | 役割 | このカリキュラムで使うDay |
|---|---|---|
| Spring Framework（DIコンテナ、Spring MVC） | 部品の組み立て、画面の受付（Controller） | 全体 |
| MyBatis | SQLを実行して、結果をJavaのオブジェクトにする | 13〜 |
| Spring Security | ログイン、ログアウト、CSRF対策 | 16〜 |
| Hibernate Validator（Bean Validation） | 入力チェック | 15〜 |
| MapStruct | オブジェクトの値の詰め替え | 15〜 |
| TERASOLUNA共通ライブラリ | 業務エラーの例外、メッセージ表示、ページ切り替えの部品など | 14〜 |

TERASOLUNAには、「何をどのライブラリでどう書くか」をまとめた **開発ガイドライン** があります。ライブラリの使い方がプロジェクトごと・人ごとにばらばらにならないよう、書き方をそろえるためのものです。このカリキュラムで使うのは **TERASOLUNA 5.11.0**（Spring 7、Java 21、Tomcat 11）です。

> 公式サイトは「TERASOLUNA Server Framework for Java」で検索すると見つかります。開発ガイドラインの中に、このカリキュラムのもとにしている「Todoアプリケーションのチュートリアル」と「セキュリティチュートリアル」があります。

## 2. アプリの層（レイヤ）

TERASOLUNAでは、アプリを次の3つの **層** に分けて作ります。

{% include figure.html src="phase3/layers.svg" alt="ブラウザから HTTP でアプリケーション層（app）へ、ドメイン層（domain）、インフラストラクチャ層と進み、SQL で PostgreSQL につながる。アプリケーション層は画面との受け渡しで、Controller、Form、JSP。例は TodoController、todo/list.jsp。ドメイン層は業務のデータとルールで、Model（データ）、Service（業務処理）、Repository（データの出し入れの約束）。例は Todo、TodoService、TodoRepository（インタフェース）。インフラストラクチャ層はデータベースとのやり取りで、MyBatis（Repository の SQL）。例は TodoRepository.xml。" caption="アプリの3つの層" %}

- 上の層は下の層を使いますが、**下の層は上の層を知りません**。例えば、Serviceは「画面がJSPかどうか」を知りませんし、知ってはいけません。
- これは、Day11で学んだMVCを、さらに細かく分けたものです。Controller と JSP がMVCの C と V、ドメイン層が M に当たります。

**このアプリのパッケージ**（ベースパッケージは `com.example.todo`）

| パッケージ | 層 | 入れるもの | 作るDay |
|---|---|---|---|
| `com.example.todo.app.todo` | アプリケーション層 | `TodoController`、`TodoForm` など | 15 |
| `com.example.todo.domain.model` | ドメイン層 | `Todo`、`Account` | 13、16 |
| `com.example.todo.domain.repository.todo` | ドメイン層 | `TodoRepository` | 13 |
| `com.example.todo.domain.service.todo` | ドメイン層 | `TodoService`、`TodoServiceImpl` | 14 |
| `com.example.todo.config` | ― | 設定クラス（ブランクプロジェクトにあるもの） | 12で一部変更 |

SQLを書くMyBatisのXMLは、`src/main/resources` の下の、Repositoryと同じパッケージ構成の場所に置きます（Day13）。

## 3. 作るアプリ

1周目（Day12〜16）で作るのは、次の機能です。全体の仕様は [カリキュラム統一仕様](../spec.md) にまとめてあります。

| 機能 | 内容 | 作るDay |
|---|---|---|
| ToDo一覧 | ToDoを作成日時の新しい順に表示する | 15 |
| ToDo作成 | タイトル（1〜30文字）を入力して作る。未完了のToDoは5件まで（業務ルール B01） | 15 |
| ToDo完了 | ToDoを完了にする。完了済みのものは完了にできない（B02） | 15 |
| ToDo削除 | ToDoを削除する | 15 |
| ログイン・ログアウト | ユーザー名とパスワードでログインする | 16 |
| アカウント情報 | ログイン中のアカウントの情報を表示する | 16 |

2周目（Day17〜19）で、「自分のToDoだけを扱う」「更新」「検索とページ切り替え」「作成日の相関チェック」などを足していきます。

**`todo` テーブル**（今日作る。Todoチュートリアルと同じ4列）

| 列 | 型 | 制約 | 意味 |
|---|---|---|---|
| `todo_id` | `VARCHAR(36)` | 主キー | ToDoのID。UUID（36文字のランダムな文字列）を入れる |
| `todo_title` | `VARCHAR(30)` | NOT NULL | タイトル |
| `finished` | `BOOLEAN` | NOT NULL | 完了しているか |
| `created_at` | `TIMESTAMP` | NOT NULL | 作成日時 |

## 4. ブランクプロジェクトとは

**ブランクプロジェクト** は、TERASOLUNAが用意している、アプリの雛形です。設定ファイル（DIコンテナ、Spring MVC、Spring Security、MyBatis、ログ、エラー画面など）がひととおり入っていて、`Hello world!` を表示する画面が1つだけあります。業務の部分は空っぽです。

Mavenの **アーキタイプ**（プロジェクトの雛形を作る機能）を使って作ります。このカリキュラムでは、セキュリティチュートリアルと同じ `terasoluna-gfw-web-blank-jsp-mybatis3-archetype`（JSPとMyBatis3を使う構成）を使います。

ブランクプロジェクトは、初期設定では **H2** という「メモリ上で動き、アプリを止めると消えるデータベース」を使います。手軽に試せる反面、データが残らないので、今日 PostgreSQL に切り替えます。

---

## 実践課題（演習）

今日の演習は、順番に進める **手順** です。1つずつ確認しながら進めてください。

始める前に、[Gitによる資産管理](../phase0/git.md)の8.1「毎日の提出の流れ」で、提出用のリポジトリに今日の作業用のブランチ（`day12`）を作っておきます。

> **アプリは、提出用のリポジトリの中に作ります。** このページでは、Phase0 で clone した提出用のリポジトリのフォルダを `（リポジトリ）` と書きます（例：`C:\work\training`）。リポジトリの外にアプリを作ると、Git の管理の外になり、プッシュしても提出されません。Day13 以降も、ずっとこの中の `todo` フォルダで作業します。

### 演習1: ブランクプロジェクトを作る（難易度：基本）

#### 課題

1. コマンドプロンプト（Macはターミナル）で、提出用のリポジトリのフォルダ（一番上）に移動し、`day12` ブランチにいることを確かめます。

   ```
   cd （リポジトリ）
   git branch
   ```

   `git branch` の結果で、`day12` の前に `*` が付いていれば OK です。リポジトリのフォルダのパスに、日本語や空白が含まれていないことも確認してください（含まれているとビルドに失敗することがあります）。

2. 次のコマンドを実行します。**1行で** 入力してください（ここでは見やすいように折り返して書いています）。

   ```
   mvn archetype:generate -B
    -DarchetypeGroupId=org.terasoluna.gfw.blank
    -DarchetypeArtifactId=terasoluna-gfw-web-blank-jsp-mybatis3-archetype
    -DarchetypeVersion=5.11.0.RELEASE
    -DgroupId=com.example.todo
    -DartifactId=todo
    -Dversion=1.0.0-SNAPSHOT
   ```

   | 指定 | 意味 |
   |---|---|
   | `-B` | 質問せずに進める |
   | `-DarchetypeGroupId` 〜 `-DarchetypeVersion` | どの雛形を使うか（TERASOLUNA 5.11.0 の、JSP・MyBatis3 のブランクプロジェクト） |
   | `-DgroupId=com.example.todo` | パッケージ名のもとになる名前。Javaのクラスは `com.example.todo` の下に作られる |
   | `-DartifactId=todo` | プロジェクトの名前。フォルダ名と、アプリのURL（`/todo`）になる |

   `BUILD SUCCESS` と表示され、リポジトリの中に `todo` フォルダ（`（リポジトリ）\todo`）ができれば成功です。

3. インポートの前に、Eclipse の「注釈処理」の設定を変えます。メニューの「ウィンドウ」→「設定」（Macは「Eclipse」→「設定」）を開き、左の一覧で「Maven」→「注釈処理」を選びます。「注釈処理モードの選択」で「JDT APT を自動的に構成する (ビルドは高速だが Maven ビルドと結果が異なる可能性あり)」を選び、「適用して閉じる」を押します。
   - Day15 で使う MapStruct（値の詰め替えのクラスを作るライブラリ）は、コンパイルのときに Java のクラスを自動で作ります。このしくみを「注釈処理」と呼びます。Eclipse の初期設定は「pom.xml から注釈処理を自動的に構成/実行しない」で、このままだと Eclipse でビルドしたときにそのクラスが作られず、Day15 でアプリが起動しなくなります。
   - この設定は、これからインポートするプロジェクトに効きます。設定を変えると、インポートしたプロジェクトのフォルダに `.factorypath`（注釈処理に使うライブラリの一覧）ができます。このファイルはコミットしません（演習5の最後の「作業の保存」で、`.gitignore` に書かれていることを確かめます）。

4. Eclipseのメニューで「ファイル」→「インポート」→「Maven」→「既存 Maven プロジェクト」を選び、ルート・ディレクトリーに、いま作った `（リポジトリ）\todo` を指定して「完了」を押します。初回はライブラリのダウンロードに数分かかります。右下の進み具合の表示が消えるまで待ちます。

5. プロジェクト・エクスプローラーで中身を開き、次のファイルがどこにあるか確認してください。

| ファイル | 役割 |
|---|---|
| `pom.xml` | 使うライブラリとJavaのバージョン |
| `src/main/java/com/example/todo/app/welcome/HelloController.java` | `/` にアクセスされたときの Controller |
| `src/main/webapp/WEB-INF/views/welcome/home.jsp` | `Hello world!` を表示する画面 |
| `src/main/java/com/example/todo/config/app/` の下のクラス | DIコンテナの設定（データベース、MyBatis、ドメイン層） |
| `src/main/java/com/example/todo/config/web/` の下のクラス | Spring MVC と Spring Security の設定 |
| `src/main/resources/META-INF/spring/todo-infra.properties` | データベースの接続先 |
| `src/main/resources/database/` の下の `H2-schema.sql`、`H2-dataload.sql` | H2 用のテーブル作成・データ投入のSQL |
| `src/main/webapp/WEB-INF/web.xml` | Tomcat がアプリを起動するときの設定 |

> **アーキタイプのダウンロードに失敗する場合**：会社のネットワークでプロキシ（社外への通信を中継する仕組み）を使っていると、Mavenがインターネットにつながらないことがあります。講師に確認してください。

### 演習2: PostgreSQL につなぐ（難易度：基本）

#### 課題

次の4か所を変更します。

**① `pom.xml`：Javaのバージョンと、データベースのドライバ**

1. いちばん下の方にある `<java-version>17</java-version>` を `21` に変えます。
2. `<!-- == Begin Database == -->` の下で、コメントになっている PostgreSQL の `<dependency>` のコメントを外します（`<!--` と `-->` を消す）。

   ```xml
   <!-- == Begin Database == -->
   <!--        <dependency> -->
   <!--            <groupId>org.postgresql</groupId> -->
   <!--            <artifactId>postgresql</artifactId> -->
   <!--            <version>${postgresql.version}</version> -->
   <!--            <scope>runtime</scope> -->
   <!--        </dependency> -->
   ```

3. `terasoluna-gfw-mybatis3-dependencies` のすぐ下にある、H2（`com.h2database`）の `<dependency>` を消します。
   - `pom.xml` には `com.h2database` が2か所あります。もう1つは `REMOVE THIS LINE IF YOU USE JPA` で囲まれたコメントの中にあるので、そちらはそのままで構いません。

4. `pom.xml` を保存したら、プロジェクトを右クリック →「Maven」→「プロジェクトの更新」を実行します。Eclipseがライブラリの変更を読み込みます。

> **用語解説：JDBCドライバ**
> Javaからデータベースにつなぐための部品です。データベースの種類ごとに別のドライバがあり、PostgreSQLには PostgreSQL 用のドライバ（`org.postgresql:postgresql`）を使います。`<scope>runtime</scope>` は「コンパイルには使わず、動かすときだけ使う」という意味です。

**② `todo-infra.properties`：接続先**

`src/main/resources/META-INF/spring/todo-infra.properties` の、先頭の5行を変えます。

```properties
# TODO: database を POSTGRESQL に変える
database=H2
# TODO: 接続先の URL を jdbc:postgresql://localhost:5432/todo に変える
#       （localhost の 5432 番ポートで動いている PostgreSQL の、todo データベース）
database.url=jdbc:h2:mem:todo;DB_CLOSE_DELAY=-1
# TODO: ユーザー名とパスワードを、環境構築で作った todo / todo に変える
database.username=sa
database.password=
# TODO: ドライバのクラスを org.postgresql.Driver に変える
database.driverClassName=org.h2.Driver
```

6行目から下（`cp.maxActive` など）は、そのままにします。

**③ `TodoEnvConfig.java`：起動時にテーブルを作り直す設定を消す**

`src/main/java/com/example/todo/config/app/TodoEnvConfig.java` には、アプリの起動時に `H2-schema.sql` と `H2-dataload.sql` を実行する `dataSourceInitializer` という Bean があります。PostgreSQL では、テーブルは自分で作り、アプリを起動し直してもデータが残るようにしたいので、これを消します。

```java
    // TODO: このフィールドを消す（dataSourceInitializer でしか使っていない）
    /**
     * Property databaseName.
     */
    @Value("${database}")
    private String database;
```

```java
    // TODO: このメソッドを丸ごと消す
    /**
     * Configuration to set up database during initialization.
     * @param dataSource DataSource to be initialized
     * @return Bean of configured {@link DataSourceInitializer}
     */
    @Bean
    public DataSourceInitializer dataSourceInitializer(DataSource dataSource) {
        ...
    }
```

消したあと、使われなくなった import（`ClassPathResource`、`DataSourceInitializer`、`ResourceDatabasePopulator`）に黄色い警告が出ます。`Ctrl + Shift + O` で、使っていない import を消せます。

**④ 使わなくなったファイルを消す**

- `src/main/resources/database/H2-schema.sql`
- `src/main/resources/database/H2-dataload.sql`
- `src/main/resources/com/example/todo/domain/repository/sample/SampleRepository.xml`（MyBatis のXMLの書き方の見本。中身はすべてコメントです。Day13で自分で `TodoRepository.xml` を作るので消します。`sample` フォルダごと消して構いません）

#### 実装ヒント

1. `todo-infra.properties` の値の前後に、空白を入れないようにします。`database.password=todo ` のように後ろに空白があると、パスワードが違うと言われます。
2. 変更が終わったら、プロジェクトを右クリック →「実行」→「Maven install」（またはコマンドプロンプトで `（リポジトリ）\todo` フォルダに移動して `mvn package`）を実行し、`BUILD SUCCESS` になることを確認します。この時点ではテストが1つもないので、すぐ終わります。

### 演習3: `todo` テーブルを作る（難易度：基本）

#### 課題

1. `src/main/resources/database/` に `schema.sql` というファイルを作り、`todo` テーブルを作るSQLを書きます。

   ```sql
   -- Day12：Todoチュートリアルと同じ todo テーブル。何度実行しても同じ状態になる
   -- TODO: todo テーブルがあれば消す（DROP TABLE IF EXISTS）

   -- TODO: 「3. 作るアプリ」の表のとおりに todo テーブルを作る
   --       （列名・型・制約を表と同じにする。主キーは todo_id）
   ```

2. `todo` ユーザーで `todo` データベースにつなぎ、`schema.sql` を実行します。次のどちらかの方法で行います。

   - **A5:SQL Mk-2・pgAdmin を使う場合**：Day6と同じ手順で、ユーザー `todo`（パスワード `todo`）、データベース `todo` の接続を登録し、`schema.sql` の中身を貼り付けて実行します。
   - **psql を使う場合**：コマンドプロンプトで `（リポジトリ）\todo` フォルダに移動して、次を実行します。パスワードを聞かれたら `todo` と入力します。

     ```
     psql -h localhost -U todo -d todo -f src/main/resources/database/schema.sql
     ```

3. 次のSQLで、テーブルができたことを確かめます。

   ```sql
   SELECT column_name, data_type, character_maximum_length, is_nullable
   FROM information_schema.columns
   WHERE table_name = 'todo'
   ORDER BY ordinal_position;
   ```

   次の4行が出れば成功です。`character_maximum_length` は、`VARCHAR(30)` の `30` のような、文字数の上限です。違うところがあれば、`schema.sql` を直して、もう一度実行します。

   | column_name | data_type | character_maximum_length | is_nullable |
   |---|---|---|---|
   | `todo_id` | `character varying` | 36 | `NO` |
   | `todo_title` | `character varying` | 30 | `NO` |
   | `finished` | `boolean` | （空） | `NO` |
   | `created_at` | `timestamp without time zone` | （空） | `NO` |

4. 次のSQLで、主キーを確かめます。`todo_id` の1行だけが出れば成功です。1行も出ないときは、`PRIMARY KEY` を書き忘れています。

   ```sql
   SELECT k.column_name
   FROM information_schema.table_constraints t
   JOIN information_schema.key_column_usage k
     ON k.constraint_schema = t.constraint_schema
    AND k.constraint_name = t.constraint_name
   WHERE t.table_name = 'todo'
     AND t.constraint_type = 'PRIMARY KEY';
   ```

#### 実装ヒント

1. **必ず `todo` ユーザーで作ります。** 管理者ユーザー（`postgres` など）で作ると、テーブルの持ち主が管理者になり、アプリ（`todo` ユーザーでつなぐ）から使えなくなることがあります。
2. `schema.sql` をプロジェクトの中に置くのは、「どんなテーブルを使うアプリか」をソースコードと一緒にGitで管理するためです。テーブルを作り直したくなったら、いつでもこのファイルを実行すれば同じ状態に戻ります（**中のデータは消えます**）。

### 演習4: Tomcat で起動する（難易度：基本）

#### 課題

Eclipse の中で Tomcat を動かし、アプリを起動します。

1. メニューの「ウィンドウ」→「ビューの表示」→「サーバー」で、「サーバー」ビューを開きます。
2. 「サーバー」ビューの何もないところで右クリック →「新規」→「サーバー」を選びます。
3. 「Apache」→「Tomcat v11.0 サーバー」を選びます。
   - 「サーバー・ランタイム環境」を選ぶ欄に、自分で作った覚えのないランタイム（Pleiades に初めから登録されているもの）が入っているときは、それを使わずに、右の「追加」を押します。Pleiades に初めから登録されているものは、この PC にない場所や、Java 25 を指していることがあるためです。
   - 演習をやり直すときなどで、前に自分で作ったランタイムがあるときは、それを選んで、手順4に進みます（同じものをもう1つ作らなくてかまいません）。
   - 欄がないときは、そのまま「次へ」を押します。
   - Tomcat のインストール・ディレクトリーを聞かれたら、「参照」を押して、[開発環境の準備](../phase0/setup.md)の6節「MavenとTomcatを入れる」で確かめた Tomcat 11 のフォルダを選びます。Pleiades に入っているものなら、Pleiades を展開したフォルダの中の `tomcat\11` です（例：`C:\pleiades\2026-03\tomcat\11`。展開した場所と Pleiades のバージョンによって、人ごとに違います）。
   - 選ぶのは、**中に `bin` と `lib` のフォルダがあるフォルダ** です。`bin` フォルダや、その中の jar ファイル（`bootstrap.jar` など）は指定しません。
   - JRE は Java 21 を選びます（[開発環境の準備](../phase0/setup.md)で追加したときは、そのとき付けた名前。例：`Pleiades JDK 21`）。一覧に Java 21 が出ないときは、[開発環境の準備](../phase0/setup.md)の1節「Eclipse（Pleiades All in One）を入れる」にある「一覧に Java 21 がないとき」の手順で追加してから、選び直します。
   - 「追加」から開いたときは、ここで「完了」を押すと、サーバーを作る画面に戻ります。「サーバー・ランタイム環境」の欄に、いま追加したランタイムが選ばれていることを確かめます。
   - 「サーバー」ビューに、Pleiades に初めから登録されているサーバー（例：`Tomcat11 (Java25)`）があっても、この演習では、ここで新しく作ったサーバーを使います。初めからあるサーバーを使うときは、「ウィンドウ」→「設定」→「サーバー」→「ランタイム環境」でそのサーバーのランタイムを選んで「編集」を押し、インストール・ディレクトリーがこの PC にある Tomcat 11 のフォルダか、JRE が Java 21 かを確かめてください。
4. サーバーを作る画面で「次へ」を押し、「使用可能」の一覧から `todo` を選んで「追加」を押し、「構成済み」に移して「完了」を押します。
5. 「サーバー」ビューで、作ったサーバーを右クリック →「開始」を押します。コンソールにログが流れ、次のどちらかが表示されたら起動完了です（ログが英語で出るか日本語で出るかは、環境によって違います）。
   - 英語のとき：`Server startup in [6415] milliseconds`
   - 日本語のとき：`サーバーの起動 [6415] ミリ秒`

   数字（起動にかかった時間）は、毎回変わります。起動の途中で、赤い文字や「警告」で、次のようなログが出ることがありますが、**Day12 の時点では問題ありません**。そのまま進めてください。
   - `[…\wtpwebapps\todo\META-INF\MANIFEST.MF]からマニフェストを読み込めませんでした。`：Eclipse から起動したときに出ることがあるもので、アプリの動きには関係しません。
   - `No MyBatis mapper was found in '[com.example.todo.domain.repository]' package.`：データベースを読み書きする部品（Repository）を、まだ作っていないために出ます。Day13 以降で作ると、出なくなります。
   - `You are asking Spring Security to ignore PathPattern [/resources/**]. …`：ブランクプロジェクトの初期設定のままで出るものです。
6. ブラウザで `http://localhost:8080/todo/` を開きます。

`Hello world!` と、サーバーの時刻が表示されれば成功です。

> **データベースの設定を間違えていても、今日は画面が表示されます。** ブランクプロジェクトは、起動のときにはまだデータベースに接続しないためです。接続先・ユーザー名・パスワードが正しいかは、Day13 で Repository のテストを動かすときに分かります。そのときに接続のエラーが出たら、今日の演習2の `todo-infra.properties` を見直してください。

#### Eclipse でうまく起動できないとき：war ファイルを Tomcat に置く

Eclipse のサーバー設定がうまくいかない場合は、次の方法でも起動できます。

1. コマンドプロンプトで `（リポジトリ）\todo` フォルダに移動して `mvn package` を実行します。`target/todo.war` ができます（**war ファイル**：Webアプリを1つにまとめたファイル）。
2. `todo.war` を、Tomcat のフォルダの中の `webapps` フォルダにコピーします。
3. Tomcat のフォルダの中の `bin` フォルダで、`startup.bat`（Macは `startup.sh`）を実行します。環境変数 `JAVA_HOME` に Java 21 のフォルダが設定されている必要があります（[開発環境の準備](../phase0/setup.md)の2節「コマンドでJavaを使えるようにする」）。
4. ブラウザで `http://localhost:8080/todo/` を開きます。止めるときは `shutdown.bat`（`shutdown.sh`）を実行します。

war ファイルで動かしているときは、Eclipse のコンソールには何も出ません。起動のログやエラー（この教材で「コンソール」と書いているもの）は、次の場所に出ます。

| OS | コンソールへの出力が出る場所 |
|---|---|
| Windows（`startup.bat`） | `startup.bat` を実行したときに開いた、Tomcat の画面 |
| Mac（`startup.sh`） | Tomcat のフォルダの中の `logs/catalina.out`（ターミナルには、使っているフォルダと `Tomcat started.` の数行しか出ません。テキストエディットなどで開きます） |

#### 実装ヒント

1. URL の `/todo` は、プロジェクトの名前（`artifactId`）から付いた **コンテキストパス** です。1つの Tomcat で複数のアプリを動かすとき、どのアプリかを区別するためのものです。
2. コンソールに赤い文字で `Exception` が出て起動しない場合は、いちばん上の例外ではなく、**いちばん下の `Caused by:`** を読みます。本当の原因はたいていそこに書かれています。よくある原因は解答ページにまとめています。
3. ポート 8080 をほかのソフトが使っていると、`Address already in use` などと表示されて起動しません。前に起動した Tomcat が残っていないか確認します。
4. `メイン・クラスorg.apache.catalina.startup.Bootstrapを検出およびロードできませんでした` と出る、または「起動に失敗しました」とだけ出てコンソールに何も出ないときは、Tomcat の場所の指定か、Eclipse の起動の設定が原因です。調べ方と直し方は、解答ページの「よくあるトラブル」と、その下の「Bootstrap を検出およびロードできないとき」にあります。

### 演習5: 動きを確かめる（難易度：応用）

#### 課題

起動したアプリで、次のことを確かめてください。

1. ブラウザの開発者ツール（Day11 演習1）で、`http://localhost:8080/todo/` を開いたときのリクエストのメソッド・ステータスコード・`Content-Type` を確認します。
2. `HelloController.java` を開いて読み、Day11 の「2.3 Spring MVCの流れ」の図のどこに当たるか、次の3つを答えてください。
   - どの URL のリクエストを受け付けているか（どのアノテーションで分かるか）
   - 画面に渡しているデータは何か（どのメソッドで渡しているか）
   - どの JSP を表示しているか（何を返しているか）
3. `home.jsp` を開き、`${serverTime}` の部分が何を表示しているか確認します。
4. 存在しない URL（`http://localhost:8080/todo/abc`）を開くと、何が表示されますか。ステータスコードはいくつですか。

#### 作業の保存

ここまでできたら、Git で今日の作業をコミットし、プッシュします（[Gitによる資産管理](../phase0/git.md)の8.1「毎日の提出の流れ」）。

1. `todo` フォルダの中の `target` フォルダ（ビルドで作られるファイル）や、`log` フォルダの中のログファイルはコミットしません。リポジトリの一番上の `.gitignore`（[Gitによる資産管理](../phase0/git.md)の7節「チームでの流れ」で作ったもの）に、`target/` と `*.log` が書かれていることを確認します。Eclipse が作る `.project`・`.classpath`・`.settings/`・`.factorypath` も、同じ `.gitignore` で除外されます。`.factorypath` が書かれていなければ（Phase0 の教材に、まだこの行がなかったときに作った人）、`.project` の行の下に `.factorypath` の1行を足して保存し、`.gitignore` の変更も一緒にコミットします。
2. リポジトリの一番上で `git status --untracked-files=all` を実行し、`todo/` の下のファイル（`todo/pom.xml`、`todo/src/...`）が1つずつ表示され、`target` の下のファイル・ログファイル・`.factorypath` が表示されないことを確認します（`--untracked-files=all` を付けないと、まだ一度も追加していないフォルダは `todo/` とまとめて1行で表示され、中のファイルを1つずつ確認できません）。
3. `git add todo` でアプリのファイルを追加し（`.gitignore` に1行足したときは `git add .gitignore` も）、コミットして、`day12` をプッシュします。

> **パスワード入りの `todo-infra.properties` をコミットしてよいの？**
> [Gitによる資産管理](../phase0/git.md)の6節「コミットしてはいけないもの」では「パスワードはコミットしない」と学びました。この研修では例外として、`todo-infra.properties`（パスワード `todo`）をそのままコミットします。このパスワードは、自分のパソコンの中だけで動く、研修用のデータベースのためのもので、知られても困らないからです。
> 業務のシステムでは、本物のデータベースのパスワードをファイルに書いてコミットしてはいけません。サーバーの環境変数や、パスワードを管理する仕組みから読み込むようにして、Git にはパスワードの入っていない設定ファイルだけを入れます。

---

## 解説と補足

### 今日変更したところのまとめ

| ファイル | 変更 | 理由 |
|---|---|---|
| `pom.xml` | Java 21、PostgreSQL のドライバを追加、H2 を削除 | Java 21 で動かし、PostgreSQL につなぐため |
| `todo-infra.properties` | 接続先を PostgreSQL に | 同上 |
| `TodoEnvConfig.java` | `dataSourceInitializer` を削除 | 起動のたびにテーブルが作り直されて、データが消えないようにするため |
| `H2-*.sql`、`SampleRepository.xml` | 削除 | 使わないため |
| `database/schema.sql` | 追加 | `todo` テーブルの定義を、ソースコードと一緒に管理するため |

### 公式チュートリアルとの違い

公式の Todoアプリ チュートリアルは、H2 を使い、アプリの起動時にテーブルを作ります。このカリキュラムでは、業務と同じ形で学ぶため PostgreSQL を使い、テーブルは自分で SQL を実行して作ります。そのほかの違いは [カリキュラム統一仕様](../spec.md) の「4. 公式チュートリアルとの関係」にまとめています。
