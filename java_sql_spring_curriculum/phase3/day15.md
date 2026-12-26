---
layout: default
title: "Day 15: アプリケーション層（Controller、Form、入力チェック、JSP）"
---
# Day 15: アプリケーション層（Controller、Form、入力チェック、JSP）

## 学習の目的と背景

Day13・14 で、データベースを読み書きする Repository と、業務ルールを守る Service ができました。今日は、いちばん上の **アプリケーション層** を作り、ブラウザから ToDo を操作できるようにします。

**今日の終わりには、Todoアプリ チュートリアルのアプリが完成します。** ブラウザで ToDo を作成・完了・削除できるようになります。

| 作るもの | 役割 |
|---|---|
| `TodoForm` | 画面から送られてくる入力値を入れるクラス。入力チェックのルールも書く |
| `TodoMapper` | `TodoForm` の値を `Todo` に詰め替える（MapStruct） |
| `TodoController` | リクエストを受け取り、入力チェックをして Service を呼び、表示する画面を決める |
| `todo/list.jsp` | ToDo 一覧と、作成・完了・削除のボタンがある画面 |
| `TodoControllerTest` | ブラウザからの操作をまねて、Controller から画面までを確かめるテスト |

**前提**

- Day14 の演習が終わっていること（`TodoService`、`TodoServiceImpl`）
- Day11 の HTTP（GET と POST、リダイレクト、ステータスコード）と Spring MVC の流れ
- 今日の作業用のブランチ（`day15`）を作っておくこと（前の日のプルリクエストがまだマージされていないときは、[Gitによる資産管理](../phase0/git.md)の「8.2 前の日のレビューを待っているときの始め方」の手順で作ります）

---

## 1. 作る画面と URL

| HTTPメソッド | URL | 処理 | 結果 |
|---|---|---|---|
| GET | `/todo/list` | 一覧を表示 | `todo/list.jsp` を表示 |
| POST | `/todo/create` | ToDo を作成（`todoTitle` を送る） | 成功：`/todo/list` へリダイレクト。入力エラー・業務エラー：一覧画面にメッセージを出す |
| POST | `/todo/finish` | 完了にする（`todoId` を送る） | 同上 |
| POST | `/todo/delete` | 削除する（`todoId` を送る） | 同上 |

ブラウザでは、アプリ名（コンテキストパス）を付けて `http://localhost:8080/todo/todo/list` で開きます。

## 2. Controller

```java
@Controller                       // Controller の Bean にする
@RequestMapping("todo")           // このクラスのメソッドは、すべて /todo の下の URL
public class TodoController {

    private final TodoService todoService;     // コンストラクタで受け取る（DI）

    @GetMapping("list")            // GET /todo/list
    public String list(Model model) {
        Collection<Todo> todos = todoService.findAll();
        model.addAttribute("todos", todos);    // JSP に渡す値を Model に入れる
        return "todo/list";                    // 表示する JSP（/WEB-INF/views/todo/list.jsp）
    }
}
```

- `@GetMapping`・`@PostMapping` で、どのメソッド・どの URL のリクエストを受け付けるかを決めます。
- 引数に `Model` を書くと、Spring MVC が渡してくれます。`model.addAttribute("名前", 値)` で入れた値は、JSP で `${名前}` として使えます。
- 戻り値の文字列が、表示する JSP の名前です。`"redirect:/todo/list"` のように `redirect:` を付けると、リダイレクト（ブラウザに「このURLを開き直して」と頼む 302 のレスポンス）になります。

> **処理の追い方：入口は Controller のメソッド**
>
> 「この画面のこのボタンを押すと、何が動くのか」を調べるときは、URL に合う Controller のメソッドから始めます。例えば `POST /todo/create` なら、`TodoController` の、`@PostMapping("create")` が付いたメソッドです。
>
> - そのメソッドの最初の行にブレークポイントを置き、「サーバー」ビューで Tomcat を右クリック →「デバッグ」で起動して、画面のボタンを押します。止まったら「変数」ビューで、引数の Form（次の3節「Form と入力チェック」で作ります）に、画面から送られてきた値が入っているのを確かめられます。
> - 「開始」で起動した Tomcat では、ブレークポイントで止まりません。動いていたら「停止」を押してから、「デバッグ」で起動し直します。war ファイルを置いて `startup.bat` で動かしているときは、下の「war ファイルで動かしているとき」を見てください。
> - コールスタックで `TodoController` より下（呼び出した側）に、`DispatcherServlet` があります（見当たらなければ、`… collapsed frames` の行を開きます）。Day11 の2.3節「Spring MVCの流れ」で見た、すべてのリクエストの受付です。
> - その先の Service を見たいときは、`Ctrl + T`（Mac は `Command + T`）で `TodoServiceImpl` に飛び、そこで止めます。
>
> 手順とステップ・フィルターの設定は、[Day11 の2.4節「処理の追い方」](day11#24-処理の追い方) にあります。
>
> **war ファイルで動かしているとき**（Day12 の演習4「Tomcat で起動する」の、Eclipse でうまく起動できないときの方法）は、Tomcat をデバッグ用に起動して、Eclipse からつなぎます。
>
> 1. `shutdown.bat` で Tomcat を止めます。コードを変えていたら、`mvn package` で作り直した `todo.war` を `webapps` に置き直します（war とソースコードがずれていると、違う行で止まります）。
> 2. Tomcat の `bin` フォルダで、`startup.bat` の代わりに `catalina.bat jpda start`（Mac は `./catalina.sh jpda start`）を実行します。デバッガからの接続を、ポート 8000 で待つようになります。
> 3. Eclipse のメニューの「実行」→「デバッグ構成」を開き、「リモート Java アプリケーション」をダブルクリックします。プロジェクトに `todo`、ホストに `localhost`、ポートに `8000` を指定して、「デバッグ」を押します。
> 4. あとは同じです。ブレークポイントを置いて、画面のボタンを押します。終わったら、`shutdown.bat`（Mac は `./shutdown.sh`）で Tomcat を止めます。

## 3. Form と入力チェック

### 3.1 Form

**Form** は、画面から送られてきた値を入れるクラスです。ブラウザから `todoTitle=牛乳を買う` が送られてくると、Spring MVC が `TodoForm` の `setTodoTitle("牛乳を買う")` を呼んで値を入れてくれます（**バインド**）。

送られてくる値は、POST で送られるフォームの値でも、GET の URL（`?todoTitle=…`）でも、名前が同じフィールドに入ります。Form に置いたフィールドは、画面に入力欄がなくても、利用者が URL やブラウザの開発者ツール（Day11 演習1）で値を送れば入ります。逆に、Form にない名前の値は無視されます。そのため、画面から受け取ってはいけない値は、Form に置きません。

**例**：Phase2 で使った従業員（`employees`）のデータを、従業員が自分で直す画面を考えます。画面にあるのは、メールアドレスの入力欄だけです。Form を次のように作ったとします。

```java
public class ProfileForm {
    /** メールアドレス。画面に入力欄がある。 */
    private String email;
    /** 給与。画面に入力欄はない。 */
    private Integer salary;
    // getter・setter は省略
}
```

画面に給与の入力欄がなくても、利用者が開発者ツールで `salary` の入力欄を足して `email=taro@example.com&salary=9999999` を送れば、`salary` にも 9999999 が入ります。この Form の値をそのまま保存する作りなら、従業員が自分の給与を書き換えられてしまいます。`ProfileForm` に `salary` を置かなければ、`salary=9999999` は入れる先がないので無視されます（エラーにもなりません）。

Form とドメイン層の `Todo` は、別のクラスにします。`Todo` には ID や作成日時など、画面から受け取ってはいけない項目があるからです。

### 3.2 Bean Validation（入力チェック）

Form のフィールドに **アノテーション** を付けて、入力チェックのルールを書きます。

| アノテーション | チェックの内容 |
|---|---|
| `@NotNull` | `null` でない（送られてきている） |
| `@NotEmpty` | `null` でも空文字でもない |
| `@Size(min = 1, max = 30)` | 文字数が1〜30 |

Controller の引数で、Form の前に **`@Validated`** を付けると、Spring MVC がチェックを実行し、結果を直後の引数 **`BindingResult`** に入れます。

```java
@PostMapping("create")
public String create(@Validated TodoForm todoForm, BindingResult bindingResult, Model model) {
    if (bindingResult.hasErrors()) {      // チェックに引っかかったら
        return list(model);               // 一覧画面をもう一度表示する（エラーメッセージ付き）
    }
    ...
}
```

> `BindingResult` は、必ず Form の **すぐ後ろ** の引数に書きます。間に別の引数があると、チェックの結果を受け取れず、エラーの画面になります。

### 3.3 グループで、チェックするルールを切り替える

Todoチュートリアルでは、作成・完了・削除の3つの処理で、同じ `TodoForm` を使います。でも、チェックしたい項目はそれぞれ違います。

| 処理 | 送られてくる値 | チェックしたいこと |
|---|---|---|
| 作成 | `todoTitle` | タイトルが1〜30文字 |
| 完了・削除 | `todoId` | ID が空でない |

そこで、入力チェックの **グループ** を使います。グループは、中身のない **インタフェース** を「名札」として使う仕組みです。

```java
public class TodoForm implements Serializable {

    public static interface TodoCreate { }      // 作成のときのグループ
    public static interface TodoFinish { }      // 完了のときのグループ

    @NotEmpty(groups = { TodoFinish.class })    // 完了のときだけチェック
    private String todoId;

    @Size(min = 1, max = 30, groups = { TodoCreate.class })   // 作成のときだけチェック
    private String todoTitle;
}
```

Controller では、`@Validated` にどのグループでチェックするかを書きます。

```java
public String create(@Validated({ Default.class, TodoCreate.class }) TodoForm todoForm, ...)
```

`Default.class`（`jakarta.validation.groups.Default`）は、「グループを指定していないルール」のことです。一緒に書いておくと、あとでグループなしのルールを足したときにも、チェックされるようになります。

## 4. 業務エラーと、見つからないときの扱い

Service が投げた例外は、Controller で次のように扱います。

| 例外 | 扱い |
|---|---|
| `BusinessException`（B01・B02） | Controller で `catch` し、例外に入っている `ResultMessages` を Model に入れて、一覧画面をもう一度表示する |
| `ResourceNotFoundException`（ID の ToDo がない） | Controller では `catch` しない。ブランクプロジェクトの設定（`SpringMvcConfig` の `SystemExceptionResolver`）が、「見つかりません」のエラー画面（404）を表示する |

```java
try {
    todoService.create(todo);
} catch (BusinessException e) {
    model.addAttribute(e.getResultMessages());   // 名前を省略すると "resultMessages" という名前で入る
    return list(model);
}
```

## 5. PRG パターン

データを変える POST の処理が成功したら、画面を直接表示せずに、**リダイレクト** で一覧画面（GET）に移ります。これを **PRG パターン**（Post → Redirect → Get）といいます。

リダイレクトするのは、**同じ POST がもう一度送られるのを防ぐため** です。もう一度送られると何が困るのかは、リクエストを「サーバへの頼みごと」と考えると分かります。

- `POST /todo/create` は、「ToDo を **1件作って**」という頼みごとです。もう一度届くと、サーバは **もう1件作ります**。利用者がもう1件ほしいのか、画面を再読み込みしただけなのかは、サーバには分かりません。
- `GET /todo/list` は、「一覧を **見せて**」という頼みごとです。何度届いても、データは変わりません。

ToDo なら、余分な1件を消せば済みます。でも、これが「商品を注文する」「代金を支払う」の POST だったら、画面を再読み込みしただけなのに、注文や支払いが2回になってしまいます。

ブラウザの再読み込み（F5）は、**今の画面を開くために最後に送ったリクエストを、もう一度送る** 操作です。そこで、POST のあとにリダイレクトして、一覧画面を GET で開いた形にしておきます。

{% include figure.html src="phase3/prg.svg" alt="左は、リダイレクトしない場合。①ブラウザが POST /todo/create（「1件作って」）を送り、ToDo が1件できる。②サーバは 200 で一覧画面を返す。一覧画面を開くために最後に送ったのは POST なので、再読み込み（F5）をすると、③同じ POST /todo/create がもう一度送られ、ToDo が2件になる。④200 で一覧画面が返る。右は、PRG の場合。①ブラウザが POST /todo/create を送り、ToDo が1件できる。②サーバは 302（/todo/list へ）を返す。③ブラウザが GET /todo/list（「一覧を見せて」）を送る。④サーバは 200 で一覧画面を返す。一覧画面を開くために最後に送ったのは GET なので、再読み込みをすると、⑤GET /todo/list がもう一度送られ、ToDo は1件のまま。⑥200 で一覧画面が返る。" caption="作成のあとに再読み込みすると：リダイレクトしない場合は POST が、PRG の場合は GET が、もう一度送られる" %}

リダイレクトしないで一覧画面を直接表示すると、利用者には次のことが起きます。

- **再読み込み（F5）をすると、二重に作成される**：ブラウザが「フォームを再送信しますか」と聞いてきます（文言はブラウザによって違います）。何のことか分からないまま「はい」を押すと、同じ POST がもう一度送られ、同じ ToDo が2件になります。
- **「戻る」「進む」でその画面に戻ったときも、二重に作成されることがある**：前の画面をそのまま出すだけのブラウザもあれば、同じ POST をもう一度送ろうとするブラウザもあります。どちらになるかは、ブラウザやアプリの設定で変わります。
- **一覧が表示されているのに、アドレス欄の URL は `/todo/create` のまま**：この URL をブックマークしたり、人に伝えたりしても、一覧は開けません。開くと GET が送られますが、`/todo/create` は POST しか受け付けないので、エラー（405）になります。

リダイレクトすると Model の値は消えてしまうので、「作成しました」のような成功メッセージは **フラッシュ属性** で渡します。フラッシュ属性は、リダイレクトの次のリクエストまでだけ、セッションに一時的に保存される値です。

```java
public String create(..., RedirectAttributes attributes) {
    ...
    attributes.addFlashAttribute(ResultMessages.success().add(
            ResultMessage.fromText("Created successfully!")));
    return "redirect:/todo/list";
}
```

> 入力エラー・業務エラーのときは、リダイレクトせずに一覧画面をそのまま表示します。入力した値とエラーメッセージを、画面に残すためです。このときに再読み込みすると、同じ POST がもう一度送られますが、同じエラーがもう一度出るだけで、データは変わりません（業務エラーは、原因が残っている間）。

## 6. MapStruct で Form を Todo に詰め替える

`TodoForm` の値を `Todo` に入れる処理は、`todo.setTodoTitle(form.getTodoTitle());` のように手で書くこともできますが、項目が増えると大変です。**MapStruct** を使うと、インタフェースを書くだけで、同じ名前のフィールドどうしの詰め替えのクラスを、**コンパイルのときに自動で作って** くれます。

```java
@Mapper                                          // MapStruct の Mapper
public interface TodoMapper {

    @Mapping(target = "createdAt", ignore = true)   // TodoForm にない項目は「詰め替えない」と明示する
    @Mapping(target = "finished", ignore = true)
    Todo map(TodoForm form);
}
```

ブランクプロジェクトの `pom.xml` には、MapStruct が自動で作るクラスを DI コンテナの Bean にする設定（`-Amapstruct.defaultComponentModel=spring`）が入っているので、Controller のコンストラクタで `TodoMapper` を受け取れます。

> 自動で作られたクラスは `target/generated-sources/annotations` の下にあります（`TodoMapperImpl.java`）。中を見ると、`setTodoTitle(form.getTodoTitle())` のようなコードが書かれています。

> **Eclipse でも作られているか確かめる**：演習2で `TodoMapper` を作ったら、Eclipse が `TodoMapperImpl.java` を作れることを確かめます。`mvn test` などを実行したことがあると、Maven が作った同じ名前のファイルが残っていて、Eclipse が作っていなくてもあるように見えるので、いったん消してから作り直させます。
>
> 1. プロジェクトを右クリック →「プロパティ」→「Java コンパイラー」→「注釈処理」を開き、「注釈処理を使用可能にする」にチェックが入っていることを確かめます。入っていないときは、Eclipse の注釈処理の設定が初期設定（「構成/実行しない」）のままです。Day12 の演習1の手順3のとおりに「ウィンドウ」→「設定」→「Maven」→「注釈処理」で「JDT APT を自動的に構成する」を選び、プロジェクトを右クリック →「Maven」→「プロジェクトの更新」を実行します。
> 2. Tomcat が動いていれば止めます。プロジェクト・エクスプローラーで `target/generated-sources/annotations` の `com.example.todo.app.todo` の下に `TodoMapperImpl.java` があれば、右クリック →「削除」で消します。
> 3. メニューの「プロジェクト」→「クリーン」で `todo` プロジェクトを選び、「クリーン」を押します。右下の進み具合の表示が消えたら、`TodoMapperImpl.java` がもう一度できていることを確かめます。
>
> できていないまま進むと、`mvn test` は通っても、Eclipse の Tomcat で起動したとき（演習6）に `TodoMapper` が見つからないエラーになります。
>
> ここで初めて設定を変えた人は、プロジェクトのフォルダに `.factorypath` ができます。コミットする前に、Day12 の演習5「作業の保存」の手順1のとおりに、`.gitignore` に `.factorypath` が書かれていることを確かめます。

## 7. JSP

### 7.1 タグライブラリ

JSP では、HTML のタグのほかに、`<c:forEach>` のようなタグを使えます。こうしたタグを集めたものを **タグライブラリ** といいます。`:` の前の `c` を **接頭辞** といい、どのタグライブラリのものかを表します。

接頭辞は、`WEB-INF/views/common/include.jsp` で決まっています。ブランクプロジェクトでは、すべての JSP の先頭でこのファイルが読み込まれるので、自分で宣言を書かなくても使えます。たとえば `c` は、次の行で宣言されています。

```jsp
<%@ taglib uri="http://java.sun.com/jsp/jstl/core" prefix="c"%>
```

`include.jsp` で宣言されている接頭辞は、次の7つです。今日使うのは、`c`・`form`・`t`・`f` の4つです。

| 接頭辞 | 中身 | 使う日 |
|---|---|---|
| `c` | 繰り返しや条件分岐（JSTL） | 今日 |
| `form` | フォームと入力欄（Spring） | 今日 |
| `t` | メッセージやページ切り替えの表示（TERASOLUNA） | 今日 |
| `f` | `f:h()` などの **関数**（TERASOLUNA） | 今日 |
| `sec` | ログイン中の人の情報の表示など（Spring Security） | Day16 |
| `spring` | 日時の整形など（Spring） | Day18 |
| `fmt` | 日付や数値の整形（JSTL） | この教材では使わない |

今日使う書き方は、次のとおりです（`<c:if>` は Day16 から使います）。

| 書き方 | 意味 |
|---|---|
| `<c:forEach items="${todos}" var="todo">` | 一覧を1件ずつ繰り返す（JSTL） |
| `<c:choose>`・`<c:when test="…">`・`<c:otherwise>` | 条件で表示を切り替える（if 〜 else） |
| `<c:if test="…">` | 条件が正しいときだけ表示する（else はない） |
| `<form:form action="…" method="post" modelAttribute="todoForm">` | フォーム。`modelAttribute` の Form の値を入力欄に表示する |
| `<form:input path="todoTitle" />` | 入力欄。`path` は Form のフィールド名 |
| `<form:errors path="todoTitle" />` | そのフィールドの入力エラーのメッセージ |
| `<form:hidden path="todoId" value="…" />` | 画面に表示しない値（隠し項目）を送る |
| `<form:button>Create Todo</form:button>` | 送信ボタン。HTML の `<button type="submit">` になる |
| `<t:messagesPanel />` | `ResultMessages`（成功・業務エラーのメッセージ）を表示する（TERASOLUNA） |
| `${f:h(todo.todoTitle)}` | 値を **HTML エスケープ** して表示する（TERASOLUNA） |

`form:` の付く入力欄やボタンは、**`modelAttribute` を書いた `<form:form>` の中で使います。** どれも、`modelAttribute` で指定した Form を Model から探して動くためです。ボタンの `<form:button>` も同じです。`modelAttribute` のない `<form:form>` の中で使うと、Form が見つからず、画面を開いたときに 500 エラーになります。今日のフォームは、3つとも `modelAttribute="todoForm"` を書きます。

**`${…}`（EL 式）**

`${…}` は **EL 式**（Expression Language）といい、Model に入れた値を取り出して、その場所に埋め込む書き方です。

| 書き方 | 意味 |
|---|---|
| `${todos}` | Controller が `model.addAttribute("todos", …)` で入れた値 |
| `${todo.todoTitle}` | `todo.getTodoTitle()` の結果。フィールドを直接読むのではなく、ゲッターが呼ばれる |
| `${todo.finished}` | `todo.isFinished()` の結果（`boolean` のゲッターは `is` で始まる） |
| `${!todo.finished}` | `!` は「ではない」。未完了なら true |
| `${empty todos}` | 空か `null` なら true |
| `${todo.finished ? '完了' : '未完了'}` | Java の `? :` と同じ。条件で値を切り替える |

`<t:messagesPanel />` のような **タグ** は、それだけで書きます。`f:h()` は **関数** なので、`${f:h(todo.todoTitle)}` のように `${…}` の中で呼びます。`<f:h>` とは書けません。

### 7.2 XSS 対策：画面に出す値は必ず `f:h()` でエスケープする

利用者が入力した値を、そのまま HTML に埋め込むのは危険です。例えば、タイトルに `<script>alert('x')</script>` と入力されたとき、そのまま表示すると、ブラウザがそれを **プログラムとして実行** してしまいます。これを悪用する攻撃を **XSS**（クロスサイトスクリプティング）といいます。

`f:h()` は、`<` を `&lt;` のように変換（**エスケープ**）して、ただの文字として表示させます。**画面に出す値は、必ず `f:h()` で囲みます。**

### 7.3 CSRF 対策のトークン

ブランクプロジェクトの Spring Security は、最初から **CSRF 対策** が有効です。CSRF（クロスサイトリクエストフォージェリ）は、悪意のあるサイトに仕込んだフォームから、利用者のブラウザを使ってこのアプリに勝手に POST を送らせる攻撃です。

対策として、Spring Security はフォームに **CSRF トークン**（推測できない文字列）を埋め込み、POST のときにトークンが正しいかを確かめます。トークンがない・違う POST は `403 Forbidden` で拒否されます。

`<form:form>` を使えば、トークンの隠し項目（`_csrf`）が **自動で** 入ります。POST のフォームは、必ず `<form:form>` で書きます（普通の `<form>` タグで書くとトークンが入らず、403 になります）。

**GET では、トークンを確かめません。** GET は「何も変えない」ものとして扱われるからです（[Day11 の1.3節「HTTPリクエスト」](day11#13-httpリクエスト) の「大事な決まり」）。もし、データを変える操作を GET にすると、この対策が働きません。ほかのサイトに置かれたリンクを開いただけで、その操作が実行されてしまいます。リンクを開いたときには、ログイン中であることを示す Cookie（Day16 で使います）も一緒に送られるからです。だから、**データを変える操作は、必ず POST にします。**

## 8. 層ごとのテストのやり方と、選んだ理由

演習5「Controller をテストする」で、Repository（Day13）、Service（Day14）、Controller の3つの層のテストがそろいます。このうち、モックを使うのは Service のテストだけです。なぜでしょうか。

決め方は、**確かめたいもの以外で、用意が面倒なものをモックにする** です。層によって確かめたいものが違うので、モックにするものも変わります。

| | Repository | Service | Controller |
|---|---|---|---|
| 確かめたいこと | SQL が正しいか | 業務ルールの判定が正しいか | URL を受け取ってから画面を選ぶまでが、つながっているか |
| この教材のやり方 | 本物のデータベースで動かし、終わったら取り消す | Repository をモックにする | アプリと同じ設定で、Service もデータベースも本物につないで動かす |
| 選んだ理由 | SQL は、データベースで動かさないと正しいか分からない | 判定だけを見られる | 例外やセキュリティの設定まで含めて確かめられる |

### 8.1 ガイドラインに載っている、ほかのやり方

> **8.1〜8.3節は、演習5を終えてから読みます。** 演習5で作るテストのコードを使って説明するためです。初めて読むときは、上の表まで読んだら、[実践課題（演習）](#実践課題演習)に進んでください。

TERASOLUNA のガイドラインの「[レイヤごとのテスト実装](https://terasolunaorg.github.io/guideline/current/ja/UnitTest/ImplementsOfUnitTest/ImplementsOfTestByLayer.html)」には、ほかのやり方も載っています。ガイドラインも、載せているやり方は「一例」だと書いています。**この教材では、この節の理由で、太字の組み合わせにしています。**

| 層 | ガイドラインのやり方 | どんなやり方か | 向いている場面 |
|---|---|---|---|
| Repository | **Spring Test 標準機能のみ** | Spring に付いているテストの機能だけを使う | 用意するデータが少ない |
| | Spring Test DBUnit | 用意するデータと正しい結果を、Excel などのファイルに書く | 用意するデータや、確かめる行が多い |
| Service | **モックを利用** | Repository を偽物にする | 業務ルールの判定を確かめる |
| | 依存クラスを利用 | 本物の Repository とデータベースにつなぐ | データベースと組み合わせた動きを確かめる |
| Controller | **WebAppContextSetup** | アプリと同じ設定を全部読み込む | 例外やセキュリティの設定まで確かめる |
| | StandaloneSetup | Controller だけを取り出して、最小限の設定で動かす | URL や入力チェックなど、Controller 自身の動きだけを確かめる |
| | モックを利用 | StandaloneSetup の形で、Service も偽物にする | Service がまだできていない。用意しにくい場面を作りたい |

ガイドラインのコードは、`MockMvc` の代わりに `MockMvcTester` を使っています。どちらもリクエストをまねる道具で、結果の確かめ方の書き方が違うだけです。

### 8.2 選んだ理由

> この節も、演習5を終えてから、`WebTestSupport` のコードと見比べながら読みます。

**Repository**：モックにすると、SQL が動きません。列の名前や条件の間違いは、本物のデータベースで動かして初めて見つかります。DBUnit を使わないのは、この教材のテストではデータが数件で済み、道具の使い方を覚える手間のほうが大きいためです。

**Service**：理由は2つあります。

- 「未完了が5件」のような場面を、データを用意せずに、`when` の1行で作れます。
- 失敗したら、原因は Service かテストの書き方にあると分かります。データベースにつなぐと、SQL の間違いでも失敗します。

ただし、モックでは確かめられないこともあります。Day14 の演習4「テストが全部通っても、5件を守れるか」で見た、**2つの処理が重なったとき** の動きです。Day17 で使う `CreateRaceTest` は、Service を本物の Repository とデータベースにつないで、これを確かめます。「依存クラスを利用」に当たるやり方です。

**Controller**：このテストで見たいのは、次のような、Controller の外にある設定とのつながりです。

| 確かめたいこと | 働いている設定 |
|---|---|
| ID の ToDo がなければ、ステータスコードが 404 になる | `SpringMvcConfig` の `SystemExceptionResolver`（4節「業務エラーと、見つからないときの扱い」） |
| CSRF トークンのない POST は、403 になる | `SpringSecurityConfig`（7.3節「CSRF 対策のトークン」） |
| ログインしていなければ、ログイン画面へ移る（Day16） | `SpringSecurityConfig` |

StandaloneSetup では、この2つの設定は、そのままでは働きません。存在しない ID を送ると、404 にならずに例外がそのまま出てきます。CSRF トークンがなくても、Controller まで進みます。そこで、アプリと同じ設定を読み込む WebAppContextSetup を使います。演習5の `WebTestSupport` では、次の2つを続けて書いています。

- `webAppContextSetup(context)`：アプリと同じ Spring MVC の設定で動かします。`SystemExceptionResolver` も働きます。
- `.apply(springSecurity())`：Spring Security の確認を、Controller の前に入れます。これを書かないと、CSRF トークンのない POST も通ってしまいます。

### 8.3 Controller のテストでも、確かめていないこと

> この節も、演習5を終えてから読みます。読み終えたら、演習6「ブラウザで動かす」に進みます。

Controller のテストは、**JSP を動かしていません。** 確かめているのは、返す画面の名前（`view().name("todo/list")`）と、Model などに入れた値までです。JSP のタグや項目名を書き間違えても、テストは成功します。JSP は、演習6「ブラウザで動かす」のように、画面を開いて確かめます。

> **やり方の正解は、1つではありません。** 現場では、Controller のテストで Service をモックにすることも、Service のテストをデータベースにつないで行うこともあります。配属先では、プロジェクトの決まりに合わせてください。そのときも、「このテストは何を確かめていて、何を確かめていないか」を考えると、やり方が違っても読めます。

---

## 実践課題（演習）

ファイルはすべて、`src/main/java` の下のパッケージ `com.example.todo.app.todo`（JSP は `src/main/webapp/WEB-INF/views/todo`）に作ります。

### 演習1: Form を作る（難易度：基本）

#### 雛形コード：`TodoForm.java`

```java
package com.example.todo.app.todo;

import java.io.Serializable;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/**
 * ToDo一覧画面の入力値（Todoチュートリアルと同じ）。
 * 作成・完了・削除で同じ Form を使い、入力チェックはグループで切り替える。
 */
public class TodoForm implements Serializable {

    /** 作成のときだけチェックするグループ。 */
    public static interface TodoCreate {
    }

    // TODO: 完了のときだけチェックするグループ TodoFinish と、削除のときだけチェックするグループ TodoDelete を作る

    private static final long serialVersionUID = 1L;

    // TODO: 完了・削除のときに「空でない」ことをチェックする
    private String todoId;

    // TODO: 作成のときに「null でない」ことと「1〜30文字」であることをチェックする
    private String todoTitle;

    // TODO: 2つのフィールドのゲッターとセッターを作る
}
```

#### 確かめ方

`（リポジトリ）\todo` フォルダで `mvn compile` を実行し、`BUILD SUCCESS` になれば、次の演習に進みます。`ERROR` が出たら、表示されたファイル名と行番号を見て直します。動きは、演習5のテストと演習6のブラウザで確かめます。

### 演習2: Mapper を作る（難易度：基本）

#### 雛形コード：`TodoMapper.java`

```java
package com.example.todo.app.todo;

import org.mapstruct.Mapper;
import org.mapstruct.Mapping;

import com.example.todo.domain.model.Todo;

/**
 * TodoForm から Todo への詰め替え（MapStruct が実装クラスを自動で作る）。
 */
// TODO: MapStruct の Mapper であることを表すアノテーションを付ける
public interface TodoMapper {

    // TODO: TodoForm を受け取って Todo を返す map メソッドを宣言する。
    //       TodoForm にない createdAt と finished は、詰め替えない（ignore）と指定する
}
```

#### 実装ヒント

1. `Todo` にあって `TodoForm` にない項目を指定し忘れると、コンパイルのときに `Unmapped target properties: "createdAt, finished"` という **警告** が出ます。エラーではありませんが、「わざと詰め替えていない」ことをはっきりさせるため、`ignore = true` を書きます。
2. `TodoMapper` を作ったら、プロジェクトを右クリック →「Maven」→「プロジェクトの更新」を実行すると、Eclipse が自動で作られたクラスを認識します。そのあと、6節「MapStruct で Form を Todo に詰め替える」の「Eclipse でも作られているか確かめる」のとおりに、`TodoMapperImpl.java` ができていることを確かめます。

#### 確かめ方

`（リポジトリ）\todo` フォルダで `mvn compile` を実行し、`BUILD SUCCESS` になれば、次の演習に進みます。MapStruct が、このときに `TodoMapperImpl` も作ります。`Unmapped target` で始まる警告が出たら、`ignore = true` を書き忘れた項目があります。

### 演習3: Controller を作る（難易度：応用）

#### 雛形コード：`TodoController.java`

一覧（`list`）と作成（`create`）は完成しています。これを見本に、完了（`finish`）と削除（`delete`）を作ってください。

```java
package com.example.todo.app.todo;

import java.util.Collection;

import jakarta.validation.groups.Default;

import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessage;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.app.todo.TodoForm.TodoCreate;
import com.example.todo.app.todo.TodoForm.TodoDelete;
import com.example.todo.app.todo.TodoForm.TodoFinish;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.service.todo.TodoService;

@Controller
@RequestMapping("todo")
public class TodoController {

    private final TodoService todoService;

    private final TodoMapper beanMapper;

    public TodoController(TodoService todoService, TodoMapper beanMapper) {
        this.todoService = todoService;
        this.beanMapper = beanMapper;
    }

    /** 画面の入力欄で使う Form を用意する。 */
    @ModelAttribute
    public TodoForm setUpForm() {
        return new TodoForm();
    }

    @GetMapping("list")
    public String list(Model model) {
        Collection<Todo> todos = todoService.findAll();
        model.addAttribute("todos", todos);
        return "todo/list";
    }

    @PostMapping("create")
    public String create(@Validated({ Default.class, TodoCreate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return list(model);
        }

        Todo todo = beanMapper.map(todoForm);
        try {
            todoService.create(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return list(model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add(
                ResultMessage.fromText("Created successfully!")));
        return "redirect:/todo/list";
    }

    // TODO: POST /todo/finish を受け付ける finish メソッドを作る
    //       - TodoFinish グループで入力チェックし、エラーなら一覧を表示する
    //       - todoService.finish(form.getTodoId()) を呼ぶ。BusinessException なら一覧にメッセージを出す
    //       - 成功したら "Finished successfully!" をフラッシュ属性に入れて、/todo/list へリダイレクトする

    // TODO: POST /todo/delete を受け付ける delete メソッドを作る（TodoDelete グループ、"Deleted successfully!"）
}
```

#### 実装ヒント

1. `@ModelAttribute` を付けた `setUpForm` は、このクラスのどのメソッドが呼ばれる前にも実行され、戻り値が `todoForm` という名前で Model に入ります。JSP の `<form:form modelAttribute="todoForm">` は、これを使います。
2. `finish` と `delete` の引数の Form は、変数名を `form` にしても構いません。Model に入る名前はクラス名から決まる（`todoForm`）ので、変数名には影響されません。

#### 確かめ方

`（リポジトリ）\todo` フォルダで `mvn compile` を実行し、`BUILD SUCCESS` になれば、次の演習に進みます。

### 演習4: 一覧画面の JSP を作る（難易度：応用）

#### 課題

`src/main/webapp/WEB-INF/views` の下に `todo` フォルダを作り、`list.jsp` を作ってください。

#### 雛形コード：`list.jsp`

```jsp
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Todo List</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
<style type="text/css">
.strike {
    text-decoration: line-through;
}
.inline {
    display: inline-block;
}
</style>
</head>
<body>
    <h1>Todo List</h1>
    <div id="todoForm">
        <%-- TODO: 処理結果のメッセージ（成功・業務エラー）を表示する --%>

        <%-- 作成フォーム --%>
        <form:form action="${pageContext.request.contextPath}/todo/create" method="post" modelAttribute="todoForm">
            <%-- TODO: todoTitle の入力欄と、todoTitle の入力エラーのメッセージ（cssClass="text-error"）を置く --%>
            <form:button>Create Todo</form:button>
        </form:form>
    </div>
    <hr />
    <div id="todoList">
        <ul>
            <%-- TODO: Model の todos を1件ずつ繰り返し、<li> の中に次を表示する
                 - 完了済みなら、タイトルを <span class="strike"> で囲んで表示する（取り消し線）
                 - 未完了なら、タイトルと「Finish」ボタン（/todo/finish に todoId を送るフォーム。cssClass="inline"）を表示する
                 - どちらの場合も、「Delete」ボタン（/todo/delete に todoId を送るフォーム。cssClass="inline"）を表示する
                   削除のフォームには onsubmit="return confirm('Delete this Todo?');" を付けて、確認ダイアログを出す
                 - タイトルや ID を画面に出すときは、必ず f:h() でエスケープする --%>
        </ul>
    </div>
    <p><a href="${pageContext.request.contextPath}/">Home</a></p>
</body>
</html>
```

#### 実装ヒント

1. JSP の先頭に `include.jsp` を読み込む指示を書く必要はありません。ブランクプロジェクトの `web.xml` で、すべての JSP の先頭に自動で読み込むよう設定されています。
2. `<c:when test="${todo.finished}">` のように書くと、`todo.isFinished()` の結果で切り替わります。
3. JSP は、`mvn compile` でも `mvn test` でも確かめられません。JSP が Java に変換されて動くのは、Tomcat で画面を開いたときだからです。この演習の間違いは、演習6のブラウザの確認で見つけます。
4. 完了・削除のフォームでも `modelAttribute="todoForm"` を指定し、`<form:hidden path="todoId" value="${f:h(todo.todoId)}" />` で ID を送ります。

### 演習5: Controller をテストする（難易度：応用）

#### 課題

Controller のテストは、Spring MVC と Spring Security の設定を読み込んで、**MockMvc**（ブラウザの代わりにリクエストを送る道具）で動かします。

1. `pom.xml` の、テスト用の `<dependency>`（`spring-test` などがあるところ）に、次の2つを足します。

   ```xml
           <dependency>
               <groupId>org.springframework.security</groupId>
               <artifactId>spring-security-test</artifactId>
               <scope>test</scope>
           </dependency>
           <dependency>
               <groupId>org.hamcrest</groupId>
               <artifactId>hamcrest</artifactId>
               <scope>test</scope>
           </dependency>
   ```

   （バージョンは、ブランクプロジェクトが読み込んでいる TERASOLUNA の設定で決まるので、書きません）

2. `src/test/java` の下に、次の2つのクラスを作ります。`WebTestSupport` は完成版なので、そのまま使ってください。`TodoControllerTest` の `// TODO:` の2つのテストを完成させます（雛形のままだと `fail` でわざと失敗します）。

#### 雛形コード：`com.example.todo.app.WebTestSupport`（完成版）

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：WebTestSupport.java</summary>

```java
package com.example.todo.app;

import static org.springframework.security.test.web.servlet.setup.SecurityMockMvcConfigurers.springSecurity;

import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.web.SpringJUnitWebConfig;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.context.WebApplicationContext;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.config.web.SpringMvcConfig;
import com.example.todo.config.web.SpringSecurityConfig;

/**
 * Controller のテストの共通部分。
 * アプリと同じ設定（Spring MVC・Spring Security・DB）で動かし、MockMvc で画面からの操作をまねる。
 * テストごとにトランザクションをロールバックするので、データベースの中身は変わらない。
 */
@SpringJUnitWebConfig(classes = {ApplicationContextConfig.class, SpringSecurityConfig.class,
        SpringMvcConfig.class})
@Transactional
public abstract class WebTestSupport {

    @Autowired
    protected WebApplicationContext context;

    protected MockMvc mockMvc;

    @BeforeEach
    void setUpMockMvc() {
        mockMvc = MockMvcBuilders.webAppContextSetup(context).apply(springSecurity()).build();
    }
}
```

</details>
</div>

#### 雛形コード：`com.example.todo.app.todo.TodoControllerTest`

```java
package com.example.todo.app.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.flash;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.servlet.MvcResult;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * TodoController のテスト（Day15 の時点。まだログインはない）。
 * MockMvc で、ブラウザからのリクエストをまねて Controller を動かす。
 */
class TodoControllerTest extends WebTestSupport {

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @BeforeEach
    void setUp() {
        jdbcTemplate.update("DELETE FROM todo");
    }

    @Test
    void 作成すると一覧に表示される() throws Exception {
        // with(csrf())：正しい CSRF トークンを付けて送る
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "牛乳を買う"))
                .andExpect(redirectedUrl("/todo/list"))                     // PRG：一覧へリダイレクト
                .andExpect(flash().attributeExists("resultMessages"));      // 成功メッセージ

        List<Todo> todos = todosOnList();
        assertEquals(1, todos.size());
        assertEquals("牛乳を買う", todos.get(0).getTodoTitle());
    }

    @Test
    void タイトルが31文字だと作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "a".repeat(31)))
                .andExpect(view().name("todo/list"))                        // リダイレクトせず一覧を表示
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "todoTitle", "Size"));
    }

    @Test
    void 未完了が5件あると作成できない_B01() throws Exception {
        for (int i = 0; i < 5; i++) {
            mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "ToDo" + i));
        }
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "6件目"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));      // 業務エラーのメッセージ
        assertEquals(5, todosOnList().size());
    }

    @Test
    void 完了にできる_完了済みは完了にできない_B02() throws Exception {
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "ToDo"));
        String todoId = todosOnList().get(0).getTodoId();

        mockMvc.perform(post("/todo/finish").with(csrf()).param("todoId", todoId))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todoId).orElseThrow().isFinished());

        mockMvc.perform(post("/todo/finish").with(csrf()).param("todoId", todoId))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 削除できる() throws Exception {
        // TODO: ToDo を1件作成し、一覧から ID を取り出す（上のテストと同じ書き方）
        // TODO: /todo/delete に todoId を送ると /todo/list へリダイレクトし、
        //       Repository の findById で見つからなくなることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }

    @Test
    void 存在しないToDoを削除しようとすると404() throws Exception {
        mockMvc.perform(post("/todo/delete").with(csrf()).param("todoId", "no-such-id"))
                .andExpect(status().isNotFound());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        // TODO: with(csrf()) を付けずに /todo/create へ POST すると、ステータスコードが 403 になることを確かめる
        //       （status().isForbidden() を使う）
        fail("未実装：テストを書いたら、この行を消す");
    }

    /** 一覧画面を表示して、Model に入っている todos を取り出す。 */
    @SuppressWarnings("unchecked")
    private List<Todo> todosOnList() throws Exception {
        MvcResult result = mockMvc.perform(get("/todo/list"))
                .andExpect(status().isOk())
                .andReturn();
        return new ArrayList<>((Collection<Todo>) result.getModelAndView().getModel().get("todos"));
    }
}
```

#### 動かし方

`（リポジトリ）\todo` フォルダで `mvn test` を実行し、`Tests run: 19, Failures: 0, Errors: 0`（Repository 6・Service 6・Controller 7）になれば成功です。

成功したら、演習6の前に、[8.1節「ガイドラインに載っている、ほかのやり方」](#81-ガイドラインに載っているほかのやり方)に戻り、8.3節まで読みます。

### 演習6: ブラウザで動かす（難易度：基本）

#### 課題

Day12 と同じ方法で Tomcat を起動し（すでに起動しているときは再起動し）、`http://localhost:8080/todo/todo/list` を開いて、次を確かめてください。

上から順に進めてください。2〜8 では ToDo を作成するので、未完了の ToDo が2件以下であることを確かめてから進めます。

1. ToDo を作成・完了・削除できる。削除のときに確認ダイアログが出る。メッセージは、作成が `Created successfully!`、完了が `Finished successfully!`、削除が `Deleted successfully!` になる（3つは似たコードなので、写すときに取り違えやすいところです）。
2. 空のタイトル、31文字のタイトルで作成すると、入力欄の横にエラーメッセージが出る。
3. 開発者ツールの「ネットワーク」で「ログを保持」（Preserve log）にチェックを入れてから ToDo を作成し、`POST /todo/create`（302）→ `GET /todo/list`（200）の順にリクエストが送られていることを確かめる。
4. 作成した直後に F5 で再読み込みしても、ToDo が二重に作成されないことを確かめる。もしリダイレクトしていなかったら、ここで何が送られ、ToDo は何件になるかも考えてみる（5節「PRG パターン」の図）。
5. タイトルに `<b>太字</b>` と入力して作成すると、一覧にどう表示されるか確かめる。ページのソース（右クリック →「ページのソースを表示」）で、その部分がどう書かれているかも見る。続けて「Finish」を押し、**完了済みになったあと** の表示も同じか確かめる（未完了と完了済みでは、JSP の別の行でタイトルを出しているため）。
6. ToDo の ID が空のまま送られたとき、入力エラーとして扱われることを確かめる。手順3で作った未完了の ToDo を使い、「Finish」ボタンを右クリック →「検証」で、ボタンのすぐ上にある `<input id="todoId" name="todoId" value="…" type="hidden">` の `value` の値をダブルクリックして空にし、「Finish」を押す。一覧の画面がもう一度表示され、ToDo が未完了のままなら正しい。同じことを「Delete」でも行い、ToDo が残っていることを確かめる。「Resource Not Found Error!」の画面になったら、その操作の `@Validated` のグループか、`bindingResult.hasErrors()` の確認が間違っている。
7. `TodoServiceImpl` の `@Transactional` が効いていることを、ログで確かめる。ToDo を1件作成して、コンソールから次の行を探す。war ファイルを Tomcat に置いている人は、Windows（`startup.bat`）なら Tomcat の起動で開いた画面、Mac（`startup.sh`）なら Tomcat のフォルダの中の `logs/catalina.out`（Day12 の演習4の「war ファイルを Tomcat に置く」）から探す（前後の部分は省いています。`Ctrl + F`（Mac は `Command + F`）で `TodoServiceImpl.create` を検索すると早く見つかります）。

   ```
   Creating new transaction with name [com.example.todo.domain.service.todo.TodoServiceImpl.create]: PROPAGATION_REQUIRED,ISOLATION_DEFAULT
   ```

   「`TodoServiceImpl.create` のために、新しいトランザクションを始めた」という意味です。この行がないときは、`TodoServiceImpl` の **クラス** に `@Transactional` を付け忘れています（Day14 の3節「トランザクション」）。画面は同じように動き、`mvn test` も全部成功するので、ここで必ず確かめてください。
8. 最後に、未完了の ToDo が5件になるまで作成し、もう1件作成すると `[E001] …` のメッセージが出ることを確かめる。確かめたら、完了か削除で未完了を減らしておく（このままだと、次に作成しようとしたときもエラーになる）。

---

## 解説と補足

### 今日作ったファイル

```
src/main/java/com/example/todo/app/todo/TodoForm.java
src/main/java/com/example/todo/app/todo/TodoMapper.java
src/main/java/com/example/todo/app/todo/TodoController.java
src/main/webapp/WEB-INF/views/todo/list.jsp
src/test/java/com/example/todo/app/WebTestSupport.java
src/test/java/com/example/todo/app/todo/TodoControllerTest.java
pom.xml（テスト用のライブラリを2つ追加）
```

### 1周目の Todoアプリの全体像

{% include figure.html src="phase3/todo-create.svg" alt="ブラウザが POST /todo/create を送ると、TodoController.create が動く。①TodoForm にバインドし、@Validated で入力チェックをする。②TodoMapper で Todo に詰め替える。次に TodoServiceImpl.create が動く。@Transactional（AOP）が付いている。③B01 のチェックと、ID・作成日時の設定をする。次に TodoRepository.create が動く。MyBatis が作った実装。④TodoRepository.xml の INSERT を実行し、PostgreSQL に保存する。⑤成功メッセージをフラッシュ属性に入れて、302 で /todo/list へリダイレクトする。" caption="ToDo を作成する流れ" %}

これで、Todoアプリ チュートリアルの範囲が完成しました。明日（Day16）は、ログインを作り、ログインした人だけがこの画面を使えるようにします。
