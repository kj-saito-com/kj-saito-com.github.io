---
layout: default
title: "Day 12: TERASOLUNAの全体像とブランクプロジェクトの起動 - 解答例"
---
# Day 12: TERASOLUNAの全体像とブランクプロジェクトの起動 - 解答例

このページのコードは、1周目の完成版 [`reference-app/round1`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/round1) から取っています。

## 演習1: ブランクプロジェクトを作る

`mvn archetype:generate` が成功すると、次のような構成の `todo` フォルダができます（主なものだけ）。

```
todo
├── pom.xml
└── src
    ├── main
    │   ├── java/com/example/todo
    │   │   ├── app/welcome/HelloController.java       ← 「/」の Controller
    │   │   ├── config/app/                             ← DIコンテナの設定（データベース、MyBatis など）
    │   │   ├── config/web/                             ← Spring MVC、Spring Security の設定
    │   │   └── domain/model, repository, service       ← 空（Day13 から作る）
    │   ├── resources
    │   │   ├── META-INF/spring/todo-infra.properties   ← データベースの接続先
    │   │   ├── database/H2-schema.sql, H2-dataload.sql
    │   │   └── i18n/application-messages.properties    ← メッセージ（Day17 で使う）
    │   └── webapp/WEB-INF
    │       ├── views/welcome/home.jsp                  ← 「Hello world!」の画面
    │       ├── views/common/                           ← エラー画面、共通の設定
    │       └── web.xml
    └── test/java                                       ← テスト（生成した直後はない。Day13 で作る）
```

## 演習2: PostgreSQL につなぐ

### ① `pom.xml`

`<java-version>` を 21 にします。

```xml
        <java-version>21</java-version>
```

データベースの部分は次のようになります（PostgreSQL のコメントを外した）。

```xml
        <!-- == Begin Database == -->
        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <version>${postgresql.version}</version>
            <scope>runtime</scope>
        </dependency>
```

`terasoluna-gfw-mybatis3-dependencies` の下にあった H2 の `<dependency>` は消しています。

### ② `todo-infra.properties`

```properties
database=POSTGRESQL
database.url=jdbc:postgresql://localhost:5432/todo
database.username=todo
database.password=todo
database.driverClassName=org.postgresql.Driver
# connection pool
cp.maxActive=96
cp.maxIdle=16
cp.minIdle=0
cp.maxWait=60000
```

### ③ `TodoEnvConfig.java`

`database` フィールドと `dataSourceInitializer` メソッド、使わなくなった import を消したあとのファイル全体です。

```java
package com.example.todo.config.app;

import java.time.Duration;
import javax.sql.DataSource;
import org.apache.commons.dbcp2.BasicDataSource;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
/* REMOVE THIS LINE IF YOU USE JPA
import org.springframework.orm.jpa.JpaTransactionManager;
REMOVE THIS LINE IF YOU USE JPA */
import org.springframework.transaction.TransactionManager;
import org.terasoluna.gfw.common.time.ClockFactory;
import org.terasoluna.gfw.common.time.DefaultClockFactory;
/* REMOVE THIS LINE IF YOU USE JPA
import jakarta.persistence.EntityManagerFactory;
REMOVE THIS LINE IF YOU USE JPA */

/**
 * Define settings for the environment.
 */
@Configuration
public class TodoEnvConfig {

    /**
     * DataSource.driverClassName property.
     */
    @Value("${database.driverClassName}")
    private String driverClassName;

    /**
     * DataSource.url property.
     */
    @Value("${database.url}")
    private String url;

    /**
     * DataSource.username property.
     */
    @Value("${database.username}")
    private String username;

    /**
     * DataSource.password property.
     */
    @Value("${database.password}")
    private String password;

    /**
     * DataSource.maxTotal property.
     */
    @Value("${cp.maxActive}")
    private Integer maxActive;

    /**
     * DataSource.maxIdle property.
     */
    @Value("${cp.maxIdle}")
    private Integer maxIdle;

    /**
     * DataSource.minIdle property.
     */
    @Value("${cp.minIdle}")
    private Integer minIdle;

    /**
     * DataSource.maxWaitMillis property.
     */
    @Value("${cp.maxWait}")
    private Integer maxWait;


    /**
     * Configure {@link ClockFactory}.
     * @return Bean of configured {@link DefaultClockFactory}
     */
    @Bean("dateFactory")
    public ClockFactory dateFactory() {
        return new DefaultClockFactory();
    }

    /**
     * Configure {@link DataSource} bean.
     * @return Bean of configured {@link BasicDataSource}
     */
    @Bean(name = "dataSource", destroyMethod = "close")
    public DataSource dataSource() {
        BasicDataSource bean = new BasicDataSource();
        bean.setDriverClassName(driverClassName);
        bean.setUrl(url);
        bean.setUsername(username);
        bean.setPassword(password);
        bean.setDefaultAutoCommit(false);
        bean.setMaxTotal(maxActive);
        bean.setMaxIdle(maxIdle);
        bean.setMinIdle(minIdle);
        bean.setMaxWait(Duration.ofMillis(maxWait));
        return bean;
    }

    // テーブルの作成と初期データの投入は、database/schema.sql と database/data.sql を手で実行して行う。
    // （ブランクプロジェクトにあった起動時の自動実行 dataSourceInitializer は、データが消えないように削除した）

    // @formatter:off
    /* REMOVE THIS LINE IF YOU USE JPA
    /**
     * Configure {@link TransactionManager} bean for use with JPA.
     * @param entityManagerFactory EntityManager used within a transaction
     * @return Bean of configured {@link JpaTransactionManager}
     *REMOVE THIS COMMENT IF YOU USE JPA/
    @Bean("transactionManager")
    public TransactionManager transactionManager(EntityManagerFactory entityManagerFactory) {
        JpaTransactionManager bean = new JpaTransactionManager();
        bean.setEntityManagerFactory(entityManagerFactory);
        return bean;
    }
    REMOVE THIS LINE IF YOU USE JPA */

    /**
     * Configure {@link TransactionManager} bean.
     * @param dataSource DataSource used for transaction management
     * @return Bean of configured {@link DataSourceTransactionManager}
     */
    @Bean("transactionManager")
    public TransactionManager transactionManager(DataSource dataSource) {
        DataSourceTransactionManager bean = new DataSourceTransactionManager();
        bean.setDataSource(dataSource);
        bean.setRollbackOnCommitFailure(true);
        return bean;
    }
    // @formatter:on
}
```

### ④ 消したファイル

- `src/main/resources/database/H2-schema.sql`
- `src/main/resources/database/H2-dataload.sql`
- `src/main/resources/com/example/todo/domain/repository/sample/SampleRepository.xml`（`sample` フォルダごと）

## 演習3: `todo` テーブルを作る

### `src/main/resources/database/schema.sql`（Day12 の時点。[`reference-app/checkpoints/day15`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/checkpoints/day15) から取得。CI で Day13〜15 の状態のデータベースもこのファイルで作っています）

```sql
-- Day12：Todoチュートリアルと同じ todo テーブル。何度実行しても同じ状態になる
DROP TABLE IF EXISTS todo;

CREATE TABLE todo (
    todo_id    VARCHAR(36) PRIMARY KEY,
    todo_title VARCHAR(30) NOT NULL,
    finished   BOOLEAN     NOT NULL,
    created_at TIMESTAMP   NOT NULL
);
```

> 完成版の `schema.sql` には、Day16 で作る `account` テーブルも入っています。Day16 で、このファイルに足していきます。

確認のSQLの結果は、次のようになります。

```
 column_name |          data_type          | character_maximum_length | is_nullable
-------------+-----------------------------+--------------------------+-------------
 todo_id     | character varying           |                       36 | NO
 todo_title  | character varying           |                       30 | NO
 finished    | boolean                     |                          | NO
 created_at  | timestamp without time zone |                          | NO
```

（`todo_id` は主キーなので、NOT NULL を書かなくても自動で NOT NULL になります）

主キーを確かめるSQLの結果は、`todo_id` の1行です。

```
 column_name
-------------
 todo_id
```

## 演習4: Tomcat で起動する

`http://localhost:8080/todo/` を開くと、次のように表示されます（時刻の書き方は、パソコンの言語設定で変わります）。

```
Hello world!
The time on the server is December 1, 2026, 5:11:06 PM.
```

### よくあるトラブル

| 起きたこと | よくある原因と対処 |
|---|---|
| `archetype:generate` で `Could not resolve` などのエラー | インターネットにつながっていない、プロキシの設定が必要。講師に確認する |
| Eclipse で `pom.xml` に赤いバツが付く | 「Maven」→「プロジェクトの更新」を実行する。ダウンロードが途中で止まっていることがある |
| `release version 21 not supported` | Eclipse や Maven が Java 21 より古い Java を使っている。`mvn -v` の `Java version`、Eclipse の「設定」→「Java」→「インストール済みの JRE」を確認する |
| Tomcat が起動しない（`Address already in use`） | ポート 8080 を別のソフトや、前に起動した Tomcat が使っている。「サーバー」ビューで止める、`shutdown.bat` を実行する |
| `http://localhost:8080/todo/` で 404 | URL のつづり（`/todo/` の部分）を確認する。Eclipse の場合、サーバーに `todo` を「追加」したか確認する |
| Tomcat 10 以前で起動して `ClassNotFoundException: jakarta.servlet...` などが出る | TERASOLUNA 5.11 は Tomcat 11 が必要。Tomcat 11 のサーバーを作り直す |
| `メイン・クラスorg.apache.catalina.startup.Bootstrapを検出およびロードできませんでした`（`ClassNotFoundException: org.apache.catalina.startup.Bootstrap`） | Tomcat の場所の指定が違うか、起動の設定にクラスパスが残っていない。Java のバージョンの問題ではない。下の「Bootstrap を検出およびロードできないとき」の順に直す |
| 「起動に失敗しました」のダイアログだけが出て、コンソールに何も出ない | Tomcat の Java が起動する前に、Eclipse の側で失敗している。「ウィンドウ」→「ビューの表示」→「エラー・ログ」で「エラー・ログ」ビューを開き、いちばん新しいエラーを見る（ダブルクリックで詳しい内容が出る）。多くは、インストール・ディレクトリーや JRE の指定の誤り。演習4の手順3を見直す |

> **データベースの設定を間違えていても、今日は画面が表示されます。** ブランクプロジェクトは、起動のときにはまだデータベースに接続しないためです（PostgreSQL を止めた状態でも `Hello world!` が表示されることを確認しています）。接続先・ユーザー名・パスワードが正しいかは、Day13 で Repository のテストを動かすときに分かります。

#### Bootstrap を検出およびロードできないとき

`エラー: メイン・クラスorg.apache.catalina.startup.Bootstrapを検出およびロードできませんでした`（`ClassNotFoundException: org.apache.catalina.startup.Bootstrap`）は、Tomcat を起動するための jar（`bin\bootstrap.jar`）が見つからないときに出ます。原因は次のどちらかです。

- ランタイム環境のインストール・ディレクトリーが違う（中に `bin` と `lib` があるフォルダになっていない）
- 起動の設定（**起動構成**）の、クラスパス（Java がクラスを探す場所の一覧）が空のまま残っている。インストール・ディレクトリーをあとから直しても、作成済みの起動構成のクラスパスは更新されないことがあります

Java のバージョンの問題ではありません（Java のバージョンが合わないときは、`UnsupportedClassVersionError` になります）。

**調べ方**

1. 「ウィンドウ」→「ビューの表示」→「デバッグ」で、「デバッグ」ビューを開きます。
2. 終了したプロセスの `javaw.exe` を右クリック →「プロパティ」を開きます。
3. コマンドラインに `-classpath …bootstrap.jar` があるかを見ます。なければ、クラスパスが空のまま残っています。

**直し方**（上から順に試します）

1. 「ウィンドウ」→「設定」→「サーバー」→「ランタイム環境」で、使っているランタイムを選んで「編集」を押します。インストール・ディレクトリーが、中に `bin` と `lib` がある Tomcat 11 のフォルダになっているかを確かめ、違えば直します。
2. 場所が正しいのに同じエラーが続くときは、「実行」→「実行構成」→ 左の「Apache Tomcat」の下の対象のサーバー →「クラスパス」タブで、「デフォルトの復元」を押します。
3. それでも直らなければ、同じタブの「ユーザー・エントリー」を選んで「外部 JAR の追加」を押し、Tomcat のフォルダの `bin\bootstrap.jar` と `bin\tomcat-juli.jar` を追加します。
4. それでも直らなければ、「サーバー」ビューのサーバーと、「実行構成」の同じ名前の構成を削除して、演習4の手順2から作り直します。

## 演習5: 動きを確かめる

### 1. 開発者ツールで見たリクエストとレスポンス

| 確認すること | 結果 |
|---|---|
| メソッド | `GET` |
| ステータスコード | `200` |
| `Content-Type` | `text/html;charset=UTF-8` |

レスポンスヘッダには、ほかに `X-Frame-Options: DENY`（ほかのサイトの中に、この画面を埋め込ませない）や `Cache-Control: no-cache, no-store, ...`（ブラウザに保存させない）などが付いています。これらは、ブランクプロジェクトに入っている Spring Security が、セキュリティのために自動で付けているヘッダです。

### 2. `HelloController.java` と Spring MVC の流れ

```java
@Controller
public class HelloController {
    ...
    @GetMapping(value = "/")
    public String home(Locale locale, Model model) {
        ...
        model.addAttribute("serverTime", formattedDate);
        return "welcome/home";
    }
}
```

- **受け付ける URL**：`@GetMapping(value = "/")` で、`GET /`（アプリの一番上。ブラウザでは `/todo/`）を受け付けています。`@Controller` があるので、DIコンテナが Bean として登録し、`DispatcherServlet` がリクエストを渡せるようになっています。
- **画面に渡しているデータ**：`model.addAttribute("serverTime", formattedDate)` で、`serverTime` という名前で現在の日時の文字列を渡しています。
- **表示する JSP**：`"welcome/home"` を返しています。Spring MVC がこれを `/WEB-INF/views/welcome/home.jsp` に変換して表示します（前に `/WEB-INF/views/`、後ろに `.jsp` を付ける設定が `SpringMvcConfig` に書かれています）。

### 3. `${serverTime}`

`home.jsp` の `${serverTime}` は、Controller が `model.addAttribute("serverTime", …)` で渡した値を表示しています。`${…}` は JSP の **EL式**（Expression Language）で、Model に入れた値を名前で取り出して、HTML に埋め込みます。

### 4. 存在しない URL

`http://localhost:8080/todo/abc` を開くと、`Resource Not Found Error!` という画面が表示され、ステータスコードは `404` になります。ブランクプロジェクトには、エラーのときに表示する画面（`WEB-INF/views/common/error/` の下）があらかじめ用意されていて、`web.xml` の設定で、404 のときにこの画面を出すようになっています。
