---
layout: default
title: "Day 18: 説明と更新、楽観ロック、未完了に戻す"
---
# Day 18: 説明と更新、楽観ロック、未完了に戻す

## 学習の目的

同じ ToDo を2つのタブで開きます。一方でタイトルを直し、もう一方で説明だけを直すと、先に直したタイトルは残るでしょうか。今日は、古い画面からの保存を自分で再現してから、更新を守る仕組みを作ります。

Day17 の `mvn test` が31件成功する状態から、作業ブランチ `day18` を作ります。DB の列は昨日用意済みです。テーブルを作り直す必要はありません。

| 区切り | 重点 | テストの合計 |
|---|---|---|
| 1 | 編集画面と持ち主（B03） | 34件 |
| 2 | 競合を検出する楽観ロック（B05） | 36件 |
| 3 | 未完了に戻すときの上限と状態（B01・B04） | 41件 |

## 1. 更新と楽観ロック

### 1.1 説明だけを保存したら、タイトルはどうなる？ {#stale-update}

今日は、登録した ToDo を編集できるようにします。まず **区切り1** で、送られてきた内容で、そのまま上書きするだけの更新を作ります。そのアプリで、次の操作をすると、どうなるでしょうか。

1. 「牛乳を買う」という ToDo の編集画面を、2つのタブで開く。
2. タブ1で、タイトルを「牛乳を2本買う」に変えて保存する。
3. タブ2は、開いたままになっていた。タイトルには触らず、説明に「スーパーで」と書いて保存する。

**一覧を開き直すと、タイトルと説明は、それぞれどうなっているでしょうか。** 予想と、そう考えた理由を、メモに書いてください。

<details markdown="1">
<summary>予想を書いたら開く：タイトルと説明がどうなるか</summary>

説明には「スーパーで」が入ります。ところが、タイトルは「牛乳を買う」に **戻ります**。

タブ2の画面には、開いたときのタイトル「牛乳を買う」が残っています。説明だけを書き換えたつもりでも、フォームは **タイトルと説明の両方** を送るので、古いタイトルで上書きされます。

{% include figure.html src="phase3/update-overwrite.svg" alt="タブ1とタブ2には最初、牛乳を買うと表示される。タブ1で牛乳を2本買うと保存する。そのあとタブ2が古いタイトルと新しい説明を送り、データベースのタイトルが牛乳を買うに戻る。" caption="説明だけを直したつもりでも、古いタイトルも送られる" %}

このように、先に保存した変更が、あとの保存で失われることを **ロストアップデート** といいます（[Day 10](../phase2/day10) の2節「トランザクション管理」）。業務のアプリでも、たとえば顧客情報の編集画面を2人の担当者が同時に開くと、同じことが起きます。

本当にこうなるかは、演習2「ブラウザで動かし、古い画面から保存する」で、自分のアプリを動かして確かめます。**区切り2** では、これを止める仕組みを足します。

</details>

### 1.2 楽観ロック（B05）

**楽観ロック** は、「ほとんどの場合、同時に更新されることはない」と楽観的に考え、更新するときに **「画面を開いたときから変わっていないか」を確かめる** 方法です。

1. `todo` テーブルに `version`（バージョン番号）の列を持たせます。登録したときは 1 です。
2. 更新画面を開いたときの `version` を、画面の隠し項目（利用者には見えない入力欄）に入れておき、更新のときに送り返してもらいます。
3. 更新の SQL で、開いたときと同じ `version` の行だけを更新し、同時に `version` を1増やします。
4. 先に誰かが更新していると `version` が増えているので、条件に合う行がなく、**更新件数が 0** になります。Repository の `update` は `false` を返し、Service は業務エラー（`e.td.todo.8004`）にします。

1.1節「説明だけを保存したら、タイトルはどうなる？」の操作では、タブ1の保存で、データベースの `version` が 1 から 2 になります。タブ2から届くのは、画面を開いたときの `version` の 1 です。条件に合わないので更新されず、「ほかの画面で先に更新されました。一覧からやり直してください。」と表示されます。

**書き方の例**：条件に合うときだけ更新する SQL は、ほかの場面でも使います。次の例は、Day10 の `accounts`（口座）テーブルで、残高が足りるときだけ、3000円を引き出します。

```sql
UPDATE accounts
SET balance = balance - 3000
WHERE owner_name = 'Alice'
  AND balance >= 3000;
```

`SET` の右辺の `balance` は、更新する前の値です。残高が足りなければ、条件に合う行がないので、結果は `UPDATE 0`（更新件数が0）になります。エラーにはならないので、**件数を見て、更新できたかどうかを確かめる** 必要があります。

> **悲観ロック** との違い：`SELECT … FOR UPDATE` で行をロックする方法（**悲観ロック**。前日に使った）は、ロックしている間ほかの人を待たせます。更新画面を開いてから送信するまでの間（数分かかることもある）ずっとロックし続けるわけにはいかないので、画面をまたぐ更新には楽観ロックを使います。

### 1.3 更新画面

| HTTPメソッド | URL | 処理 |
|---|---|---|
| GET | `/todo/updateForm?todoId=…` | 更新画面を表示する。ToDo の今の内容を Form に入れておき、入力欄に表示する |
| POST | `/todo/update` | 更新する。成功：メッセージ（`i.td.todo.0004`）を付けて、一覧へリダイレクト。入力エラー・業務エラー：更新画面をもう一度表示する（業務エラーは、メッセージも出す） |

- 更新の流れ（入力チェック → Form を `Todo` に詰め替える → Service を呼ぶ → リダイレクト）は、1周目の作成と同じです。違うのは、エラーのときに戻る画面です。
- URL の `?todoId=…` の値は、Controller の引数に `@RequestParam("todoId") String todoId` と書いて受け取ります。
- `model.addAttribute(todoForm)` のように名前を書かずに Model に入れると、クラス名の先頭を小文字にした `todoForm` が名前になります。更新画面の `<form:form modelAttribute="todoForm">` は、この名前の Form を表示します。

## 2. 未完了に戻す

間違えて完了にした ToDo を、未完了に戻せるようにします。状態を1つ変えるだけに見えますが、**未完了に戻すと、未完了が1件増えます。** そのため、作成と同じ業務ルールが関わります。

- **B01（未完了は5件まで）**：作成と同じように、件数を数えて確かめます。数える前に、自分の `account` の行をロックするのも同じです（[Day17](day17) の3.1節「Day14 の6件を、5件で止める：行ロック（B01）」）。ロックしないと、作成と「未完了に戻す」が重なったときに、どちらも「4件」と数えて、6件になることがあります。
- **B04（未完了の ToDo は、未完了に戻せない）**：もともと未完了なら、業務エラーにします。

確かめる順番は、次のとおりです。

| 順番 | 確かめること | 違反したとき | 行ロック |
|---|---|---|---|
| 1 | 持ち主（B03）：自分の ToDo か | 見つからない（404） | 要らない |
| 2 | 状態（B04）：完了済みか | 業務エラー（`e.td.todo.8003`） | 要らない |
| 3 | 上限（B01）：未完了が4件以下か | 業務エラー（`e.td.todo.8001`） | **数える前に要る** |

**ロックの要らない確認を、先に済ませます。** ロックすると、同じユーザーのほかの処理を待たせます。1 か 2 で断ると分かっている操作のために、ロックする必要はありません。

この順番は、テストにも表れます。3 まで進むテストは、行ロックでアカウントが見つかるように `lockAccount()` を呼びます。1 か 2 で止まるテストでは、行ロックまで進まないので、呼びません。

---

- `mvn` のコマンドは、どれも `（リポジトリ）\todo` フォルダで、PostgreSQL を動かした状態で実行します。

> **ブラウザで確かめる前に、直したコードをアプリに反映してください。** `mvn test` が成功しても、動いているアプリは、起動したときのコードのままです。
>
> - Eclipse から動かしている人：Tomcat を再起動します。
> - war ファイルを Tomcat に置いて動かしている人：Tomcat を止める → `mvn package` で `todo.war` を作り直す → `webapps` フォルダの `todo.war` を置き換える → Tomcat を起動する、の順に進めます。再起動するだけでは、前の区切りの画面のままです。

## 区切り1：説明と更新

ToDo に説明を足し、登録した内容を編集できるようにします。**始める前に**、1.1節「説明だけを保存したら、タイトルはどうなる？」を読み、予想をメモに書いておいてください。この区切りの終わりに、自分のアプリで確かめます。

### 演習1: 説明と更新（難易度：応用）

#### 課題

**① `Todo.java`**：説明と、作成日時の表示の形式を足します。

`createdAt` のフィールドに、アノテーションを付けます。一覧に作成日時を出すときに、この形式で表示されます。

```java
    /** 画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd HH:mm")
    private LocalDateTime createdAt;
```

`username` のフィールドの下に、説明のフィールドを足します。

```java
    /** 説明（Day18）。 */
    private String todoDescription;
```

`setUsername` の下に、ゲッターとセッターを足します。

```java
    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }
```

足す import は `org.springframework.format.annotation.DateTimeFormat` です。

**② `TodoRepository.xml`**：次の3か所を、同じ名前の部分とそっくり置き換えます。どれも、`todo_description`（説明）の行を足しただけです。

`<resultMap id="todoResultMap">` と、その下の `<sql id="selectColumns">`：

```xml
    <resultMap id="todoResultMap" type="Todo">
        <id property="todoId" column="todo_id" />
        <result property="todoTitle" column="todo_title" />
        <result property="finished" column="finished" />
        <result property="createdAt" column="created_at" />
        <result property="username" column="username" />
        <result property="todoDescription" column="todo_description" />
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username,
        todo_description
    </sql>
```

`<insert id="create">`：

```xml
    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username,
            todo_description
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username},
            #{todoDescription}
        )
    </insert>
```

`<update id="update">`：

```xml
    <update id="update" parameterType="Todo">
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            todo_description = #{todoDescription},
            finished = #{finished}
        WHERE
            todo_id = #{todoId}
    </update>
```

**③ `TodoService.java` と `TodoServiceImpl.java`**：更新のメソッドを足します。

`TodoService.java` の `create` の下に、次を足します。

```java
    /** Day18：B03。 */
    Todo update(Todo todo);
```

`TodoServiceImpl.java` の `create` の下に、次を足して、`TODO` を埋めます。引数の `todo` には、画面から届いた内容と、ログイン中のユーザー名が入っています。

```java
    @Override
    public Todo update(Todo todo) {
        // TODO: 自分の ToDo であることを確かめてから（B03）、タイトルと説明を、画面から届いた内容に変えて更新する
        return null;
    }
```

**④ テスト：`TodoServiceImplTest.java`**：`create_未完了が5件なら作成できない_B01` の下に、次を足します。

```java
    @Test
    void update_内容を変えられる() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(true);
        Todo input = todo("id-1", ME, false);
        input.setTodoTitle("変更後");

        Todo updated = todoService.update(input);

        assertEquals("変更後", updated.getTodoTitle());
    }
```

#### ここまでの確認

`mvn test` を実行し、`Tests run: 32, Failures: 0, Errors: 0` になれば、Repository と Service の変更は終わりです。画面は、まだ変わっていません。

> **持ち主を確かめずに更新していても、このテストは成功します。** 他人の ToDo を更新するテストは、この時点ではまだありません。⑩で追加します。`update` でも `findOne` を使って ToDo を取り出しているか、自分で見直してください。

#### 課題（続き）

**⑤ `TodoForm.java`**：ファイルの中身を全部、次に置き換えます。今日の変更は、更新のときだけチェックするグループ `TodoUpdate` と、説明（`todoDescription`。1000文字以内）を足したことです。ID とタイトルも、更新のときにチェックします。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoForm.java</summary>

```java
package com.example.todo.app.todo;

import java.io.Serializable;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/**
 * ToDoの入力値。作成・完了・削除（Todoチュートリアル）と、更新・未完了に戻す（教材で追加）で同じ Form を使い、
 * 入力チェックはグループで切り替える。
 */
public class TodoForm implements Serializable {

    /** 作成のときだけチェックするグループ。 */
    public static interface TodoCreate {
    }

    /** 完了のときだけチェックするグループ。 */
    public static interface TodoFinish {
    }

    /** 削除のときだけチェックするグループ。 */
    public static interface TodoDelete {
    }

    /** 更新のときだけチェックするグループ（Day18）。 */
    public static interface TodoUpdate {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class, TodoUpdate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoTitle;

    /** 説明（Day18）。 */
    @Size(max = 1000, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoDescription;

    public String getTodoId() {
        return todoId;
    }

    public void setTodoId(String todoId) {
        this.todoId = todoId;
    }

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }
}
```

</details>
</div>

**⑥ `TodoController.java`**：クラスの最後に、次の2つを足して、`TODO` を埋めます。流れは、1.3節「更新画面」の表のとおりです。

```java
    /** Day18：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        // TODO: 自分の ToDo だけを取り出し、今の内容（ID・タイトル・説明）を入れた TodoForm を画面に渡す
        return "todo/updateForm";
    }

    /** Day18：ToDoを更新する。 */
    @PostMapping("update")
    public String update(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUpdate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        // TODO: 入力エラー、更新、業務エラー、成功のそれぞれの流れを書く（業務エラーは、区切り2で使う）
        return "redirect:/todo/list";
    }
```

足す import は、次の2つです。

```java
import org.springframework.web.bind.annotation.RequestParam;

import com.example.todo.app.todo.TodoForm.TodoUpdate;
```

**⑦ `styles.css`（`src/main/webapp/resources/app/css/`）**：ファイルの **最後に**、次を足します。見た目の指定を、ほかの画面からも使えるように、`list.jsp` の `<style>` から移します（`.pagination` は、Day19 のページ切り替えで使います）。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：styles.css の最後に足す内容</summary>

```css
/* ---- ToDoアプリで追加したスタイル ---- */
.header { margin-bottom: 20px; }
.header .app-name { font-weight: 700; margin-right: 20px; }
.header .login-user { margin-right: 10px; }
form.inline { display: inline; margin: 0; }
.alert { padding: 8px 12px; margin-bottom: 20px; border: 1px solid; }
.alert-error, .alert-danger { color: #a94442; border-color: #ebccd1; background: #f2dede; }
.alert-success { color: #3c763d; border-color: #d6e9c6; background: #dff0d8; }
.text-error { color: #a94442; }
.note { font-size: 12px; color: #999; }
.strike { text-decoration: line-through; }
.pagination { list-style: none; padding: 0; }
.pagination li { display: inline; margin-right: 6px; }
```

</details>
</div>

**⑧ `todo/list.jsp`**：ファイルの中身を全部、次に置き換えて、`TODO` を埋めます。

| 今日の変更 | 何のためか |
|---|---|
| 作成フォームに、説明の入力欄（`<form:textarea>`）を足した | 説明も登録できるようにする |
| 一覧を表にし、説明と作成日時の列を足した | 作成日時は `<spring:eval>` で、①で付けた形式にして表示する |
| 「Edit」のリンクを足した | 更新画面を、その ToDo の ID を付けて開く。`f:u()` は、URL に入れる値をエンコードする |
| `<style>` を消した | ⑦で `styles.css` に移した |

```jsp
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Todo List</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>Todo List</h1>

        <%-- 処理結果のメッセージ（成功・業務エラー）を表示する --%>
        <t:messagesPanel />

        <%-- 作成フォーム（Todoチュートリアルと同じく一覧画面に置く。説明欄は Day18 で追加） --%>
        <div id="todoForm">
            <form:form action="${pageContext.request.contextPath}/todo/create" method="post" modelAttribute="todoForm">
                <table>
                    <tr>
                        <th><form:label path="todoTitle">タイトル</form:label></th>
                        <td>
                            <form:input path="todoTitle" size="40" />
                            <form:errors path="todoTitle" cssClass="text-error" element="div" />
                        </td>
                    </tr>
                    <tr>
                        <th><form:label path="todoDescription">説明</form:label></th>
                        <td>
                            <form:textarea path="todoDescription" rows="2" cols="40" />
                            <form:errors path="todoDescription" cssClass="text-error" element="div" />
                        </td>
                    </tr>
                </table>
                <form:button>Create Todo</form:button>
            </form:form>
        </div>
        <hr />

        <div id="todoList">
            <c:choose>
                <c:when test="${empty todos}">
                    <p>ToDoはありません。</p>
                </c:when>
                <c:otherwise>
                    <table class="todo-list">
                        <tr>
                            <th>タイトル</th>
                            <th>説明</th>
                            <th>作成日時</th>
                            <th>操作</th>
                        </tr>
                        <c:forEach items="${todos}" var="todo">
                            <tr>
                                <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                                <td class="${todo.finished ? 'strike' : ''}">${f:h(todo.todoTitle)}</td>
                                <td><%-- TODO: 説明を表示する。利用者が入力した値であることに注意する --%></td>
                                <%-- spring:eval は Todo の @DateTimeFormat に従って日時を整形し、HTMLエスケープもする --%>
                                <td><spring:eval expression="todo.createdAt" /></td>
                                <td>
                                    <a href="${pageContext.request.contextPath}/todo/updateForm?todoId=${f:u(todo.todoId)}">Edit</a>
                                    <c:if test="${!todo.finished}">
                                        <form:form action="${pageContext.request.contextPath}/todo/finish" method="post"
                                            modelAttribute="todoForm" cssClass="inline">
                                            <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                            <form:button>Finish</form:button>
                                        </form:form>
                                    </c:if>
                                    <form:form action="${pageContext.request.contextPath}/todo/delete" method="post"
                                        modelAttribute="todoForm" cssClass="inline" onsubmit="return confirm('Delete this Todo?');">
                                        <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                        <form:button>Delete</form:button>
                                    </form:form>
                                </td>
                            </tr>
                        </c:forEach>
                    </table>
                </c:otherwise>
            </c:choose>
        </div>
        <p><a href="${pageContext.request.contextPath}/">Home</a></p>
    </div>
</body>
</html>
```

**⑨ `todo/updateForm.jsp`（新しく作る）**：次のコードを貼り付けて、`TODO` を埋めます。入力欄は、`list.jsp` の作成フォームと同じ形です。

```jsp
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Update Todo</title>
<link rel="stylesheet" href="${pageContext.request.contextPath}/resources/app/css/styles.css" />
</head>
<body>
    <div id="wrapper">
        <h1>Update Todo</h1>

        <%-- 業務エラーのメッセージ --%>
        <t:messagesPanel />

        <form:form action="${pageContext.request.contextPath}/todo/update" method="post" modelAttribute="todoForm">
            <table>
                <tr>
                    <th><form:label path="todoTitle">タイトル</form:label></th>
                    <td>
                        <form:input path="todoTitle" size="40" />
                        <form:errors path="todoTitle" cssClass="text-error" element="div" />
                    </td>
                </tr>
                <tr>
                    <th><form:label path="todoDescription">説明</form:label></th>
                    <td>
                        <form:textarea path="todoDescription" rows="5" cols="40" />
                        <form:errors path="todoDescription" cssClass="text-error" element="div" />
                    </td>
                </tr>
            </table>
            <%-- TODO: どの ToDo を更新するかが分かる値を、利用者には見せずに送り返す --%>
            <form:button>Update</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
```

**⑩ テスト：`TodoControllerTest.java`**：次の4つを直します。

「作成すると一覧に表示される」：送る値に、説明を足します。

```java
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "牛乳を買う").param("todoDescription", "2本"))
```

「未完了が5件あると作成できない_B01」の下：更新のテストを足します。

```java
    @Test
    void 更新できる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", todo.getTodoId()))
                .andExpect(view().name("todo/updateForm"));

        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "変更後"))
                .andExpect(redirectedUrl("/todo/list"));
        assertEquals("変更後", todoRepository.findById(todo.getTodoId()).orElseThrow().getTodoTitle());
    }
```

「他人のToDoは削除できない_B03」：他人の ToDo は、更新画面も開けないことを確かめるように直します。名前を `他人のToDoは表示も削除もできない_B03` に変え、他人の ToDo を登録する行の下に、次の `TODO` の内容を書いてください。

```java
        // TODO: web_other の ToDo の更新画面を web_me で開こうとすると、404 になることを確かめる
```

もう1件、`TodoControllerTest` にテストを追加します。画面を開く GET と、保存する POST は別のリクエストです。POST だけを送った場合にも、他人の ToDo を変更できないことを確かめます。

```java
    @Test
    void 他人のToDoは更新できない_B03() throws Exception {
        Todo other = todo(todoRepository, "web_other", "変更前", false, LocalDateTime.now());

        // TODO: web_me で他人の ID、変更後のタイトル、version=1 を送信する。
        //       CSRF トークンを付け、404 になることと、保存済みのタイトルが「変更前」のままであることを確認する。
        fail("実装したら消す");
    }
```

`fail` を使う間は `import static org.junit.jupiter.api.Assertions.fail;` を追加します。`version` は次の区切りで使う値です。今はまだ Form に対応する項目がないので、送っても無視されます。

#### 動かし方

`mvn test` を実行し、`Tests run: 34, Failures: 0, Errors: 0` になれば成功です（`TodoServiceImplTest` が9、`TodoControllerTest` が10になります）。

### 演習2: ブラウザで動かし、古い画面から保存する（難易度：基本）

#### 更新と表示を確かめる

直したコードをアプリに反映し、`demo` でログインします。未完了の ToDo を **2件以下** にしておいてください。この演習で3件作りますが、未完了が5件になると、新しく作れないためです（B01）。

1. 説明付きで ToDo を作り、「Edit」で更新画面を開いて、タイトルと説明を変えられることを確かめる。「Update」を押しても、メッセージが何も出ずに更新画面に戻るときは、`updateForm.jsp` の `TODO` を見直す（ID が送られていません）。
2. 説明に `<b>重要</b>` と入れて ToDo を作り、一覧に **`<b>重要</b>` と、入力したままの文字** で表示されることを確かめる。太字の「重要」になったら、`list.jsp` の説明の列で、エスケープを忘れています。利用者が入力した HTML が、そのまま画面で動いてしまう状態です（XSS）。この間違いは、`mvn test` では見つかりません。
3. ToDo の「Edit」のリンクの URL をコピーしておき、ログアウトして `hanako` / `demo` でログインする。コピーした URL を開くと、404 の画面になることを確かめる。

#### 古い画面から保存する（1回目：楽観ロックなし）

1.1節「説明だけを保存したら、タイトルはどうなる？」の操作を、自分のアプリで行います。次の表を、メモに写してください。2回目は、区切り2の終わりに埋めます。

| 見るところ | 1回目：楽観ロックなし | 2回目：楽観ロックあり |
|---|---|---|
| タブ2で保存したあとに出たメッセージ | | |
| 一覧のタイトル | | |
| 一覧の説明 | | |

1. `demo` でログインし、タイトルが「牛乳を買う」、説明が空の ToDo を作ります。
2. その ToDo の「Edit」を、`Ctrl`（Mac は `Command`）を押しながら2回クリックし、編集画面を2つのタブで開きます。
3. タブ1で、タイトルを「牛乳を2本買う」に変えて「Update」を押します。
4. タブ2は **再読み込みせずに**、説明に「スーパーで」と書いて「Update」を押します。
5. 一覧を見て、表の「1回目」を埋めます。1.1節で書いた予想と比べてください。

**考えてみよう**：タブ2の利用者は、タブ1の変更を消したことに、気づけるでしょうか。表に書いたメッセージを根拠にして、自分の言葉で説明してください。

ここまでを、コミットしておきます。

## 区切り2：楽観ロック

演習2で消えた変更を、消えないようにします。仕組みは、1.2節「楽観ロック（B05）」のとおりです。

### 演習3: 楽観ロックを入れる（難易度：応用）

#### 課題

**① `Todo.java`**：バージョン番号を足します。`todoDescription` のフィールドの下に、フィールドを足します。

```java
    /** 楽観ロック用のバージョン番号（Day18）。 */
    private int version;
```

`setTodoDescription` の下に、ゲッターとセッターを足します。

```java
    public int getVersion() {
        return version;
    }

    public void setVersion(int version) {
        this.version = version;
    }
```

**② `TodoRepository.xml`**：次の2か所を、同じ名前の部分とそっくり置き換えます。`version` を読み込み、登録するときに 1 を入れるための変更です。

`<resultMap id="todoResultMap">` と、その下の `<sql id="selectColumns">`：

```xml
    <resultMap id="todoResultMap" type="Todo">
        <id property="todoId" column="todo_id" />
        <result property="todoTitle" column="todo_title" />
        <result property="finished" column="finished" />
        <result property="createdAt" column="created_at" />
        <result property="username" column="username" />
        <result property="todoDescription" column="todo_description" />
        <result property="version" column="version" />
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username,
        todo_description,
        version
    </sql>
```

`<insert id="create">`：

```xml
    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username,
            todo_description,
            version
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username},
            #{todoDescription},
            1
        )
    </insert>
```

`<update id="update">` は、自分で直します。

```xml
    <update id="update" parameterType="Todo">
        <!-- TODO: 開いたときと同じ version の行だけを更新し、同時に version を1増やす -->
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            todo_description = #{todoDescription},
            finished = #{finished}
        WHERE
            todo_id = #{todoId}
    </update>
```

**③ テスト：`TestData.java` と `TodoRepositoryTest.java`**

`TestData.java` の `todo` メソッドで、`todo.setCreatedAt(createdAt);` の下に、次の1行を足します。データベースに入る値と、手元の `Todo` の値をそろえるためです。

```java
        todo.setVersion(1); // create は version=1 で登録する
```

`TodoRepositoryTest.java` の「createしたToDoをfindByIdで取得できる」の最後に、次の1行を足します。

```java
        assertEquals(1, found.getVersion());
```

「更新できる」を消して、次の2つを足し、2つ目の `TODO` を埋めます。

```java
    @Test
    void バージョンが一致すれば更新でき_バージョンが1増える() {
        Todo todo = todo(todoRepository, "repo_me", "変更前", false, NOW);

        todo.setTodoTitle("変更後");
        assertTrue(todoRepository.update(todo));

        Todo found = todoRepository.findById(todo.getTodoId()).orElseThrow();
        assertEquals("変更後", found.getTodoTitle());
        assertEquals(2, found.getVersion());
    }

    @Test
    void バージョンが古ければ更新されない_楽観ロック() {
        // TODO: 同じ ToDo を2回取り出し（2つの画面で開いたつもり）、片方で更新したあと、もう片方では更新できず、
        //       先に更新した内容が残ることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

`fail` を使うので、`import static org.junit.jupiter.api.Assertions.fail;` を足します。この区切りでは、`TodoServiceImplTest` と `TodoControllerTest` でも使います。どのクラスでも、書き終えたら消します。

#### ここまでの確認（Repository）

`mvn test` を実行し、`Tests run: 35, Failures: 0, Errors: 0` になれば、更新の SQL は正しく動いています。

#### 課題（続き）

**④ `TodoServiceImpl.java`**

`create` の `todo.setFinished(false);` の下に、次の1行を足します。

```java
        todo.setVersion(1);
```

クラスの最後に、次の `save` を足して、`TODO` を埋めます。成功したあとに `version` を1増やしているのは、データベースの `version` と同じ値にそろえるためです。

```java
    /** 更新して、楽観ロックに失敗したら業務エラーにする（B05）。 */
    private Todo save(Todo todo) {
        boolean updated = todoRepository.update(todo);
        // TODO: 更新できなかったときの扱いを書く（B05）
        todo.setVersion(todo.getVersion() + 1);
        return todo;
    }
```

`update` を、次に置き換えて、`TODO` を埋めます。`update` と `finish` は、どちらも `save` で更新します。

```java
    @Override
    public Todo update(Todo todo) {
        Todo current = findOne(todo.getTodoId(), todo.getUsername());
        current.setTodoTitle(todo.getTodoTitle());
        current.setTodoDescription(todo.getTodoDescription());
        // TODO: どの version と比べて更新するかを決める（「画面を開いたとき」から変わっていないかを確かめたい）
        return save(current);
    }
```

`finish` の最後の2行（`todoRepository.update(todo);` と `return todo;`）は、次の1行に置き換えます。

```java
        return save(todo);
```

> **更新と完了では、比べる `version` が違います。**
>
> - 更新（`update`）：更新画面を **開いたとき** の `version` と比べます。画面を開いてから送信するまでに、ほかの画面で更新されていれば失敗します。
> - 完了（`finish`）：一覧の Finish ボタンは `version` を送らないので、Service が `findOne` で **読み込んだとき** の `version` と比べます。失敗するのは、読み込んでから `UPDATE` するまでの短い間に、ほかのリクエストが同じ ToDo を更新した場合だけです。
>
> 完了は「完了にする」だけの操作で、`UPDATE` するタイトルや説明は、直前に読み込んだ最新の値です。ほかの画面の変更を消すことはないので、画面を開いた時点の `version` までは比べていません。

**⑤ テスト：`TodoServiceImplTest.java`**

- 「create_未完了が4件なら作成でき_アカウント行をロックしてから数える」の `assertFalse(created.isFinished());` の下に、`assertEquals(1, created.getVersion());` を足します。
- クラスの最後の `todo` メソッドの `todo.setFinished(finished);` の下に、`todo.setVersion(1);` を足します。
- 「update_内容を変えられる」を消して、次の2つを足し、2つ目の `TODO` を埋めます。

```java
    @Test
    void update_成功するとバージョンが1増える() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(true);
        Todo input = todo("id-1", ME, false);
        input.setTodoTitle("変更後");
        input.setVersion(3);

        Todo updated = todoService.update(input);

        assertEquals("変更後", updated.getTodoTitle());
        assertEquals(4, updated.getVersion());
    }

    @Test
    void update_バージョンが合わなければ業務エラー_B05() {
        // TODO: Repository が更新できなかったとき、楽観ロックのメッセージコードの業務エラーになることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

#### ここまでの確認（Service）

`TodoServiceImplTest` だけを動かします。

```
mvn test -Dtest=TodoServiceImplTest
```

このクラスの10件だけが動き、`Tests run: 10, Failures: 0, Errors: 0` になれば成功です。クラス名を付けない `mvn test` では、「更新できる」が1件失敗します。画面が、まだ `version` を送らないためです。次の⑥〜⑧で直します。

#### 課題（続き）

**⑥ `TodoForm.java`**：`todoDescription` のフィールドの下に、次を足します。

```java
    /** 更新画面を開いたときのバージョン番号。hidden で持ち回る（Day18、楽観ロック用）。 */
    @NotNull(groups = { TodoUpdate.class })
    private Integer version;
```

`setTodoDescription` の下に、ゲッターとセッターを足します。

```java
    public Integer getVersion() {
        return version;
    }

    public void setVersion(Integer version) {
        this.version = version;
    }
```

**⑦ `TodoController.java` と `updateForm.jsp`**：更新画面を開いたときの `version` が、更新のときに送り返されるようにします。次の `TODO` を、自分で書き足してください。

| ファイル | 場所 | `TODO` |
|---|---|---|
| `TodoController.java` | `updateForm` メソッド | 更新画面に渡す Form に、`version` も入れる |
| `updateForm.jsp` | 区切り1で書いた、ID を送り返す行の下 | `version` も、利用者には見せずに送り返す |

`update` メソッドは、直さなくて構いません。`TodoMapper` が、`TodoForm` の `version` も `Todo` に詰め替えます。

**⑧ テスト：`TodoControllerTest.java`**：「更新できる」を消して、次を足し、`TODO` を埋めます。1つ目の `TODO` は、消したテストに `version` を足した内容です。

```java
    @Test
    void 更新できる_古いバージョンでは更新できない_B05() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        // TODO: 更新画面を開き、version に 1 を付けて更新すると、一覧へ移り、タイトルが変わることを確かめる
        // TODO: 同じ画面（version は 1 のまま）からもう一度更新すると、更新画面に業務エラーが出ることを確かめる
        fail("未実装：テストを書いたら、この行を消す");
    }
```

#### 動かし方

`mvn test` を実行し、`Tests run: 36, Failures: 0, Errors: 0` になれば成功です。内訳は、`AccountRepositoryTest` 3・`TodoRepositoryTest` 6・`TodoServiceImplTest` 10・`TodoControllerTest` 10・`CreateRaceTest` 1・`LoginTest` 5・`AccountControllerTest` 1 です。

### 演習4: もう一度、古い画面から保存する（難易度：基本） {#compare-version}

#### 2回目：楽観ロックあり

1. 直したコードをアプリに反映し（war ファイルの人は、作り直して置き換えます）、`demo` でログインします。1回目に作った「牛乳を買う」の ToDo は、削除します。
2. 演習2の「古い画面から保存する」の手順1〜4と、**同じ操作** をします。
3. 一覧を別のタブで開き、表の「2回目」を埋めます。

「Update」を押しても、メッセージが何も出ずに更新画面に戻るときは、⑦の2か所を見直します。`version` が送られず、入力エラーになっています。この書き忘れは、`mvn test` では見つかりません。

<details markdown="1">
<summary>表を埋めたら開く：2回目に起きたこと</summary>

{% include figure.html src="phase3/update-version.svg" alt="2つのタブがバージョン1で開く。タブ1の保存でバージョン2になる。タブ2の保存はバージョン1を条件とするため0件になり、牛乳を2本買うというタイトルが残る。" caption="同じ操作でも、タブ1が保存したタイトルは消えない" %}

タブ2の保存は止められ、タブ1で保存したタイトルが残りました。ただし、説明の「スーパーで」は、まだ保存されていません。

</details>

#### 仕上げ

1. 「スーパーで」も保存します。タブ2の「一覧に戻る」から「Edit」を開き直し、タイトルが「牛乳を2本買う」になっていることを見てから、説明を書いて「Update」を押します。**タイトルと説明の両方が残る** ことを確かめてください。
2. 2回目にタブ2の保存が止められたのは、なぜですか。画面が送った `version` と、データベースの `version` を使って、自分の言葉で説明してください。

## 区切り3：未完了に戻す

### 演習5：同じ上限を2つの操作で守る

守るルールと、確かめる順番は、2節「未完了に戻す」で説明しました。ここでは、それを Service から画面まで作ります。

**① Service**　`TodoService` に `Todo unfinish(String todoId, String username);` を追加します。`TodoServiceImpl` には次のメソッドを足してください。Day17 の `findOne` は持ち主も調べます。状態が正しいときだけ `checkUnfinishedCount` でロックして数え、区切り2の `save` を使います。

```java
    @Override
    public Todo unfinish(String todoId, String username) {
        // TODO: 他人のものなら404、未完了なら e.td.todo.8003、上限なら e.td.todo.8001。
        //       この順に確かめ、完了済みの1件を未完了にして保存する。
        return null;
    }
```

**② `application-messages.properties`**：未完了に戻したときの成功と、B04 の業務エラーのメッセージを、Day17 で足した ToDo のメッセージの下に足します。

```properties
i.td.todo.0005 = ToDoを未完了に戻しました。
e.td.todo.8003 = このToDoはまだ完了していません。
```

**③ 画面と入力チェック**　完了済みの行だけに Unfinish を出します。`TodoForm` の `TodoUpdate` インタフェースの下に `public static interface TodoUnfinish {}` を足し、`todoId` の `@NotEmpty` のグループに `TodoUnfinish.class` を足します。

`TodoController` に `import com.example.todo.app.todo.TodoForm.TodoUnfinish;` を足し、クラスの最後に次のメソッドを追加します。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoController.java の最後に足すメソッド</summary>

```java
    /** Day18：未完了に戻す。 */
    @PostMapping("unfinish")
    public String unfinish(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUnfinish.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        try {
            todoService.unfinish(form.getTodoId(), userDetails.getUsername());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0005"));
        return "redirect:/todo/list";
    }
```

</details>
</div>

`list.jsp` の Edit リンクの下で、Finish ボタンを囲んでいる `<c:if test="${!todo.finished}">` から対応する `</c:if>` までを次に置き換えます。Delete は残します。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：list.jsp の Finish ボタンの部分</summary>

```jsp
                                    <c:choose>
                                        <c:when test="${todo.finished}">
                                            <form:form action="${pageContext.request.contextPath}/todo/unfinish" method="post"
                                                modelAttribute="todoForm" cssClass="inline">
                                                <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                                <form:button>Unfinish</form:button>
                                            </form:form>
                                        </c:when>
                                        <c:otherwise>
                                            <form:form action="${pageContext.request.contextPath}/todo/finish" method="post"
                                                modelAttribute="todoForm" cssClass="inline">
                                                <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                                <form:button>Finish</form:button>
                                            </form:form>
                                        </c:otherwise>
                                    </c:choose>
```

</details>
</div>

**④ テスト**　`TodoServiceImplTest` に次の2件を追加します。上限を調べるときだけ `lockAccount()` を呼びます。B04 はその前に判定するため、不要なモック設定をすると Mockito がエラーにします。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoServiceImplTest.java に足す2つのテスト</summary>

```java
    @Test
    void unfinish_完了済みを未完了に戻せる() {
        lockAccount();
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, true)));
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(4L);
        when(todoRepository.update(any())).thenReturn(true);

        assertFalse(todoService.unfinish("id-1", ME).isFinished());
    }

    @Test
    void unfinish_未完了のToDoは戻せない_B04() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.unfinish("id-1", ME));

        assertEquals("e.td.todo.8003", e.getResultMessages().getList().get(0).getCode());
    }
```

</details>
</div>

同じクラスに次の2件を自分で書きます。`fail` の static import は使い終わったら消します。

```java
    @Test
    void unfinish_未完了が5件なら戻せない_B01() {
        // TODO: 自分の完了済みを戻すとき、すでに5件あれば上限エラーとなり更新されない。
        fail("実装したら消す");
    }

    @Test
    void unfinish_他人のToDoは戻せない_B03() {
        // TODO: 他人の完了済みは「見つからない」と同じ例外になり、更新されない。
        fail("実装したら消す");
    }
```

`TodoControllerTest` の「完了にできる」を次の1件に置き換え、往復できることを調べます。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：TodoControllerTest.java の「完了にできる」と置き換えるテスト</summary>

```java
    @Test
    void 完了と未完了に戻すができる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/finish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());

        mockMvc.perform(post("/todo/unfinish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());
    }
```

</details>
</div>

**⑤ 同時実行の確認**

`src/test/java/com/example/todo/domain/service/todo/UnfinishRaceTest.java` を新しく作り、次のコードを貼り付けます。テスト用の利用者とデータは毎回作り、最後に片付けます。普段の開発用 PostgreSQL を起動しておきます。

<div class="paste-code" markdown="1">
<details markdown="1">
<summary>貼り付け用：UnfinishRaceTest.java</summary>

```java
package com.example.todo.domain.service.todo;

import org.junit.jupiter.api.Test;

class UnfinishRaceTest extends RaceFixture {
    @Test
    void 作成と未完了に戻す操作が重なっても5件まで_B01() throws Exception {
        race(() -> service.unfinish(finishedId, user));
    }
}
```

</details>
</div>

`mvn test -Dtest=UnfinishRaceTest` で、`UnfinishRaceTest` だけを動かします。このクラスのテストは1つなので、`Tests run: 1, Failures: 0, Errors: 0` になれば成功です。作成と「未完了に戻す」が同時に起きても、成功は片方だけです。Day17 の `CreateRaceTest.java` にある共通の準備処理を使うので、両方のファイルを残します。

続けて、クラスを指定しない `mvn test` で全部を動かします。41件成功したら、アプリに変更を反映します。Eclipse の人は Tomcat を再起動します。war ファイルの人は Tomcat を止め、`mvn package` で作り直した `todo.war` で `webapps` のものを置き換えてから起動します。

まず、未完了が5件なら1件を Finish で完了にします。完了済みが2件に足りなければ、作成してすぐ Finish を押す操作を繰り返します。次に新規作成で未完了を4件にそろえ、完了済みの1件を Unfinish で戻します。5件になったら、別の完了済みの1件を戻しても上限のメッセージが出て、完了済みのままになることを確認します。

**振り返り**　今日は、操作が重なる場面を2つ扱いました。

1. 演習2・4：同じ ToDo の **更新画面** を2つのタブで開き、それぞれで「Update」を押して保存する
2. 演習5の `UnfinishRaceTest`：同じ利用者の、別々の ToDo についての作成と「未完了に戻す」が、**同時に** 起きる

1 と 2 のそれぞれについて、**何を守っているか** と、**どの仕組みで守っているか** を説明してください。書けたら、解答ページの「演習5：振り返り」と比べます。

最後に、変更をコミットします。
