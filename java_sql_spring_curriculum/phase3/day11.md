---
layout: default
title: "Day 11: Webアプリの仕組みとSpringの基本（DI・AOP）"
---
# Day 11: Webアプリの仕組みとSpringの基本（DI・AOP）

## 学習の目的と背景

Day12からは、TERASOLUNA（Springをもとにした開発基盤）を使って、ToDoを管理するWebアプリを作ります。その前に、今日は次の2つを押さえます。

1. **Webアプリが動く仕組み**：ブラウザとサーバが、HTTPという決まりでどうやり取りしているか。ログインした状態をどうやって覚えているか（Cookieとセッション）。
2. **Springの基本**：TERASOLUNAの土台であるSpringの、いちばん大事な考え方である **DI** と **AOP**。

どちらも、これから毎日使う言葉が出てきます。分からない言葉が出てきたら、このページに戻ってきてください。

**今日やること**

| 演習 | 内容 | 使うもの |
|---|---|---|
| 演習1 | ブラウザの開発者ツールとcurlで、HTTPのやり取りを見る | ブラウザ、コマンドプロンプト（ターミナル） |
| 演習2 | SpringのDIコンテナで、部品を組み立てて動かす | Eclipse、Maven |
| 演習3 | AOPで、メソッドにかかった時間を表示する処理を足す | 演習2のプロジェクト |
| 演習4 | Cookieとセッションについての確認問題 | ― |

**前提**

- Phase0の[開発環境の準備](../phase0/setup.md)で、Eclipse・Java 21・Mavenが入っていること（Mavenは「Day12までに」となっていますが、演習2で使うので今日までに入れてください）
- [Gitによる資産管理](../phase0/git.md)の流れで、今日の作業用のブランチ（`day11`）を作っておくこと

---

## 1. Webアプリの仕組み

### 1.1 クライアントとサーバ

Webアプリは、**クライアント**（使う側。ふつうはブラウザ）と **サーバ**（応える側）の2つでできています。

```
 ブラウザ（クライアント）                    サーバ（Tomcat の上で動くアプリ）
 ┌──────────────┐   ① リクエスト（このページをください）   ┌──────────────┐
 │              │ ─────────────────────────────────────→ │              │
 │              │                                         │   Javaの     │
 │              │ ←───────────────────────────────────── │   プログラム │
 └──────────────┘   ② レスポンス（HTMLです）               └──────────────┘
```

- ブラウザが「このページをください」と **リクエスト** を送り、サーバが「どうぞ」と **レスポンス** を返します。
- やり取りは必ず **ブラウザから始まります**。サーバから勝手にブラウザへ画面を送ることは（基本的には）ありません。
- このやり取りの決まりを **HTTP**（HyperText Transfer Protocol）といいます。`https` の `s` は、通信を暗号化している（Secure）という意味です。

### 1.2 URL

ブラウザのアドレス欄に入れる `https://localhost:8080/todo/todo/list?finished=false` のような文字列を **URL** といいます。

| 部分 | 例 | 意味 |
|---|---|---|
| スキーム | `https` | 通信の方法（`http` か `https`） |
| ホスト | `localhost` | どのコンピュータか（`localhost` は「自分のパソコン」） |
| ポート | `8080` | そのコンピュータのどの窓口か（省略すると http は 80、https は 443） |
| パス | `/todo/todo/list` | どのページか。Day12以降のアプリでは、最初の `/todo` がアプリの名前（コンテキストパス）、残りの `/todo/list` がアプリの中の画面 |
| クエリ文字列 | `?finished=false` | 追加の情報（検索条件など）。`名前=値` を `&` でつなぐ |

### 1.3 HTTPリクエスト

ブラウザが送るリクエストは、次のような **ただの文字** です。

```
GET /todo/todo/list?finished=false HTTP/1.1
Host: localhost:8080
User-Agent: Mozilla/5.0 ...
Accept: text/html
Cookie: JSESSIONID=1A2B3C4D...
```

- 1行目：**メソッド**（`GET`）、**パス**、HTTPのバージョン
- 2行目から：**ヘッダ**（`名前: 値`。ブラウザの種類、受け取りたいデータの形式、Cookieなど）
- フォームの送信などでは、ヘッダのあとに空行をはさんで **ボディ**（送るデータ本体）が続きます

**よく使うメソッド**

| メソッド | 使う場面 | データの送り方 |
|---|---|---|
| `GET` | ページを見る、検索する（サーバのデータを変えない） | URLのクエリ文字列に付ける。URLに残るので、ブックマークできる |
| `POST` | 登録・更新・削除・ログインなど（サーバのデータを変える） | ボディに入れる。URLには出ない |

> **大事な決まり**：データを変える操作は、必ず `POST` で送ります。`GET` は「何度送っても同じ結果になる・何も変えない」ものとして扱われます（ブラウザの先読みやリロードで、勝手に送られることがあるため）。Day15で作るToDoの「作成」「完了」「削除」も、すべて `POST` です。

### 1.4 HTTPレスポンスとステータスコード

サーバが返すレスポンスも、ただの文字です。

```
HTTP/1.1 200 OK
Content-Type: text/html;charset=UTF-8
Set-Cookie: JSESSIONID=1A2B3C4D...; Path=/todo; HttpOnly

<!DOCTYPE html>
<html> ... </html>
```

- 1行目の `200` が **ステータスコード**（結果を表す3桁の数字）です。
- ヘッダのあとの空行より下が **ボディ**（HTMLなど、画面に表示する中身）です。

| ステータスコード | 意味 | よく見る場面 |
|---|---|---|
| `200 OK` | 成功 | ふつうにページが表示された |
| `302 Found` | 別のURLへ移動してください（リダイレクト） | 登録のあとに一覧画面へ移る、ログインしていないのでログイン画面へ移る |
| `304 Not Modified` | 前に送ったものから変わっていない | 画像やCSSを、ブラウザが手元に保存したもので済ませた |
| `400 Bad Request` | リクエストの形がおかしい | 必要な値が送られていない |
| `403 Forbidden` | 見る権限がない | 他の人の画面を開こうとした、CSRFトークン（Day16）がない |
| `404 Not Found` | そのページはない | URLの打ち間違い |
| `500 Internal Server Error` | サーバの中でエラーが起きた | プログラムの例外（自分のバグのことが多い） |

最初の数字で大まかに分かります。**2xx は成功、3xx は移動、4xx はクライアント（送った側）の問題、5xx はサーバの問題** です。

### 1.5 HTTPはステートレス：Cookieとセッション

HTTPには「前のリクエストを覚えておく」仕組みがありません（**ステートレス**）。サーバから見ると、リクエストは1回ごとに独立していて、「さっきログインした人」かどうかは分かりません。

そこで使うのが **Cookie** と **セッション** です。

1. ログインに成功すると、サーバは「この人の情報を入れておく箱（**セッション**）」をサーバの中に作り、箱の番号（**セッションID**）を決めます。
2. サーバはレスポンスの `Set-Cookie` ヘッダで、セッションIDをブラウザに渡します。Java（Tomcat）のアプリでは、Cookieの名前は `JSESSIONID` です。
3. ブラウザは、それ以降そのサーバへのリクエストに、必ず `Cookie: JSESSIONID=…` を付けて送ります。
4. サーバは届いたセッションIDで箱を探し、「この人はログイン済みの〇〇さんだ」と分かります。

```
① POST /login（ユーザー名とパスワード）           →
                                                   ← ② 302（ログイン成功）
                                                      Set-Cookie: JSESSIONID=ABC123
③ GET /todo/list   Cookie: JSESSIONID=ABC123      →   ABC123 の箱を見る →「demo さん」
                                                   ← ④ 200（demo さんのToDo一覧）
```

- **Cookie**：ブラウザに保存される小さなデータ。サーバが `Set-Cookie` で頼み、ブラウザが次から自動で送ってきます。
- **セッション**：サーバ側に保存される、利用者ごとのデータ。中身（ログイン中のユーザーなど）はサーバにあり、ブラウザが持っているのは番号だけです。

> **セッションIDは「鍵」と同じ**です。他人に知られると、その人になりすまされます（**セッションハイジャック**）。そのため、Cookieには `HttpOnly`（JavaScriptから読めない）や `Secure`（https のときだけ送る）を付けます。ログインに成功したときにセッションIDを新しくする、ログアウトしたらセッションを消す、といった対策は、Day16でSpring Securityが自動で行います。

### 1.6 ServletとJSP、Tomcat

JavaでWebアプリを作るときの基本の部品が **Servlet**（サーブレット）と **JSP** です。

- **Servlet**：リクエストを受け取り、レスポンスを作るJavaのクラス。
- **JSP**（JavaServer Pages）：HTMLの中に、Javaの値を埋め込む書き方ができるファイル。画面（HTML）を作るのに使います。
- **Tomcat**：ServletやJSPを動かすソフト（**サーブレットコンテナ**、アプリケーションサーバ）。HTTPのリクエストを受け取り、どのServletに渡すかを決めます。Day12で使います。

Servletだけで画面を作ると、Javaのコードの中に `"<html>" + ... ` とHTMLを文字で書くことになり、大変です。そこで、「処理はJavaのクラス、画面はJSP」と分けます。

### 1.7 MVC

画面を持つアプリの役割を、3つに分ける考え方が **MVC** です。

| 役割 | 担当すること | Day12以降のToDoアプリでは |
|---|---|---|
| **M**odel（モデル） | データと業務の処理 | `Todo`（ToDoのデータ）、`TodoService`（業務の処理） |
| **V**iew（ビュー） | 画面に表示する | `todo/list.jsp` |
| **C**ontroller（コントローラ） | リクエストを受け取り、Modelを呼び、どのViewを表示するか決める | `TodoController` |

役割を分けておくと、「画面のデザインを変える」「業務のルールを変える」といった変更が、ほかの部分に広がりにくくなります。

---

## 2. Springの基本

**Spring Framework**（以下 Spring）は、Javaで業務アプリを作るときに広く使われている **フレームワーク**（アプリの骨組みと、よく使う機能をまとめたもの）です。TERASOLUNAは、Springと、その仲間のライブラリ（MyBatis、Spring Securityなど）を、業務システム向けに組み合わせて使い方を決めたものです（Day12で詳しく扱います）。

Springのいちばん大事な考え方が、**DI** と **AOP** です。

### 2.1 DI（依存性の注入）

**DI**（Dependency Injection、依存性の注入）は、「クラスが使う部品を、自分で `new` せずに **外から渡してもらう**」書き方です。

**DIを使わない書き方**

```java
public class TaskService {
    // 自分で部品を作っている
    private final TaskRepository taskRepository = new DatabaseTaskRepository();
}
```

この書き方だと、`TaskService` は `DatabaseTaskRepository` と強く結び付いてしまいます。

- テストのとき、データベースを使わない「テスト用の部品」に差し替えられない
- 部品を別のクラスに変えたいとき、`TaskService` のコードを書き換えなければならない

**DIを使う書き方**

```java
public class TaskService {
    private final TaskRepository taskRepository;

    // 使う部品をコンストラクタで受け取る（コンストラクタインジェクション）
    public TaskService(TaskRepository taskRepository) {
        this.taskRepository = taskRepository;
    }
}
```

`TaskService` は「`TaskRepository` というインタフェースの約束を守る何か」を受け取るだけで、中身が何のクラスかを知りません。テストでは、テスト用の部品を渡せます。

**では、誰が部品を作って渡すのか** ——それを自動でやってくれるのが、Springの **DIコンテナ** です。

| 用語 | 意味 |
|---|---|
| **DIコンテナ** | 部品（オブジェクト）を作り、必要なところに渡して、アプリ全体を組み立てる仕組み。Springでは `ApplicationContext` |
| **Bean**（ビーン） | DIコンテナが作って管理しているオブジェクト |
| `@Component` | 「このクラスのBeanを作ってください」という印。役割に合わせて `@Service`（業務処理）、`@Repository`（データの出し入れ）、`@Controller`（画面の受付）を使い分ける。どれも働きは同じ |
| `@Configuration` | DIコンテナの設定を書くクラスの印 |
| `@ComponentScan` | 指定したパッケージから、`@Component` などが付いたクラスを探してBeanにする |
| `@Bean` | `@Configuration` のクラスのメソッドに付けて、「このメソッドの戻り値をBeanにする」と指定する。自分で作っていないクラス（ライブラリのクラス）をBeanにするときに使う |

DIコンテナは、`TaskService` のBeanを作るときにコンストラクタを見て、「`TaskRepository` が必要だ」と分かると、`TaskRepository` の型に合うBean（例えば `@Repository` を付けた `InMemoryTaskRepository`）を探して渡します。

> フィールドに `@Autowired` を付けて受け取る書き方（フィールドインジェクション）もありますが、テストで差し替えにくく、必須の部品が分かりにくいので、**コンストラクタで受け取る** 書き方を基本にします。コンストラクタが1つだけなら、`@Autowired` は書かなくても自動で渡されます。

### 2.2 AOP（アスペクト指向プログラミング）

業務アプリには、「どの処理にも必要だが、業務の中身とは関係ない処理」があります。

- 処理の前後でログを出す
- データベースの更新を、まとめて確定（コミット）するか取り消す（ロールバック）か決める（**トランザクション**）
- ログインしている人だけが実行できるようにする

これらを各メソッドに毎回書くと、同じコードがあちこちに散らばり、業務の処理が読みにくくなります。**AOP**（Aspect Oriented Programming）は、こうした処理を1か所にまとめて書き、「どのメソッドに足すか」を指定して、**元のコードを変えずに** 足す仕組みです。

| 用語 | 意味 |
|---|---|
| **アスペクト** | 足したい処理をまとめたクラス（`@Aspect` を付ける） |
| **アドバイス** | 足す処理そのもの。いつ実行するか（前 `@Before`、後 `@After`、前後 `@Around` など）を決める |
| **ポイントカット** | どのメソッドに足すかの指定（`execution(* com.example..*Service.*(..))` など） |

Springは、AOPを使うBeanについて、元のクラスを包む **代理のクラス（プロキシ）** を作ります。ほかのクラスからは代理のクラスが呼ばれ、代理のクラスが「足す処理 → 元のメソッド → 足す処理」の順に実行します。

Day14で使う `@Transactional`（メソッドを1つのトランザクションにする）も、AOPの仕組みで動いています。自分でアスペクトを書く機会は多くありませんが、**「アノテーションを付けるだけで処理が足される」のは、裏でAOPが働いているから** だと知っておくと、Day14以降の動きが理解しやすくなります。

### 2.3 Spring MVCの流れ

Springには、MVCのWebアプリを作るための **Spring MVC** という機能があります。Day15で作るToDo一覧画面は、次の流れで動きます。

```
ブラウザ ─ GET /todo/list →  DispatcherServlet（Spring MVC の受付。Servlet の1つ）
                               │ ① URL に合う Controller のメソッドを探す
                               ▼
                             TodoController.list()      ← @GetMapping("list")
                               │ ② Service を呼んでデータを取り、Model に入れる
                               │ ③ 表示する View の名前（"todo/list"）を返す
                               ▼
                             todo/list.jsp              ← Model のデータを HTML にする
                               │
ブラウザ ← 200（HTML） ────────┘
```

- **DispatcherServlet**：すべてのリクエストを最初に受け取るServletです。自分で書く必要はありません。
- Controller、Service、Repositoryは、どれもDIコンテナのBeanです。`TodoController` は `TodoService` を、`TodoService` は `TodoRepository` を、コンストラクタで受け取ります。

---

## 実践課題（演習）

### 演習1: HTTPのやり取りを見る（難易度：基本）

#### 課題

この教材のページを使って、ブラウザとサーバのやり取りを実際に見てみます。

**手順A：ブラウザの開発者ツール**

1. Google ChromeかMicrosoft Edgeで、この教材のトップページを開きます。
2. `F12` キー（Macは `Command + Option + I`）を押して、開発者ツールを開きます。
3. 上のタブから「ネットワーク」（Network）を選びます。
4. ページを再読み込み（`F5`）します。読み込まれたファイルの一覧が表示されます。
5. 一覧のいちばん上（ページそのもの）をクリックし、「ヘッダー」（Headers）タブを見ます。
6. 次の表を埋めてください。

| 確認すること | 結果 |
|---|---|
| リクエストのメソッド（Request Method） | |
| ステータスコード（Status Code） | |
| レスポンスヘッダの `Content-Type` | |
| ページのほかに読み込まれたファイルの種類（CSS、画像など） | |

7. アドレス欄で、URLの最後に `no-such-page` と付けて、存在しないページを開きます。ステータスコードはいくつになりましたか。

**手順B：curl コマンド**

`curl` は、コマンドでHTTPのリクエストを送るツールです。Windows 10以降とMacには、最初から入っています。

1. コマンドプロンプト（Macはターミナル）を開きます。
2. 次のコマンドを実行します（`-i` は「レスポンスのヘッダも表示する」という指定です）。教材のトップページのURLに置き換えてください。

```
curl -i https://（教材のトップページのURL）
```

3. 表示された内容の、どこが「ステータス行」「ヘッダ」「ボディ」か、区切りを確認してください。

**考えてみよう**

- 手順Aで再読み込みしたとき、ステータスコードが `304` になったファイルはありましたか。`304` は何を意味しますか。
- この教材のページを見るのに、ログインは必要ありません。レスポンスに `Set-Cookie` はありましたか。ないとしたら、それはなぜだと思いますか。

### 演習2: DIコンテナで部品を組み立てる（難易度：基本）

#### 課題

「未完了のタスクの件数を表示する」小さなプログラムを、Springの DIコンテナを使って作ります。Webアプリではなく、ふつうの `main` メソッドから動かすプログラムです。

クラスの関係は次のとおりです。

```
Main ── DIコンテナから取り出す ─→ TaskService ── コンストラクタで受け取る ─→ TaskRepository（インタフェース）
                                                                                    ▲ 実装
                                                                           InMemoryTaskRepository
```

#### プロジェクトの作り方

1. 提出用のリポジトリ（Phase0 で clone したフォルダ。`day11` ブランチにしておく）の一番上に、`spring-basics` フォルダを作ります。リポジトリの外に作ると、プッシュしても提出されません。
2. `spring-basics` フォルダに、次の `pom.xml` を作ります（このファイルは完成版です。そのまま使ってください）。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <!-- Day11 の演習：Spring の DI と AOP を、Webアプリにする前の小さなプログラムで試す -->
    <groupId>com.example</groupId>
    <artifactId>spring-basics</artifactId>
    <version>1.0.0-SNAPSHOT</version>

    <properties>
        <maven.compiler.release>21</maven.compiler.release>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
        <!-- TERASOLUNA 5.11.0 と同じバージョンにそろえる -->
        <spring.version>7.0.3</spring.version>
        <aspectj.version>1.9.25.1</aspectj.version>
        <junit.version>6.0.2</junit.version>
    </properties>

    <dependencies>
        <!-- DIコンテナ（ApplicationContext）と、@Component などのアノテーション -->
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-context</artifactId>
            <version>${spring.version}</version>
        </dependency>
        <!-- @Aspect などの AOP のアノテーションを使うためのライブラリ -->
        <dependency>
            <groupId>org.aspectj</groupId>
            <artifactId>aspectjweaver</artifactId>
            <version>${aspectj.version}</version>
        </dependency>

        <!-- テスト用 -->
        <dependency>
            <groupId>org.junit.jupiter</groupId>
            <artifactId>junit-jupiter</artifactId>
            <version>${junit.version}</version>
            <scope>test</scope>
        </dependency>
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-test</artifactId>
            <version>${spring.version}</version>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-surefire-plugin</artifactId>
                <version>3.5.4</version>
            </plugin>
        </plugins>
    </build>
</project>
```

3. Eclipseのメニューで「ファイル」→「インポート」→「Maven」→「既存 Maven プロジェクト」を選び、ルート・ディレクトリーに `spring-basics` フォルダを指定して「完了」を押します。Mavenが必要なライブラリをダウンロードします（初回は数分かかります）。
4. `src/main/java` の下に、パッケージ `com.example.basics` と `com.example.basics.task` を作ります（`src/main/java` を右クリック →「新規」→「パッケージ」）。

> **用語解説：Maven と pom.xml**
> `pom.xml` は、「このプロジェクトはJava 21で、Springのこのバージョンを使う」といった情報を書くファイルです。Mavenはこれを読んで、必要なライブラリ（jarファイル）をインターネットから自動でダウンロードします。ライブラリを手で探して入れる必要はありません。

#### 雛形コード

次の5つのファイルを作り、`// TODO:` の部分を埋めてください。

**`com.example.basics.task.TaskRepository`（完成版。そのまま使う）**

```java
package com.example.basics.task;

import java.util.List;

/**
 * タスクを取り出す部品の「約束（インタフェース）」。
 * TaskService はこのインタフェースだけを知っていて、実際にどのクラスが使われるかは知らない。
 */
public interface TaskRepository {

    /** 未完了のタスクのタイトルを返す。 */
    List<String> findUnfinishedTitles();
}
```

**`com.example.basics.task.InMemoryTaskRepository`**

```java
package com.example.basics.task;

import java.util.List;

// TODO: DIコンテナに Bean として登録されるよう、クラスにアノテーションを付ける
//       （データの出し入れを担当するクラスに付けるアノテーション。import も必要）
public class InMemoryTaskRepository implements TaskRepository {

    @Override
    public List<String> findUnfinishedTitles() {
        // TODO: 「牛乳を買う」「報告書を書く」「部屋を掃除する」の3件を返す（List.of を使う）
        return null;
    }
}
```

**`com.example.basics.task.TaskService`**

```java
package com.example.basics.task;

import java.util.List;

// TODO: 業務処理を担当するクラスであることを表すアノテーションを付ける
public class TaskService {

    private final TaskRepository taskRepository;

    // TODO: TaskRepository を受け取るコンストラクタを書き、フィールドに入れる
    //       （new InMemoryTaskRepository() と書いてはいけない）

    /** 未完了のタスクの件数を文章で返す。例：「未完了のタスクは 3 件です」 */
    public String summary() {
        List<String> titles = taskRepository.findUnfinishedTitles();
        // TODO: 件数を入れた文章を返す
        return null;
    }
}
```

**`com.example.basics.AppConfig`**

```java
package com.example.basics;

// TODO: DIコンテナの設定クラスであることを表すアノテーションと、
//       このパッケージの下から Bean にするクラスを探すアノテーションを付ける
public class AppConfig {
}
```

**`com.example.basics.Main`**

```java
package com.example.basics;

import org.springframework.context.annotation.AnnotationConfigApplicationContext;

import com.example.basics.task.TaskService;

public class Main {

    public static void main(String[] args) {
        // AppConfig を読んで DIコンテナを起動する。try-with-resources で最後に閉じる
        try (AnnotationConfigApplicationContext context = new AnnotationConfigApplicationContext(AppConfig.class)) {
            // TODO: DIコンテナから TaskService の Bean を取り出す（context.getBean を使う）
            // TODO: summary() の結果を表示する
        }
    }
}
```

**テスト：`src/test/java` の `com.example.basics.task.TaskServiceTest`（完成版。そのまま使う）**

```java
package com.example.basics.task;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;

import org.junit.jupiter.api.Test;

/**
 * TaskService のテスト。DIコンテナを使わず、テスト用の TaskRepository を渡して確かめる。
 */
class TaskServiceTest {

    @Test
    void 未完了のタスクの件数を返す() {
        // テスト用の TaskRepository（メソッドが1つだけのインタフェースなので、ラムダ式で書ける）
        TaskRepository fakeRepository = () -> List.of("A", "B");
        TaskService taskService = new TaskService(fakeRepository);

        assertEquals("未完了のタスクは 2 件です", taskService.summary());
    }

    @Test
    void タスクがないときは0件() {
        TaskService taskService = new TaskService(() -> List.of());

        assertEquals("未完了のタスクは 0 件です", taskService.summary());
    }
}
```

#### 動かし方

- `Main.java` を右クリック →「実行」→「Java アプリケーション」。コンソールに `未完了のタスクは 3 件です` と表示されれば成功です。
- `TaskServiceTest.java` を右クリック →「実行」→「JUnit テスト」。2つとも緑（成功）になれば成功です。

#### 実装ヒント

1. `@Repository`・`@Service` は `org.springframework.stereotype` パッケージ、`@Configuration`・`@ComponentScan` は `org.springframework.context.annotation` パッケージにあります。Eclipseでは、アノテーション名を書いて `Ctrl + Shift + O` を押すと、import が自動で入ります。
2. `@ComponentScan` に何も指定しないと、そのクラスがあるパッケージ（`com.example.basics`）とその下のパッケージが探されます。
3. `NoSuchBeanDefinitionException` というエラーが出たら、「その型のBeanが見つからない」という意味です。アノテーションの付け忘れか、`@ComponentScan` の範囲の外にクラスを置いていないか確認します。

#### 作業の保存

演習2・3が終わったら、リポジトリの一番上で `git status --untracked-files=all` を実行し、`spring-basics/pom.xml` と `spring-basics/src/...` の下のファイルが表示され、`target` の下のファイルが表示されないことを確認してから、コミットしてプッシュします（`target/` は Phase0 で作った `.gitignore` で除外されます）（`--untracked-files=all` を付けないと、まだ一度も追加していないフォルダは `spring-basics/` とまとめて1行で表示され、中のファイルを1つずつ確認できません）。

**考えてみよう**

- `TaskServiceTest` は、DIコンテナを起動していません。それでも `TaskService` をテストできるのは、なぜですか。
- `TaskService` の中で `new InMemoryTaskRepository()` と書いていたら、`TaskServiceTest` はどうなっていたでしょうか。

### 演習3: AOPで処理を足す（難易度：応用）

#### 課題

演習2のプロジェクトに、「`TaskService` のメソッドが呼ばれるたびに、かかった時間を表示する」処理を、**`TaskService` のコードを一切変えずに** 足します。

#### 雛形コード

パッケージ `com.example.basics.aop` を作り、次のクラスを作って `// TODO:` を埋めてください。

**`com.example.basics.aop.ExecutionTimeLoggingAspect`**

```java
package com.example.basics.aop;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

// TODO: このクラスがアスペクトであること、Bean として登録することを表す2つのアノテーションを付ける
public class ExecutionTimeLoggingAspect {

    // TODO: 「com.example.basics.task パッケージの、名前が Service で終わるクラスの、すべてのメソッド」の
    //       前後で動くよう、@Around とポイントカットの式を書く
    public Object logExecutionTime(ProceedingJoinPoint joinPoint) throws Throwable {
        long start = System.nanoTime();
        try {
            // TODO: 本来のメソッドを呼び出し、その戻り値を返す
            return null;
        } finally {
            long elapsedMicros = (System.nanoTime() - start) / 1_000;
            // joinPoint.getSignature().toShortString() で「TaskService.summary()」のようなメソッド名が取れる
            System.out.println("[AOP] " + joinPoint.getSignature().toShortString()
                    + " にかかった時間: " + elapsedMicros + " マイクロ秒");
        }
    }
}
```

**`AppConfig` に足すこと**

```java
// TODO: AppConfig に、@Aspect の付いた Bean を使えるようにするアノテーション（@EnableAspectJAutoProxy）を足す
```

**`Main` に足すこと**

```java
// TODO: summary() の結果を表示したあとに、次の1行を足す。TaskService の「実際のクラス名」を表示する
System.out.println("TaskService の実際のクラス: " + taskService.getClass().getName());
```

#### 動かし方と確認

`Main` を実行して、次のように表示されれば成功です（時間の数字は毎回変わります）。

```
[AOP] TaskService.summary() にかかった時間: 469 マイクロ秒
未完了のタスクは 3 件です
TaskService の実際のクラス: com.example.basics.task.TaskService$$SpringCGLIB$$0
```

#### 実装ヒント

1. ポイントカットの式は `execution(戻り値の型 パッケージ.クラス.メソッド(引数))` の形です。`*` は「なんでも」、引数の `(..)` は「引数がいくつでも」という意味です。
2. `joinPoint.proceed()` が、本来のメソッドの呼び出しです。これを呼ばないと、`summary()` の処理そのものが実行されません。
3. `@Around` のメソッドが `finally` で時間を表示しているので、本来のメソッドが例外を投げたときも時間が表示されます。

**考えてみよう**

- 最後の行のクラス名が `TaskService` ではなく `TaskService$$SpringCGLIB$$0` になっているのは、なぜですか（2.2「AOP」の「代理のクラス」を読み返してください）。
- `[AOP] …` の行が、`未完了のタスクは 3 件です` より **前** に表示されるのは、なぜですか。

### 演習4: Cookieとセッションの確認問題（難易度：基本）

#### 課題

「1.5 HTTPはステートレス：Cookieとセッション」を読んで、次の質問に自分の言葉で答えてください。

1. HTTPが「ステートレス」であるとは、どういう意味ですか。それによって、ログインの仕組みを作るときに何が困りますか。
2. ログインしたあと、2回目以降のリクエストで、サーバは「誰からのリクエストか」をどうやって知りますか。「Cookie」「セッション」「セッションID」という言葉を使って説明してください。
3. ブラウザの開発者ツールで、ある人の `JSESSIONID` の値をこっそり見て、自分のブラウザに同じ値を設定したとします。何が起きますか。それを防ぐには、どのような対策がありますか（1つ以上）。
4. ログインに使うフォームを `GET` で送ると、どのような問題がありますか。

---

## 解説と補足

### 用語のまとめ

| 用語 | 一言でいうと |
|---|---|
| HTTP | ブラウザとサーバのやり取りの決まり |
| リクエスト／レスポンス | ブラウザからのお願い／サーバからの返事 |
| ステータスコード | レスポンスの結果を表す3桁の数字（2xx成功・3xx移動・4xxクライアントの問題・5xxサーバの問題） |
| Cookie | ブラウザに保存され、毎回サーバに送られる小さなデータ |
| セッション | サーバ側に保存される利用者ごとのデータ。ブラウザはその番号（セッションID）だけを持つ |
| Servlet／JSP | Javaでリクエストを処理するクラス／HTMLにJavaの値を埋め込むファイル |
| Tomcat | Servlet・JSPを動かすソフト |
| MVC | Model（データと処理）・View（画面）・Controller（受付）に役割を分ける考え方 |
| DI | 使う部品を自分で作らず、外から渡してもらう書き方 |
| DIコンテナ／Bean | 部品を作って組み立てる仕組み／その仕組みが管理する部品 |
| AOP | 共通の処理を1か所に書き、元のコードを変えずに足す仕組み |

### Day12以降とのつながり

- Day12：Tomcatの上で、TERASOLUNAのブランクプロジェクト（Spring MVCのアプリの雛形）を動かします。
- Day13〜15：`TodoRepository`（`@Repository` の代わりにMyBatisがBeanを作る）、`TodoService`（`@Service`）、`TodoController`（`@Controller`）を作り、DIコンテナでつなぎます。
- Day14：`@Transactional`（AOPで動く）を使います。
- Day16：Spring Securityで、ログイン・セッション・CSRF対策を行います。

## 解答例

<a href="answers/day11">解答例はこちら</a>
