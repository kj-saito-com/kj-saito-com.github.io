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

最後に、Springのアプリの **処理の追い方**（デバッグのしかた）も練習します。Day12以降で「どこで何が動いているか分からない」と思ったときに使います。

**今日やること**

| 演習 | 内容 | 使うもの |
|---|---|---|
| 演習1 | ブラウザの開発者ツールとcurlで、HTTPのやり取りを見る | ブラウザ、コマンドプロンプト（ターミナル） |
| 演習2 | SpringのDIコンテナで、部品を組み立てて動かす | Eclipse、Maven |
| 演習3 | AOPで、メソッドにかかった時間を表示する処理を足す | 演習2のプロジェクト |
| 演習4 | デバッガで、インタフェースやAOPをまたぐ処理を追う | 演習3のプロジェクト |
| 演習5 | Cookieとセッションについての確認問題 | ― |

**前提**

- Phase0の[開発環境の準備](../phase0/setup.md)で、Eclipse・Java 21・Mavenが入っていること（Mavenは演習2で使います）
- [Gitによる資産管理](../phase0/git.md)の8.1「毎日の提出の流れ」で、今日の作業用のブランチ（`day11`）を作っておくこと

---

## 1. Webアプリの仕組み

### 1.1 クライアントとサーバ

Webアプリは、**クライアント**（使う側。ふつうはブラウザ）と **サーバ**（応える側）の2つでできています。

{% include figure.html src="phase3/client-server.svg" alt="左にブラウザ（クライアント）、右にサーバ（Tomcat の上で動く Java のプログラム）。①ブラウザからサーバへ、リクエスト「このページをください」を送る。②サーバからブラウザへ、レスポンス「HTMLです」を返す。" caption="ブラウザがリクエストを送り、サーバがレスポンスを返す" %}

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

> **大事な決まり**：データを変える操作は、必ず `POST` で送ります。`GET` は「何度送っても同じ結果になる・何も変えない」ものとして扱われます（ブラウザの先読みやリロードで、勝手に送られることがあるため）。Day15で作るToDoの「作成」「完了」「削除」も、すべて `POST` です。また、このアプリで使う Spring Security は、ほかのサイトから勝手に操作されるのを防ぐ確認を、`POST` には行い、`GET` には行いません（Day15 の7.3節「[CSRF 対策のトークン](day15#73-csrf-対策のトークン)」）。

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

{% include figure.html src="phase3/session.svg" alt="①ブラウザが POST /login でユーザー名とパスワードを送る。②サーバは 302（ログイン成功）を返し、Set-Cookie で JSESSIONID=ABC123 を渡す。サーバの中には、番号 ABC123 の箱（セッション）ができ、demo さんの情報が入っている。③ブラウザが GET /todo/list を、Cookie の JSESSIONID=ABC123 を付けて送る。サーバは ABC123 の箱を見て、demo さんだと分かる。④サーバは 200 で、demo さんの ToDo 一覧を返す。" caption="セッションIDをCookieで渡し、次からそのIDで箱を探す" %}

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

ポイントカットの `execution(* com.example..*Service.*(..))` には、`..` が2回出てきます。パッケージ名のあとの `..` は「そのパッケージと、その下の全部のパッケージ」、`( )` の中の `..` は「引数は何でもよい」という意味です。`*` は「何でもよい」を表します。この例は、「`com.example` とその下の全部のパッケージにある、名前が `Service` で終わるクラスの、すべてのメソッド」を指します。

Springは、AOPを使うBeanについて、元のクラスを包む **代理のクラス（プロキシ）** を作ります。ほかのクラスからは代理のクラスが呼ばれ、代理のクラスが「足す処理 → 元のメソッド → 足す処理」の順に実行します。

演習3で作るクラスでは、`Main` が `taskService.summary()` を呼ぶと、次の順に動きます。

{% include figure.html src="phase3/aop-proxy.svg" alt="演習3のクラスで、Main が taskService.summary() を呼んだときの流れ。①Main の summary() の呼び出しを、Spring が作ったプロキシ（代理のクラス）が受け取る。②プロキシが、Spring の処理を通して、ExecutionTimeLoggingAspect の @Around のメソッド logExecutionTime を呼ぶ。③計測を始める。④joinPoint.proceed() で、本物の TaskService.summary() が動く。⑤summary() がメッセージを返す。⑥finally で [AOP] の行を表示する。⑦logExecutionTime がメッセージをプロキシに返し、⑧プロキシが Main に返す。⑨Main がメッセージを表示する。" caption="プロキシを通した summary() の呼び出し（演習3）" %}

`Main` は `TaskService` を呼んだつもりでも、最初に受け取るのはプロキシです。本物の `summary()` は、アスペクトの `joinPoint.proceed()` から呼ばれます。演習4では、この並びを、デバッガのコールスタック（今どのメソッドから呼ばれているかの一覧）で確かめます。

Day14で使う `@Transactional`（メソッドを1つのトランザクションにする）も、AOPの仕組みで動いています。自分でアスペクトを書く機会は多くありませんが、**「アノテーションを付けるだけで処理が足される」のは、裏でAOPが働いているから** だと知っておくと、Day14以降の動きが理解しやすくなります。

### 2.3 Spring MVCの流れ

Springには、MVCのWebアプリを作るための **Spring MVC** という機能があります。Day15で作るToDo一覧画面は、次の流れで動きます。

{% include figure.html src="phase3/spring-mvc.svg" alt="ブラウザが GET /todo/list を送ると、DispatcherServlet（Spring MVC の受付。Servlet の1つ）が受け取る。①URL に合う Controller のメソッドを探し、@GetMapping(&quot;list&quot;) が付いた TodoController.list() を呼ぶ。②Controller は Service を呼んでデータを取り、Model に入れる。③表示する View の名前 &quot;todo/list&quot; を返す。todo/list.jsp が、Model のデータを HTML にする。ブラウザに 200 で HTML が返る。" caption="ToDo一覧画面を表示する流れ" %}

- **DispatcherServlet**：すべてのリクエストを最初に受け取るServletです。自分で書く必要はありません。
- Controller、Service、Repositoryは、どれもDIコンテナのBeanです。`TodoController` は `TodoService` を、`TodoService` は `TodoRepository` を、コンストラクタで受け取ります。

### 2.4 処理の追い方

> **この節は、演習3を終えてから、演習4と一緒に読みます。** 例に出てくるクラスは、演習2と演習3で作るもので、まだありません。初めて読むときは、ここで[実践課題（演習）](#実践課題演習)に進み、演習1から始めてください。

Springのアプリでは、呼び出す側のコードにインタフェースしか出てこないことが多く、どのクラスが動くのかが見えません。さらに、2.2節「AOP」で見た代理のクラスが間に入ります。そのため、Phase1と同じように「ステップイン（`F5`）で前から順に追う」と、Springの中のクラスに入り込み、自分のコードになかなか戻れません。

そこで、次の順番で追います。

1. **行き先を探す**：`Ctrl + T` で、インタフェースから実装クラスに飛ぶ
2. **そこで止める**：行き先のメソッドにブレークポイントを置いて、デバッグ実行する
3. **自分のコードの行だけ読む**：止まったら、どこから呼ばれてきたかを見る

> ショートカットはWindowsのものです。Macでは、`Ctrl + T` は `Command + T`、`Ctrl` ＋クリックは `Command` ＋クリック、`Ctrl + Alt + H` は `Control + Option + H` です。`F5` などのキーは、`fn` キーを押しながら押します（設定によっては `fn` なしで動きます）。

#### 行き先を探す

コードの中のメソッド名（例えば `taskRepository.findUnfinishedTitles()` の `findUnfinishedTitles`）にカーソルを置いて使います。

| 操作 | できること |
|---|---|
| `Ctrl + T`（クイック型階層） | 実装クラスの一覧が出る。選んで `Enter` を押すと、そのクラスのメソッドに飛ぶ |
| `Ctrl` を押しながらメソッド名にマウスを合わせ、「実装を開く」を選ぶ | 実装クラスのメソッドに飛ぶ。実装クラスがいくつもあるときは、`Ctrl + T` と同じ一覧が出るので、そこから選ぶ。「宣言を開く」を選ぶと、インタフェースの方に飛ぶ |
| `Ctrl + Alt + H`（呼び出し階層を開く） | 逆向きに、そのメソッドを **呼んでいる** 場所の一覧が出る |

{% include screenshot.html src="phase3/day11-quick-type-hierarchy.png" width="919" alt="TaskService.java の findUnfinishedTitles で Ctrl + T を押したところ。TaskRepository の下に InMemoryTaskRepository と、テストのラムダ式が2つ並び、InMemoryTaskRepository に枠が付いている" caption="<code>Ctrl + T</code> で出る一覧。<code>InMemoryTaskRepository</code> を選ぶ（下の2つは、テストの中のラムダ式）" %}

{% include screenshot.html src="phase3/day11-open-implementation.png" width="522" alt="Ctrl を押しながら findUnfinishedTitles にマウスを合わせたところ。宣言を開く、実装を開く、戻りの型を開く、呼び出し階層を開く、の4つが並び、実装を開くに枠が付いている" caption="<code>Ctrl</code> を押しながらメソッド名にマウスを合わせたとき" %}

#### そこで止めて、コールスタックを読む

1. 行き先のメソッドの中の行に、ブレークポイントを置きます（行番号の左をダブルクリック）。丸い印が付きます。

   {% include screenshot.html src="phase3/day11-breakpoint.png" width="543" alt="InMemoryTaskRepository.java の16行目、return の行の行番号の左に、ブレークポイントの丸い印が付いている" caption="16行目の左の丸い印が、ブレークポイント" %}

2. デバッグ実行します。止まると、「デバッグ」ビューに **コールスタック** が表示されます。コールスタックは、「今どのメソッドの中にいて、どこから呼ばれてきたか」の一覧です。**いちばん上が今いる場所** で、下に行くほど、呼び出した側になります。
3. **自分のパッケージ（`com.example…`）のクラスの行だけ** を、上から読みます。行をクリックすると、そのときのコードと変数の値が表示されます。

{% include screenshot.html src="phase3/day11-call-stack.png" width="640" alt="デバッグ・ビューのコールスタック。上から順に、InMemoryTaskRepository.findUnfinishedTitles()、TaskService.summary()、10 collapsed frames、ExecutionTimeLoggingAspect.logExecutionTime、14 collapsed frames、Main.main と並び、自分で書いたクラスの4行に枠が付いている" caption="「デバッグ」ビューのコールスタック。枠の行が自分のコード" %}

最近のEclipseでは、SpringやJavaの中の行が、`14 collapsed frames`（たたまれた14行）のように1行にまとめられることがあります。どこまでたたまれるかは、Eclipseのバージョンや設定で変わります。たたまれている行も、そのまま並んでいるSpringやJavaの行も、読み飛ばして構いません。

ただ、一度だけ、その中を見てください（たたまれていれば、左の三角を押して開きます）。`TaskService$$SpringCGLIB$$0` のようなクラスが見つかります。パッケージは `com.example…` ですが、自分で書いたコードではなく、Springが実行時に作ったものです。下の画像では、いちばん下にあります。これが、2.2節「AOP」で「代理のクラス（プロキシ）」と呼んでいたものの **実物** です。Day14で使う `@Transactional` では、ここに `TransactionInterceptor`（トランザクションを始めて、コミットかロールバックをするクラス）も見えます。

{% include screenshot.html src="phase3/day11-call-stack-open.png" width="697" alt="14 collapsed frames を開いたところ。Method.invoke や ReflectiveMethodInvocation.proceed など Java と Spring の行が並び、いちばん下の TaskService$$SpringCGLIB$$0.summary() に枠が付いている" caption="「14 collapsed frames」を開いたところ。いちばん下に代理のクラスがある" %}

#### ステップインしたいときは、ステップ・フィルターを使う

**ステップ・フィルター** は、「ここに書いたパッケージのクラスでは止まらない」という設定です。使うと、ステップイン（`F5`）でSpringの中を通り抜けて、次の自分のコードで止まります。最初に1回だけ、次のように設定します（画像の番号は、手順の番号です）。

1. メニューの「ウィンドウ」→「設定」を開き、左の一覧で「Java」→「デバッグ」→「ステップ・フィルター」を選びます（Macでは、「設定」はメニューバーの「Eclipse」の中にあります）。
2. 「ステップ・フィルターの使用」にチェックを入れます。
3. 「すべて選択」を押します。最初から一覧にある `java.*`、`jdk.*`、`sun.*` などにチェックが入ります。
4. 「フィルターの追加」を押し、次の3つを1つずつ足します。出てきた画面に入力して「OK」を押します。

   - `org.*`：Spring（`org.springframework`）、MyBatis（`org.apache.ibatis`、`org.mybatis`）、Tomcat、TERASOLUNAの共通ライブラリなど
   - `ch.qos.*`：ログを出すライブラリ（Logback）
   - `jakarta.*`：Servletなど

   {% include screenshot.html src="phase3/day11-add-filter.png" width="499" alt="「フィルターの追加」を押すと出る画面。型フィルター名の欄に org.* と入力してある" caption="「フィルターの追加」で出る画面に、<code>org.*</code> を入れたところ" %}

5. 下の方の「フィルターをステップ・スルー」にチェックが入っていることを確かめます。これが入っていると、除いたクラスを通り抜けて、その先の自分のコードで止まります。
6. 「適用して閉じる」を押します。

{% include screenshot.html src="phase3/day11-step-filter.png" width="764" alt="ステップ・フィルターの設定画面。2 ステップ・フィルターの使用、3 すべて選択、4 フィルターの追加、5 フィルターをステップ・スルー、6 適用して閉じる、に枠と番号が付いている。一覧には、足した ch.qos.*、jakarta.*、org.* を含めて、すべてにチェックが入っている" caption="設定が終わったところ（「適用して閉じる」を押す前）" %}

オンとオフは、`Shift + F5`（ステップ・フィルターの使用）で切り替えられます。デバッグ中のツールバーにも同じ名前のボタンがあり、押された状態ならオンです。

{% include screenshot.html src="phase3/day11-toggle-button.png" width="382" alt="ツールバーの「ステップ・フィルターの使用」のボタンに枠が付いている。押された状態で、マウスを合わせると「ステップ・フィルターの使用(F) (Shift+F5)」と表示される" caption="ツールバーの「ステップ・フィルターの使用」。背景が灰色になっていればオン" %}

> `org.*` は「`org` で始まるパッケージ全部」という意味です。このカリキュラムのコードは `com.example` なので困りませんが、仕事で自分たちのコードが `org.` で始まるときは、`org.springframework.*` のように細かく分けて足してください。自分たちのコードまで除くと、そこで止まらなくなります。

#### スタックトレースの読み方

例外が起きたときにコンソールに出る **スタックトレース** も、コールスタックと同じ並びです。いちばん上が、例外が起きた場所です。読み方も同じで、**フレームワークの行は飛ばし、自分のパッケージの行を見ます**。

```
Exception in thread "main" java.lang.NullPointerException: ... because "titles" is null
    at com.example.basics.task.TaskService.summary(TaskService.java:24)  ← まずここを見る
    at java.base/java.lang.reflect.Method.invoke(Method.java:580)
    at org.springframework.aop.support.AopUtils.invokeJoinpoint...
    ...（SpringやJavaの行が続く。読み飛ばす）
    at com.example.basics.Main.main(Main.java:16)
```

（長い行と、途中の行を省いています。）この例では、`TaskService.java` の24行目で、`titles` が `null` だったと分かります。

`Caused by:`（原因）があるときは、**いちばん下の `Caused by:`** を先に読みます。Springは、起きた例外を別の例外で包んで投げ直すことが多く、いちばん下が大もとの原因だからです。次は、`InMemoryTaskRepository` に `@Repository` を付け忘れたときの例です。

```
Exception in thread "main" ...UnsatisfiedDependencyException:
    Error creating bean with name 'taskService' ...
    at ...
Caused by: ...NoSuchBeanDefinitionException:
    No qualifying bean of type 'com.example.basics.task.TaskRepository' available: ...
    at ...
```

（クラス名の前のパッケージ名などを省き、長い行を折り返しています。）いちばん下の `Caused by:` から、「`TaskRepository` の型のBeanが見つからない」ことが原因だと分かります。

読み終えたら、[演習4「処理を追う」](#演習4-処理を追う難易度基本)に戻ります。

---

## 実践課題（演習）

### 演習1: HTTPのやり取りを見る（難易度：基本）

#### 課題

この教材のページを使って、ブラウザとサーバのやり取りを実際に見てみます。

**手順A：ブラウザの開発者ツール**

1. Google ChromeかMicrosoft Edgeで、この教材のトップページを開きます。
2. `F12` キー（Macは `Command + Option + I`）を押して、開発者ツールを開きます。
3. 上のタブから「ネットワーク」（Network）を選びます。
4. 「ネットワーク」の上のほうにある **「キャッシュを無効化」（Disable cache）にチェックを入れます**。ブラウザによっては「キャッシュを無効にする」と表示されます。チェックがある間は、ブラウザが前に保存した中身（キャッシュ）を使わず、毎回サーバからもらい直します。開発者ツールを開いている間だけ効きます。
5. ページを再読み込み（`F5`）します。読み込まれたファイルの一覧が表示されます。
6. 一覧から、ページ本体の行をクリックします。ページ本体は、「タイプ」（Type）が `document` の行で、ふつうはいちばん上にあります。「ステータス」（Status）が `200` になっていることを確かめます。
7. 右に出る「ヘッダー」（Headers）タブを見ます。「レスポンス ヘッダー」（Response Headers）の中に、`Content-Type` があります。
8. 次の表を埋めてください。

   | 確認すること | 結果 |
   |---|---|
   | リクエストのメソッド（Request Method） | |
   | ステータスコード（Status Code） | |
   | レスポンスヘッダの `Content-Type` | |
   | ページのほかに読み込まれたファイルの種類（CSS、画像など） | |

9. 表を埋めたら、**「キャッシュを無効化」のチェックを外して、元に戻します**（付けたままだと、ほかのページを見るときも毎回もらい直すので、表示が遅くなります）。
10. アドレス欄で、URLの最後に `no-such-page` と付けて、存在しないページを開きます。ステータスコードはいくつになりましたか。

**手順B：curl コマンド**

`curl` は、コマンドでHTTPのリクエストを送るツールです。Windows 10以降とMacには、最初から入っています。

1. コマンドプロンプト（Macはターミナル）を開きます。
2. 次のコマンドを実行します（`-i` は「レスポンスのヘッダも表示する」という指定です）。教材のトップページのURLに置き換えてください。

   ```
   curl -i https://（教材のトップページのURL）
   ```

3. 表示された内容の、どこが「ステータス行」「ヘッダ」「ボディ」か、区切りを確認してください。

**考えてみよう**

- 「キャッシュを無効化」のチェックを外したまま、教材のトップページに戻って、もう一度再読み込みしてみます。ステータスコードが `304` になったファイルはありましたか。`304` は何を意味しますか（ブラウザやタイミングによっては、`304` が出ないこともあります。出なくてもかまいません）。
- この教材のページを見るのに、ログインは必要ありません。レスポンスに `Set-Cookie` はありましたか。ないとしたら、それはなぜだと思いますか。

### 演習2: DIコンテナで部品を組み立てる（難易度：基本）

#### 課題

「未完了のタスクの件数を表示する」小さなプログラムを、Springの DIコンテナを使って作ります。Webアプリではなく、ふつうの `main` メソッドから動かすプログラムです。

クラスの関係は次のとおりです。

{% include figure.html src="phase3/task-classes.svg" alt="Main は、DIコンテナから TaskService を取り出す。TaskService は、コンストラクタで TaskRepository（インタフェース）を受け取る。InMemoryTaskRepository は、TaskRepository を実装したクラス。" caption="演習2のクラスの関係" %}

#### プロジェクトの作り方

1. 提出用のリポジトリ（Phase0 で clone したフォルダ。`day11` ブランチにしておく）の一番上に、`spring-basics` フォルダを作ります。リポジトリの外に作ると、プッシュしても提出されません。
2. `spring-basics` フォルダに、次の `pom.xml` を作ります（このファイルは完成版です。そのまま使ってください）。

   <div class="paste-code" markdown="1">
   <details markdown="1">
   <summary>貼り付け用：spring-basics フォルダの pom.xml</summary>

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

   </details>
   </div>

3. コマンドプロンプトで `spring-basics` フォルダに移動し、ソースとテストを置くフォルダを作ります。先に作っておくと、次のインポートで Eclipse がソースのフォルダとして認識します。

   ```
   cd /d C:\work\training\spring-basics
   mkdir src\main\java
   mkdir src\test\java
   ```

   Macでは、`cd ~/work/training/spring-basics` のあとに `mkdir -p src/main/java src/test/java` を実行します。

4. Eclipseのメニューで「ファイル」→「インポート」→「Maven」→「既存 Maven プロジェクト」を選び、ルート・ディレクトリーに `spring-basics` フォルダを指定して「完了」を押します。Mavenが必要なライブラリをダウンロードします（初回は数分かかります）。
5. `src/main/java` の下に、パッケージ `com.example.basics` と `com.example.basics.task` を作ります（`src/main/java` を右クリック →「新規」→「パッケージ」）。

> **用語解説：Maven と pom.xml**
> `pom.xml` は、「このプロジェクトはJava 21で、Springのこのバージョンを使う」といった情報を書くファイルです。Mavenはこれを読んで、必要なライブラリ（jarファイル）をインターネットから自動でダウンロードします。ライブラリを手で探して入れる必要はありません。

#### 雛形コード

次の5つのファイルを作り、`// TODO:` の部分を埋めてください。

> **埋め終わるまでは、Eclipse に赤い印（エラー）が出ていて正常です。** 例えば `TaskService` は、フィールドに値を入れるコンストラクタを書くまでコンパイルできません。途中では動かせないので、5つのファイルとテストがそろってから、下の「動かし方」に進んでください。全部埋めても赤い印が残るときは、その行のエラーの文を読んで直します。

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

`Main` が `未完了のタスクは 3 件です` と表示し、JUnit のテストが2つとも成功したら、演習3に進みます。

#### 実装ヒント

1. `@Repository`・`@Service` は `org.springframework.stereotype` パッケージ、`@Configuration`・`@ComponentScan` は `org.springframework.context.annotation` パッケージにあります。Eclipseでは、アノテーション名を書いて `Ctrl + Shift + O` を押すと、import が自動で入ります。
2. `@ComponentScan` に何も指定しないと、そのクラスがあるパッケージ（`com.example.basics`）とその下のパッケージが探されます。
3. `NoSuchBeanDefinitionException` というエラーが出たら、「その型のBeanが見つからない」という意味です。アノテーションの付け忘れか、`@ComponentScan` の範囲の外にクラスを置いていないか確認します。
4. 使い方が分からないメソッドは、次のように調べます。
   - `List.of`：同じ演習の `TaskServiceTest` で使っています。`() -> List.of("A", "B")` を渡したテストは「2 件」、`() -> List.of()` を渡したテストは「0 件」を期待しています。ここから、`( )` の中にカンマで並べた値が入った `List` が返る、と読めます。
   - `context.getBean`：`Main` で `context.getB` まで打つと、候補の一覧が出ます（出ないときは `Ctrl + Space`。キーが効かないときは、メニューの「編集」→「コンテンツ・アシスト」）。候補を上下の矢印キーで選ぶと、横にメソッドの説明が出ます。`getBean(Class<T> requiredType) : T` のように、**クラスを引数に取り、そのクラスの型で返す** ものを選びます。クラスは `TaskService.class` の形で渡します。
5. 期待した表示にならないとき（`null` と表示される、何も表示されない、`NullPointerException` が出る）は、`// TODO:` の箇所を上から見直します。仮に書いてあった `return null;` が残っていないか、`summary()` の結果を表示する行や、コンストラクタでフィールドに入れる行を書き忘れていないかを確かめます。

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

1. ポイントカットの式は、`@Around` の `( )` の中に、**式全体を半角のダブルクォート（`"`）で囲んだ、Java の文字列** として書きます。形は次のとおりです。

   ```java
   @Around("execution(...)")
   ```

   ここの `...`（点3つ）は説明のための省略で、このままでは動きません。`...` のところに、対象のメソッドを指定する式を自分で組み立てて入れます。式は `execution(戻り値の型 パッケージ.クラス.メソッド(引数))` の形です。`*` は「なんでも」、引数の `(..)`（点2つ）は「引数がいくつでも」という意味です。
2. `joinPoint.proceed()` が、本来のメソッドの呼び出しです。これを呼ばないと、`summary()` の処理そのものが実行されません。
3. `@Around` のメソッドが `finally` で時間を表示しているので、本来のメソッドが例外を投げたときも時間が表示されます。

**考えてみよう**

- 最後の行のクラス名が `TaskService` ではなく `TaskService$$SpringCGLIB$$0` になっているのは、なぜですか（2.2「AOP」の「代理のクラス」を読み返してください）。
- `[AOP] …` の行が、`未完了のタスクは 3 件です` より **前** に表示されるのは、なぜですか。

### 演習4: 処理を追う（難易度：基本）

#### 課題

まず、[2.4節「処理の追い方」](#24-処理の追い方)に戻って読みます。設定や操作は、下の手順に出てきたところで行います。

演習3まで終わったプロジェクト `spring-basics` を使って、2.4節「処理の追い方」の手順を試します。コードは変えません。`spring-basics` フォルダに `debug-notes.md` を作り、次の内容を写して、分かったことを書き込んでください。

```
# 処理の追い方の記録

## 手順A：コールスタックにあった、自分のパッケージのクラスとメソッド（上から順に）
1.
2.
3.
4.

代理のクラスの名前：

## 手順B：Main の taskService.summary() の行から、F5 を1回押したときに止まった場所
- ステップ・フィルターがオン：
- ステップ・フィルターがオフ：
```

**手順A：行き先で止めて、コールスタックを読む**

1. `TaskService` の `summary()` を開き、`findUnfinishedTitles` にカーソルを置いて `Ctrl + T` を押します。一覧から `InMemoryTaskRepository` を選び、`Enter` を押します。
2. 飛んだ先の `findUnfinishedTitles()` の、`return` の行にブレークポイントを置きます。
3. `Main.java` を右クリック →「デバッグ」→「Java アプリケーション」を選びます。パースペクティブ（画面の並び）を切り替えるか聞かれたら、「切り替え」を押します。
4. 止まったら、「デバッグ」ビューのコールスタックから、自分のパッケージのクラスの行を上から順に記録します。名前に `$$` が付いた行があっても、ここには入れません（次の5で記録します）。
5. `ExecutionTimeLoggingAspect` と `Main` の間から、名前に `$$` が付いた代理のクラスを探し、「代理のクラスの名前」に記録します。見当たらないときは、その間にある `… collapsed frames` の行を、左の三角を押して開きます。
6. `F8`（再開）を押して、プログラムを最後まで動かします。

**手順B：ステップ・フィルターのオンとオフを比べる**

1. 2.4節の「ステップインしたいときは、ステップ・フィルターを使う」のとおりに設定します。
2. 手順Aのブレークポイントを消し（もう一度ダブルクリック）、`Main` の `System.out.println(taskService.summary());` の行にブレークポイントを置きます。
3. `Main` をデバッグ実行し、止まったら `F5`（ステップイン）を1回押します。どのクラスのどのメソッドで止まったかを記録します。
4. 続けて `F5` を何回か押し、`TaskService.summary()`、`InMemoryTaskRepository.findUnfinishedTitles()` と、自分のコードだけを進むことを確かめます。終わったら `F8` を押します。
5. `Shift + F5` でステップ・フィルターをオフにして、3をもう一度行います。`F5` をさらに何回か押すと、どうなりますか。確かめたら `F8` を押します。
6. `Shift + F5` でオンに戻し、ブレークポイントを消します。

#### 確認

- 手順Aで、自分で書いたクラスの行が4つと、代理のクラスが1つ見つかっている
- 手順Bで、オンとオフで違う場所に止まっている

終わったら、`spring-basics/debug-notes.md` をコミットしてプッシュします。

#### ヒント

1. `Ctrl + T` の一覧に `() -> {...}` という行が出ることがあります。`TaskServiceTest` で、ラムダ式で作ったテスト用の部品です。ここでは選びません。
2. SpringやJavaの行がたたまれずに並んでいるときは、その中から自分のパッケージの行を探してください。
3. オンとオフで同じ場所に止まるときは、`Shift + F5` で切り替わっているかを、ツールバーの「ステップ・フィルターの使用」のボタンで確かめます。

**考えてみよう**

- `TaskService.summary()` の `taskRepository.findUnfinishedTitles()` の行でステップインすると、ステップ・フィルターがオフでも、Springの中に入らずに `InMemoryTaskRepository` に着きます。`Main` から `TaskService` を呼ぶときと、何が違うのでしょうか（演習3のポイントカットの式を読み返してください）。

### 演習5: Cookieとセッションの確認問題（難易度：基本）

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
| コールスタック | 今いるメソッドと、そこまでの呼び出し元の一覧。いちばん上が今いる場所 |
| ステップ・フィルター | ステップインのときに、指定したパッケージのクラスで止まらないようにするEclipseの設定 |

### Day12以降とのつながり

- Day12：Tomcatの上で、TERASOLUNAのブランクプロジェクト（Spring MVCのアプリの雛形）を動かします。
- Day13〜15：`TodoRepository`（`@Repository` の代わりにMyBatisがBeanを作る）、`TodoService`（`@Service`）、`TodoController`（`@Controller`）を作り、DIコンテナでつなぎます。
- Day14：`@Transactional`（AOPで動く）を使います。
- Day13〜15：処理を追うときは、2.4節「処理の追い方」の手順を使います。Repository・Service・Controllerのそれぞれで、どこを見ればよいかを、各Dayで説明します。
- Day16：Spring Securityで、ログイン・セッション・CSRF対策を行います。
