---
layout: default
title: "Day 15: アプリケーション層（Controller、Form、入力チェック、JSP） - 解答例"
---
# Day 15: アプリケーション層（Controller、Form、入力チェック、JSP） - 解答例

このページのコードは、1周目の完成版 [`reference-app/round1`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/round1) から取っています。

`TodoControllerTest` だけは、完成版（Day16 でログインを付けたもの）と違い、ログインしていない状態でリクエストを送る Day15 の時点の版です。[`reference-app/checkpoints/day15`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/checkpoints/day15) から取っています。GitHub Actions で、Day15 の時点の状態を組み立ててビルド・テストし、さらに Tomcat で起動して画面から作成・完了・削除ができることを毎回確かめています。

## 演習1: Form を作る

### `src/main/java/com/example/todo/app/todo/TodoForm.java`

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

    /** 完了のときだけチェックするグループ。 */
    public static interface TodoFinish {
    }

    /** 削除のときだけチェックするグループ。 */
    public static interface TodoDelete {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class })
    private String todoTitle;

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
}
```

## 演習2: Mapper を作る

### `src/main/java/com/example/todo/app/todo/TodoMapper.java`

```java
package com.example.todo.app.todo;

import org.mapstruct.Mapper;
import org.mapstruct.Mapping;

import com.example.todo.domain.model.Todo;

/**
 * TodoForm から Todo への詰め替え（MapStruct が実装クラスを自動で作る）。
 */
@Mapper
public interface TodoMapper {

    @Mapping(target = "createdAt", ignore = true)
    @Mapping(target = "finished", ignore = true)
    Todo map(TodoForm form);
}
```

## 演習3: Controller を作る

### `src/main/java/com/example/todo/app/todo/TodoController.java`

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

    @PostMapping("finish")
    public String finish(@Validated({ Default.class, TodoFinish.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return list(model);
        }

        try {
            todoService.finish(form.getTodoId());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return list(model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add(
                ResultMessage.fromText("Finished successfully!")));
        return "redirect:/todo/list";
    }

    @PostMapping("delete")
    public String delete(@Validated({ Default.class, TodoDelete.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return list(model);
        }

        try {
            todoService.delete(form.getTodoId());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return list(model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add(
                ResultMessage.fromText("Deleted successfully!")));
        return "redirect:/todo/list";
    }
}
```

### 解説

1. **`finish` と `delete` の形は `create` と同じ**です。入力チェック → Service の呼び出し（業務エラーなら一覧に戻す）→ 成功メッセージをフラッシュ属性に入れてリダイレクト、の順です。
2. **`ResourceNotFoundException` は `catch` しません。** `BusinessException` だけを `catch` しているので、存在しない ID のときの `ResourceNotFoundException` は Controller の外に出ていき、ブランクプロジェクトの `SystemExceptionResolver` が「Resource Not Found Error!」の画面（404）を表示します。
3. **エラーのとき `return list(model);` とする理由**：一覧画面には ToDo の一覧（`todos`）が必要です。`return "todo/list";` だけだと、`todos` が Model に入っていないので、一覧が空になってしまいます。

## 演習4: 一覧画面の JSP を作る

### `src/main/webapp/WEB-INF/views/todo/list.jsp`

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
        <%-- 処理結果のメッセージ（成功・業務エラー）を表示する --%>
        <t:messagesPanel />

        <%-- 作成フォーム --%>
        <form:form action="${pageContext.request.contextPath}/todo/create" method="post" modelAttribute="todoForm">
            <form:input path="todoTitle" />
            <form:errors path="todoTitle" cssClass="text-error" />
            <form:button>Create Todo</form:button>
        </form:form>
    </div>
    <hr />
    <div id="todoList">
        <ul>
            <c:forEach items="${todos}" var="todo">
                <li>
                    <c:choose>
                        <c:when test="${todo.finished}">
                            <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                            <span class="strike">${f:h(todo.todoTitle)}</span>
                        </c:when>
                        <c:otherwise>
                            ${f:h(todo.todoTitle)}
                            <form:form action="${pageContext.request.contextPath}/todo/finish" method="post"
                                modelAttribute="todoForm" cssClass="inline">
                                <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                <form:button>Finish</form:button>
                            </form:form>
                        </c:otherwise>
                    </c:choose>
                    <form:form action="${pageContext.request.contextPath}/todo/delete" method="post"
                        modelAttribute="todoForm" cssClass="inline" onsubmit="return confirm('Delete this Todo?');">
                        <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                        <form:button>Delete</form:button>
                    </form:form>
                </li>
            </c:forEach>
        </ul>
    </div>
    <p><a href="${pageContext.request.contextPath}/">Home</a></p>
</body>
</html>
```

### 解説

1. `<t:messagesPanel />` は、Model（またはフラッシュ属性）に `resultMessages` という名前で入っているメッセージを表示します。Controller の `model.addAttribute(e.getResultMessages())` や `attributes.addFlashAttribute(ResultMessages.success()…)` で入れたものです。
2. 完了・削除のフォームでも `modelAttribute="todoForm"` を指定しています。入力エラーで一覧に戻ったとき、どのフォームも同じ `todoForm` を参照するので、作成フォームに入力した値が残ります。
3. 削除の `onsubmit="return confirm(…);"` は、ブラウザの確認ダイアログで「キャンセル」を押すと `false` になり、送信が取りやめになります。

## 演習5: Controller をテストする

### `pom.xml`（追加した部分）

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

### `src/test/java/com/example/todo/app/WebTestSupport.java`（問題ページと同じ）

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

### `src/test/java/com/example/todo/app/todo/TodoControllerTest.java`（Day15 の時点）

```java
package com.example.todo.app.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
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
 * Day16 でログインを作ったら、各リクエストに .with(demo()) を付けて「demo でログイン中」にする。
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
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "牛乳を買う"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        List<Todo> todos = todosOnList();
        assertEquals(1, todos.size());
        assertEquals("牛乳を買う", todos.get(0).getTodoTitle());
    }

    @Test
    void タイトルが31文字だと作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "a".repeat(31)))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "todoTitle", "Size"));
    }

    @Test
    void 未完了が5件あると作成できない_B01() throws Exception {
        for (int i = 0; i < 5; i++) {
            mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "ToDo" + i));
        }
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "6件目"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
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
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "ToDo"));
        String todoId = todosOnList().get(0).getTodoId();

        mockMvc.perform(post("/todo/delete").with(csrf()).param("todoId", todoId))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todoId).isPresent());
    }

    @Test
    void 存在しないToDoを削除しようとすると404() throws Exception {
        mockMvc.perform(post("/todo/delete").with(csrf()).param("todoId", "no-such-id"))
                .andExpect(status().isNotFound());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        mockMvc.perform(post("/todo/create").param("todoTitle", "ToDo"))
                .andExpect(status().isForbidden());
    }

    @SuppressWarnings("unchecked")
    private List<Todo> todosOnList() throws Exception {
        MvcResult result = mockMvc.perform(get("/todo/list"))
                .andExpect(status().isOk())
                .andReturn();
        return new ArrayList<>((Collection<Todo>) result.getModelAndView().getModel().get("todos"));
    }
}
```

### 実行結果

```
[INFO] Tests run: 19, Failures: 0, Errors: 0, Skipped: 0
```

### よくあるエラー

| 起きたこと | 原因と対処 |
|---|---|
| テストが `403` で失敗する、画面で「Invalid CSRF Token」などのエラー画面が出る | POST に CSRF トークンが付いていない。テストでは `.with(csrf())` を付ける。JSP では普通の `<form>` ではなく `<form:form>` を使う |
| `No qualifying bean of type 'com.example.todo.app.todo.TodoMapper'` | MapStruct の実装クラス（`TodoMapperImpl`）が、Eclipse のビルドで作られていない。下の「TodoMapper の Bean が見つからないとき」の順に直す |
| 入力エラーのはずが、エラー画面（400 など）になる | `BindingResult` が Form のすぐ後ろの引数になっていない |
| 一覧画面の URL で 404 | URL は `http://localhost:8080/todo/todo/list`（最初の `/todo` はアプリ名、次の `/todo/list` は `@RequestMapping("todo")` と `@GetMapping("list")`） |
| 入力エラーで一覧に戻ると、一覧が空になる | エラーのときに `return "todo/list";` としている。`return list(model);` にする |

#### TodoMapper の Bean が見つからないとき

`mvn test` は通るのに、Eclipse の Tomcat で起動すると `No qualifying bean of type 'com.example.todo.app.todo.TodoMapper' available` になるときは、Eclipse の注釈処理の設定が原因です。Maven は Eclipse の設定に関係なく `mapstruct-processor` を動かして `TodoMapperImpl` を作りますが、Eclipse は設定が「構成/実行しない」のままだと作らないので、Tomcat に渡るクラスに `TodoMapperImpl` が入りません。次の順に直します。

1. 「ウィンドウ」→「設定」（Macは「Eclipse」→「設定」）→「Maven」→「注釈処理」で、「JDT APT を自動的に構成する (ビルドは高速だが Maven ビルドと結果が異なる可能性あり)」が選ばれているか確かめます。初期設定は「pom.xml から注釈処理を自動的に構成/実行しない」です。違っていれば選び直して、「適用して閉じる」を押します。
2. プロジェクトを右クリック →「Maven」→「プロジェクトの更新」を選び、「OK」を押します。設定を変えただけでは、すでにインポートしたプロジェクトには反映されません。
3. Eclipse が `TodoMapperImpl.java` を作ったことを確かめます。`mvn test` を実行したあとは、Maven が作った同じ名前のファイルが残っているので、いったん消してから Eclipse に作り直させます。
   - プロジェクトを右クリック →「プロパティ」→「Java コンパイラー」→「注釈処理」で、「プロジェクト固有の設定を可能にする」と「注釈処理を使用可能にする」にチェックが入っていることを確かめます。入っていなければ、手順1・2をやり直します。
   - Tomcat を止めます。プロジェクト・エクスプローラーで `target/generated-sources/annotations` の `com.example.todo.app.todo` の下に `TodoMapperImpl.java` があれば、右クリック →「削除」で消します。
   - メニューの「プロジェクト」→「クリーン」で `todo` プロジェクトを選び、「クリーン」を押します。Eclipse がプロジェクトをビルドし直します。
   - 右下の進み具合の表示が消えたら、`TodoMapperImpl.java` がもう一度できていることを確かめます。できていれば、Eclipse の注釈処理が動いています。
4. 「サーバー」ビューで Tomcat を右クリック →「クリーン」を押してから、Tomcat を再起動します。

## 演習6: ブラウザで動かす

1. 作成・完了・削除ができ、削除では確認ダイアログが出ます。完了にした ToDo は、取り消し線で表示されます。メッセージは、順に `Created successfully!`、`Finished successfully!`、`Deleted successfully!` です。テストでは、成功メッセージがあることだけを確かめていて、文言は見ていないので、取り違えは画面で確かめます。
2. 空のタイトルや31文字のタイトルでは、入力欄の横に「1 から 30 の間のサイズにしてください」と表示されます（`@Size` の、もともと用意されているメッセージ。ブラウザの言語が英語なら `size must be between 1 and 30`。項目名の入った分かりやすい文にするのは Day17）。
3. 開発者ツールでは、`create`（ステータス 302、レスポンスヘッダに `Location: /todo/todo/list`）のあとに、`list`（200）が送られています。
4. 作成した直後の画面は `GET /todo/list` の結果なので、F5 で再読み込みしても、もう一度送られるのは GET だけです。ToDo は二重に作成されません。（リダイレクトせずに画面を返していると、再読み込みのときにブラウザが「フォームを再送信しますか」と聞き、OK すると同じ POST がもう一度送られます。）
5. 一覧には `<b>太字</b>` と、**入力した文字のまま** 表示されます（太字にはなりません）。ページのソースでは `&lt;b&gt;太字&lt;/b&gt;` となっています。`f:h()` が `<` と `>` を `&lt;` と `&gt;` に変えたので、ブラウザはタグではなく文字として表示しています。`f:h()` を付け忘れると、本当に太字で表示されます。これが `<script>` だったら、入力した人が書いたプログラムが、ほかの人のブラウザで動いてしまいます（XSS）。完了済みにしたあとも、取り消し線が付くだけで、同じように文字のまま表示されます。
6. 一覧の画面がもう一度表示され、ToDo は変わりません。`todoId` に付けた `@NotEmpty` でエラーになり、Service を呼ばずに `return list(model);` に進んだためです。この一覧には `todoId` の `<form:errors>` を置いていないので、エラーのメッセージは出ません。入力チェックが働いていないと、空の ID で ToDo を探しに行き、`ResourceNotFoundException` が投げられて「Resource Not Found Error!」の画面（404）になります。
7. `TodoServiceImpl.create` の行が出ます。`TodoServiceImpl` のクラスに `@Transactional` がないと、この行は出ません。`findAll` には、メソッドに `@Transactional(readOnly = true)` を付けたので、クラスに付け忘れていても `TodoServiceImpl.findAll` の行は出ます。`create` の行を探すのはこのためです。
8. 未完了が5件ある状態で作成すると、`[E001] The count of un-finished Todo must not be over 5.` と表示されます。
