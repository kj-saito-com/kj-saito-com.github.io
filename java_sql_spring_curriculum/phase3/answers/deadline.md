---
layout: default
title: "発展B：期限日を設計して追加する - 解答例"
---
# 発展B：期限日を設計して追加する - 解答例

本編44件に8件を追加した52件が基準です。ファイル名と組み立て用の番号は旧版との対応のため `migration-day20.sql` と `checkpoints/day20` を使います。この課題は修了後に選んでください。

## 設計

| 層 | ファイル | 変えること |
|---|---|---|
| テーブル | `migration-day20.sql`、`schema.sql` | `todo` に `due_date DATE`（空でもよい） |
| Model | `Todo` | `dueDate`（`LocalDate`、`@DateTimeFormat(pattern = "yyyy/MM/dd")`）、`isOverdue(LocalDate today)` |
| Repository | `TodoRepository.xml` | `resultMap`・`selectColumns`・`create`・`update` に `due_date` |
| Service | `TodoServiceImpl` | `update` で画面の期限日を写す |
| Form・Controller | `TodoForm`、`TodoController` | `dueDate`（ISO 形式、B08 は作成のときだけ `@FutureOrPresent`）。`showPage` で `today`、`updateForm` で期限日を Form に入れる |
| 画面 | `todo/list.jsp`、`todo/updateForm.jsp`、`styles.css` | 期限日の入力欄、一覧の期限日の列と「期限切れ」 |
| メッセージ | `application-messages.properties` | `FutureOrPresent.todoForm.dueDate`、`typeMismatch.todoForm.dueDate`、項目名 `dueDate` |
| テスト | `TodoTest`、`TodoRepositoryDueDateTest`、`TodoDueDateControllerTest` | 期限切れの判定、期限日の登録・更新、B08、型変換のエラー |

`TodoMapper` は変えません。`TodoForm` と `Todo` の `dueDate` は名前も型（`LocalDate`）も同じなので、MapStruct が自動で詰め替えます。

## テーブルの変更

### `src/main/resources/database/migration-day20.sql`

```sql
-- 発展B：todo テーブルに期限日の列を足す。今までのToDoは消さずに残す。
-- 期限日は空でもよい列なので、既存の行は NULL（期限なし）になり、そのまま足せる。
ALTER TABLE todo ADD COLUMN due_date DATE;
```

### `src/main/resources/database/schema.sql`

```sql
-- 完成形（Day19まで）に、発展B（期限日）を足したテーブル。何度実行しても同じ状態になる。
DROP TABLE IF EXISTS todo;
DROP TABLE IF EXISTS account;

CREATE TABLE account (
    username    VARCHAR(128) PRIMARY KEY,
    password    VARCHAR(124) NOT NULL,
    first_name  VARCHAR(128) NOT NULL,
    last_name   VARCHAR(128) NOT NULL
);

CREATE TABLE todo (
    todo_id          VARCHAR(36)   PRIMARY KEY,
    username         VARCHAR(128)  NOT NULL REFERENCES account (username),
    todo_title       VARCHAR(30)   NOT NULL,
    todo_description VARCHAR(1000),
    finished         BOOLEAN       NOT NULL,
    created_at       TIMESTAMP     NOT NULL,
    version          INTEGER       NOT NULL DEFAULT 1,
    due_date         DATE
);

CREATE INDEX idx_todo_username_finished ON todo (username, finished);
```

## 期限日の判定と保存

### `src/main/java/com/example/todo/domain/model/Todo.java`

```java
package com.example.todo.domain.model;

import java.io.Serializable;
import java.time.LocalDate;
import java.time.LocalDateTime;

import org.springframework.format.annotation.DateTimeFormat;

/**
 * ToDo（todo テーブルの1行）。
 * todoId〜createdAt は Todoチュートリアルと同じ。username は Day17、todoDescription・version は Day18、dueDate は発展Bで追加。
 */
public class Todo implements Serializable {

    private static final long serialVersionUID = 1L;

    private String todoId;

    private String todoTitle;

    private boolean finished;

    /** 画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd HH:mm")
    private LocalDateTime createdAt;

    /** 持ち主のユーザー名（Day17）。 */
    private String username;

    /** 説明（Day18）。 */
    private String todoDescription;

    /** 期限日（発展B）。なくてもよい。画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd")
    private LocalDate dueDate;

    /** 楽観ロック用のバージョン番号（Day18）。 */
    private int version;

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

    public boolean isFinished() {
        return finished;
    }

    public void setFinished(boolean finished) {
        this.finished = finished;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
    }

    public LocalDate getDueDate() {
        return dueDate;
    }

    public void setDueDate(LocalDate dueDate) {
        this.dueDate = dueDate;
    }

    public int getVersion() {
        return version;
    }

    public void setVersion(int version) {
        this.version = version;
    }

    /**
     * 指定したユーザーの持ち物かどうかを返す（業務ルール B03 用）。
     * @param username ユーザー名
     * @return 持ち主が同じなら true
     */
    public boolean isOwnedBy(String username) {
        return this.username != null && this.username.equals(username);
    }

    /**
     * 期限切れかどうかを返す（発展B）。未完了で、期限日が today より前なら期限切れ。
     * 今日の日付を引数で受け取るのは、テストで日付を決めて確かめられるようにするため。
     * @param today 今日の日付
     * @return 期限切れなら true
     */
    public boolean isOverdue(LocalDate today) {
        return !finished && dueDate != null && dueDate.isBefore(today);
    }
}
```

### `src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<!-- namespace は Repository インタフェースの完全修飾名と同じにする -->
<mapper namespace="com.example.todo.domain.repository.todo.TodoRepository">

    <!-- 列（todo_id）と Todo のフィールド（todoId）の対応 -->
    <resultMap id="todoResultMap" type="Todo">
        <id property="todoId" column="todo_id" />
        <result property="todoTitle" column="todo_title" />
        <result property="finished" column="finished" />
        <result property="createdAt" column="created_at" />
        <result property="username" column="username" />
        <result property="todoDescription" column="todo_description" />
        <result property="version" column="version" />
        <result property="dueDate" column="due_date" />
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username,
        todo_description,
        version,
        due_date
    </sql>

    <!-- 検索条件。件数取得と一覧取得で同じ条件を使うので、共通にしておく（Day19） -->
    <sql id="whereByCriteria">
        <where>
            username = #{criteria.username}
            <if test="criteria.todoTitle != null and criteria.todoTitle != ''">
                <!-- %や_を含むタイトルでも正しく部分一致検索できるよう、TERASOLUNAの部品でエスケープする -->
                <bind name="todoTitleContaining"
                    value="@org.terasoluna.gfw.common.query.QueryEscapeUtils@toContainingCondition(criteria.todoTitle)" />
                AND todo_title LIKE #{todoTitleContaining} ESCAPE '~'
            </if>
            <if test="criteria.createdFrom != null">
                AND created_at >= #{criteria.createdFrom}
            </if>
            <if test="criteria.createdTo != null">
                AND created_at &lt; (CAST(#{criteria.createdTo} AS date) + 1)
            </if>
            <if test="criteria.finished != null">
                AND finished = #{criteria.finished}
            </if>
        </where>
    </sql>

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <select id="findPageByCriteria" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        <include refid="whereByCriteria" />
        ORDER BY
            created_at DESC, todo_id
        LIMIT #{pageable.pageSize}
        OFFSET #{pageable.offset}
    </select>

    <select id="countByCriteria" resultType="_long">
        SELECT
            COUNT(*)
        FROM
            todo
        <include refid="whereByCriteria" />
    </select>

    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username,
            todo_description,
            version,
            due_date
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username},
            #{todoDescription},
            1,
            #{dueDate}
        )
    </insert>

    <!-- 楽観ロック（Day18）：画面を開いたときの version と一致したときだけ更新し、version を1増やす。
         ほかの画面で先に更新されていると、0件更新になる（戻り値は false） -->
    <update id="update" parameterType="Todo">
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            todo_description = #{todoDescription},
            due_date = #{dueDate},
            finished = #{finished},
            version = version + 1
        WHERE
            todo_id = #{todoId}
            AND version = #{version}
    </update>

    <delete id="delete" parameterType="Todo">
        DELETE FROM
            todo
        WHERE
            todo_id = #{todoId}
    </delete>

    <select id="countByUsernameAndFinished" resultType="_long">
        SELECT
            COUNT(*)
        FROM
            todo
        WHERE
            username = #{username}
            AND finished = #{finished}
    </select>
</mapper>
```

### `src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java`

```java
package com.example.todo.domain.service.todo;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoCriteria;
import com.example.todo.domain.repository.todo.TodoRepository;

@Service
@Transactional
public class TodoServiceImpl implements TodoService {

    /** 業務ルール B01：未完了のToDoの上限。 */
    static final long MAX_UNFINISHED_COUNT = 5;

    private final TodoRepository todoRepository;

    private final AccountRepository accountRepository;

    public TodoServiceImpl(TodoRepository todoRepository, AccountRepository accountRepository) {
        this.todoRepository = todoRepository;
        this.accountRepository = accountRepository;
    }

    @Override
    @Transactional(readOnly = true)
    public Page<Todo> findPage(TodoCriteria criteria, Pageable pageable) {
        long total = todoRepository.countByCriteria(criteria);
        List<Todo> todos = total == 0 ? List.of()
                : todoRepository.findPageByCriteria(criteria, pageable);
        return new PageImpl<>(todos, pageable, total);
    }

    @Override
    @Transactional(readOnly = true)
    public Todo findOne(String todoId, String username) {
        // B03：他人のToDoのときも「見つからない」と同じ扱いにする（他人のToDoがあることを教えない）
        return todoRepository.findById(todoId)
                .filter(todo -> todo.isOwnedBy(username))
                .orElseThrow(() -> new ResourceNotFoundException(
                        ResultMessages.error().add("e.td.todo.5001", todoId)));
    }

    @Override
    public Todo create(Todo todo) {
        checkUnfinishedCount(todo.getUsername());

        // IDと作成日時は、画面から受け取らずにここで決める
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setCreatedAt(LocalDateTime.now());
        todo.setFinished(false);
        todo.setVersion(1);
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo update(Todo todo) {
        Todo current = findOne(todo.getTodoId(), todo.getUsername());
        current.setTodoTitle(todo.getTodoTitle());
        current.setTodoDescription(todo.getTodoDescription());
        current.setDueDate(todo.getDueDate()); // 発展B
        // version は画面から受け取った値を使う（画面を開いたあとに誰かが更新していたら、ここで食い違う）
        current.setVersion(todo.getVersion());
        return save(current);
    }

    @Override
    public Todo finish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        // B02：完了済みのToDoは完了にできない
        if (todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
        }
        todo.setFinished(true);
        return save(todo);
    }

    @Override
    public Todo unfinish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        // B04：未完了のToDoは未完了に戻せない
        if (!todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8003"));
        }
        checkUnfinishedCount(username);
        todo.setFinished(false);
        return save(todo);
    }

    @Override
    public void delete(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        todoRepository.delete(todo);
    }

    /**
     * 業務ルール B01 のチェック。
     * 件数を数える前にアカウント行をロックして、同じアカウントの処理が同時に進まないようにする。
     */
    private void checkUnfinishedCount(String username) {
        accountRepository.findByIdForUpdate(username)
                .orElseThrow(() -> new IllegalStateException("account not found: " + username));
        long unfinishedCount = todoRepository.countByUsernameAndFinished(username, false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }
    }

    /** 更新して、楽観ロックに失敗したら業務エラーにする（B05）。 */
    private Todo save(Todo todo) {
        if (!todoRepository.update(todo)) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8004"));
        }
        todo.setVersion(todo.getVersion() + 1);
        return todo;
    }
}
```

## 入力チェックと画面

### `src/main/java/com/example/todo/app/todo/TodoForm.java`

```java
package com.example.todo.app.todo;

import java.io.Serializable;
import java.time.LocalDate;

import jakarta.validation.constraints.FutureOrPresent;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import org.springframework.format.annotation.DateTimeFormat;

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

    /** 未完了に戻すときだけチェックするグループ（Day18）。 */
    public static interface TodoUnfinish {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class, TodoUnfinish.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class, TodoUpdate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoTitle;

    /** 説明（Day18）。 */
    @Size(max = 1000, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoDescription;

    /**
     * 期限日（発展B）。なくてもよい。
     * 画面の <input type="date"> は「2026-12-24」の形で送るので、ISO 形式（yyyy-MM-dd）で受け取る。
     * B08：作成するときは、過去の日付にできない（更新では、期限を過ぎたToDoの内容を直せるようにチェックしない）。
     */
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    @FutureOrPresent(groups = { TodoCreate.class })
    private LocalDate dueDate;

    /** 更新画面を開いたときのバージョン番号。hidden で持ち回る（Day18、楽観ロック用）。 */
    @NotNull(groups = { TodoUpdate.class })
    private Integer version;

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

    public LocalDate getDueDate() {
        return dueDate;
    }

    public void setDueDate(LocalDate dueDate) {
        this.dueDate = dueDate;
    }

    public Integer getVersion() {
        return version;
    }

    public void setVersion(Integer version) {
        this.version = version;
    }
}
```

### `src/main/java/com/example/todo/app/todo/TodoController.java`

```java
package com.example.todo.app.todo;

import java.time.LocalDate;

import jakarta.validation.groups.Default;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.WebDataBinder;
import org.springframework.web.bind.annotation.InitBinder;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.app.todo.TodoForm.TodoCreate;
import com.example.todo.app.todo.TodoForm.TodoDelete;
import com.example.todo.app.todo.TodoForm.TodoFinish;
import com.example.todo.app.todo.TodoForm.TodoUnfinish;
import com.example.todo.app.todo.TodoForm.TodoUpdate;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoCriteria;
import com.example.todo.domain.service.todo.TodoService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

@Controller
@RequestMapping("todo")
public class TodoController {

    /** 一覧の1ページの件数。 */
    private static final int PAGE_SIZE = 10;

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

    @ModelAttribute
    public TodoSearchForm setUpSearchForm() {
        return new TodoSearchForm();
    }

    @InitBinder("todoSearchForm")
    public void initSearchBinder(WebDataBinder binder) {
        binder.addValidators(new TodoSearchFormValidator());
    }

    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated TodoSearchForm todoSearchForm, BindingResult errors,
            @PageableDefault(size = PAGE_SIZE) Pageable pageable,
            Model model) {
        if (errors.hasErrors()) {
            return "todo/list";
        }
        return showPage(userDetails, todoSearchForm, pageable, model);
    }

    private String showPage(AccountUserDetails userDetails, TodoSearchForm todoSearchForm,
            Pageable pageable, Model model) {
        TodoCriteria criteria = beanMapper.map(todoSearchForm);
        criteria.setUsername(userDetails.getUsername());

        Page<Todo> page = todoService.findPage(criteria, pageable);
        model.addAttribute("page", page);
        // 期限切れの判定に使う今日の日付（発展B）
        model.addAttribute("today", LocalDate.now());
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、検索条件なしの1ページ目で一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return showPage(userDetails, new TodoSearchForm(), PageRequest.of(0, PAGE_SIZE), model);
    }

    @PostMapping("create")
    public String create(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoCreate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        Todo todo = beanMapper.map(todoForm);
        todo.setUsername(userDetails.getUsername());
        try {
            todoService.create(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0001"));
        return "redirect:/todo/list";
    }

    @PostMapping("finish")
    public String finish(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoFinish.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        try {
            todoService.finish(form.getTodoId(), userDetails.getUsername());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0002"));
        return "redirect:/todo/list";
    }

    @PostMapping("delete")
    public String delete(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoDelete.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        todoService.delete(form.getTodoId(), userDetails.getUsername());

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0003"));
        return "redirect:/todo/list";
    }

    /** Day18：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        Todo todo = todoService.findOne(todoId, userDetails.getUsername());

        TodoForm todoForm = new TodoForm();
        todoForm.setTodoId(todo.getTodoId());
        todoForm.setTodoTitle(todo.getTodoTitle());
        todoForm.setTodoDescription(todo.getTodoDescription());
        todoForm.setDueDate(todo.getDueDate()); // 発展B
        todoForm.setVersion(todo.getVersion());
        model.addAttribute(todoForm);
        return "todo/updateForm";
    }

    /** Day18：ToDoを更新する。 */
    @PostMapping("update")
    public String update(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUpdate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return "todo/updateForm";
        }

        Todo todo = beanMapper.map(todoForm);
        todo.setUsername(userDetails.getUsername());
        try {
            todoService.update(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return "todo/updateForm";
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0004"));
        return "redirect:/todo/list";
    }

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
}
```

### `src/main/webapp/WEB-INF/views/todo/list.jsp`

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
                    <%-- 期限日（発展B）。type="date" でブラウザのカレンダーから選べる --%>
                    <tr>
                        <th><form:label path="dueDate">期限日</form:label></th>
                        <td>
                            <form:input path="dueDate" type="date" />
                            <form:errors path="dueDate" cssClass="text-error" element="div" />
                        </td>
                    </tr>
                </table>
                <form:button>Create Todo</form:button>
            </form:form>
        </div>
        <hr />

        <%-- 検索フォーム（Day19）。検索条件を URL に残すため GET で送る --%>
        <form:form action="${pageContext.request.contextPath}/todo/list" method="get"
            modelAttribute="todoSearchForm" cssClass="search">
            <label for="searchTitle">タイトル</label>
            <form:input path="todoTitle" id="searchTitle" />
            <form:label path="finished">状態</form:label>
            <form:select path="finished">
                <form:option value="">すべて</form:option>
                <form:option value="false">未完了</form:option>
                <form:option value="true">完了</form:option>
            </form:select>
            <form:label path="createdFrom">作成日（開始）</form:label>
            <form:input path="createdFrom" type="date" />
            <form:errors path="createdFrom" cssClass="text-error" />
            <form:label path="createdTo">作成日（終了）</form:label>
            <form:input path="createdTo" type="date" />
            <form:errors path="createdTo" cssClass="text-error" />
            <form:button>検索</form:button>
        </form:form>

        <div id="todoList">
            <c:choose>
                <c:when test="${empty page}">
                    <p>検索条件を確かめてください。</p>
                </c:when>
                <c:when test="${page.totalElements == 0}">
                    <p>ToDoはありません。</p>
                </c:when>
                <%-- 最後のページより後ろ（例：10件しかないのに2ページ目）を開いたとき。件数表示が「10件中 11〜10件」のように
                     逆転しないよう、件数ではなくメッセージと1ページ目へのリンクを出す --%>
                <c:when test="${page.numberOfElements == 0}">
                    <p>このページにはToDoがありません（全${f:h(page.totalElements)}件）。
                        <a href="${pageContext.request.contextPath}/todo/list?page=0&amp;size=${f:h(page.size)}&amp;${f:query(todoSearchForm)}">1ページ目に戻る</a>
                    </p>
                </c:when>
                <c:otherwise>
                    <p>${f:h(page.totalElements)}件中 ${f:h(page.number * page.size + 1)}〜${f:h(page.number * page.size + page.numberOfElements)}件</p>
                    <table class="todo-list">
                        <tr>
                            <th>タイトル</th>
                            <th>説明</th>
                            <th>期限日</th>
                            <th>作成日時</th>
                            <th>操作</th>
                        </tr>
                        <c:forEach items="${page.content}" var="todo">
                            <tr>
                                <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                                <td class="${todo.finished ? 'strike' : ''}">${f:h(todo.todoTitle)}</td>
                                <td>${f:h(todo.todoDescription)}</td>
                                <%-- spring:eval は Todo の @DateTimeFormat に従って日時を整形し、HTMLエスケープもする --%>
                                <%-- 期限日（発展B）。期限切れ（未完了で今日より前）なら目立たせる --%>
                                <td>
                                    <spring:eval expression="todo.dueDate" />
                                    <c:if test="${todo.isOverdue(today)}"><span class="overdue">期限切れ</span></c:if>
                                </td>
                                <td><spring:eval expression="todo.createdAt" /></td>
                                <td>
                                    <a href="${pageContext.request.contextPath}/todo/updateForm?todoId=${f:u(todo.todoId)}">Edit</a>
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
                                    <form:form action="${pageContext.request.contextPath}/todo/delete" method="post"
                                        modelAttribute="todoForm" cssClass="inline" onsubmit="return confirm('Delete this Todo?');">
                                        <form:hidden path="todoId" value="${f:h(todo.todoId)}" />
                                        <form:button>Delete</form:button>
                                    </form:form>
                                </td>
                            </tr>
                        </c:forEach>
                    </table>

                    <%-- ページ切り替えのリンク（Day19）。作成などのエラーで表示し直したときも一覧を開くよう、
                         pathTmpl でリンク先を決める。criteriaQuery で検索条件もリンクに付ける --%>
                    <t:pagination page="${page}" outerElementClass="pagination"
                        pathTmpl="${pageContext.request.contextPath}/todo/list"
                        criteriaQuery="${f:query(todoSearchForm)}" />
                </c:otherwise>
            </c:choose>
        </div>
        <p><a href="${pageContext.request.contextPath}/">Home</a></p>
    </div>
</body>
</html>
```

### `src/main/webapp/WEB-INF/views/todo/updateForm.jsp`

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

        <%-- 業務エラー（ほかの画面で更新済み）のメッセージ --%>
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
                <%-- 期限日（発展B） --%>
                <tr>
                    <th><form:label path="dueDate">期限日</form:label></th>
                    <td>
                        <form:input path="dueDate" type="date" />
                        <form:errors path="dueDate" cssClass="text-error" element="div" />
                    </td>
                </tr>
            </table>
            <%-- どのToDoを更新するかと、楽観ロック用のバージョン番号を送り返す --%>
            <form:hidden path="todoId" />
            <form:hidden path="version" />
            <form:button>Update</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
```

### `src/main/resources/i18n/application-messages.properties`

```properties
e.xx.fw.5001 = Resource not found.

e.xx.fw.7001 = Illegal screen flow detected!
e.xx.fw.7002 = CSRF attack detected!
e.xx.fw.7003 = Access Denied detected!
e.xx.fw.7004 = Missing CSRF detected!

e.xx.fw.8001 = Business error occurred!

e.xx.fw.9001 = System error occurred!
e.xx.fw.9002 = Data Access error!

# typemismatch
typeMismatch="{0}" is invalid.
typeMismatch.int="{0}" must be an integer.
typeMismatch.double="{0}" must be a double.
typeMismatch.float="{0}" must be a float.
typeMismatch.long="{0}" must be a long.
typeMismatch.short="{0}" must be a short.
typeMismatch.boolean="{0}" must be a boolean.
typeMismatch.java.lang.Integer="{0}" must be an integer.
typeMismatch.java.lang.Double="{0}" must be a double.
typeMismatch.java.lang.Float="{0}" must be a float.
typeMismatch.java.lang.Long="{0}" must be a long.
typeMismatch.java.lang.Short="{0}" must be a short.
typeMismatch.java.lang.Boolean="{0}" is not a boolean.
typeMismatch.java.time.LocalDateTime="{0}" is not a date.
typeMismatch.java.lang.Enum="{0}" is not a valid value.
# ---------------------------------------------------------------------------
# ToDoアプリのメッセージ（Day17。アカウントのものは発展A。コードの付け方は統一仕様の 5.6 を参照）
# ---------------------------------------------------------------------------
i.td.todo.0001 = ToDoを作成しました。
i.td.todo.0002 = ToDoを完了にしました。
i.td.todo.0003 = ToDoを削除しました。
i.td.todo.0004 = ToDoを更新しました。
i.td.todo.0005 = ToDoを未完了に戻しました。
e.td.todo.5001 = ToDoが見つかりません。（ID：{0}）
e.td.todo.8001 = 未完了のToDoは{0}件までです。どれかを完了にしてから操作してください。
e.td.todo.8002 = このToDoはすでに完了しています。
e.td.todo.8003 = このToDoはまだ完了していません。
e.td.todo.8004 = ほかの画面で先に更新されました。一覧からやり直してください。

# ---------------------------------------------------------------------------
# 入力チェックのメッセージ
# {0} には項目名が入る（下の「項目名」で定義）。{1}以降にはアノテーションの属性値が
# 属性名のアルファベット順に入る（@Size なら {1}=max、{2}=min）。
# ---------------------------------------------------------------------------
NotNull = {0}を入力してください。
NotEmpty = {0}を入力してください。
NotBlank = {0}を入力してください。
Size.todoForm.todoTitle = {0}は{2}〜{1}文字で入力してください。
Size.todoForm.todoDescription = {0}は{1}文字以内で入力してください。

# 項目名（エラーメッセージの {0} に入る）
todoTitle = タイトル
todoDescription = 説明

FutureOrPresent.todoForm.dueDate = {0}には今日以降の日付を入力してください。
typeMismatch.todoForm.dueDate = {0}は日付で入力してください。
dueDate = 期限日

e.td.todo.8005 = 終了日は開始日以降の日付を入力してください。
typeMismatch.todoSearchForm.createdFrom = 開始日を正しい日付で入力してください。
typeMismatch.todoSearchForm.createdTo = 終了日を正しい日付で入力してください。
```

## 期限日のテスト

### `src/test/java/com/example/todo/domain/model/TodoTest.java`

```java
package com.example.todo.domain.model;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;

import org.junit.jupiter.api.Test;

/**
 * Todo の期限切れの判定（発展B）のテスト。データベースも Spring も使わない。
 */
class TodoTest {

    static final LocalDate TODAY = LocalDate.of(2026, 12, 2);

    @Test
    void 未完了で期限日が今日より前なら期限切れ() {
        assertTrue(todo(false, TODAY.minusDays(1)).isOverdue(TODAY));
    }

    @Test
    void 期限日が今日なら期限切れではない() {
        assertFalse(todo(false, TODAY).isOverdue(TODAY));
    }

    @Test
    void 完了済みや期限日なしなら期限切れではない() {
        assertFalse(todo(true, TODAY.minusDays(1)).isOverdue(TODAY));
        assertFalse(todo(false, null).isOverdue(TODAY));
    }

    private Todo todo(boolean finished, LocalDate dueDate) {
        Todo todo = new Todo();
        todo.setFinished(finished);
        todo.setDueDate(dueDate);
        return todo;
    }
}
```

### `src/test/java/com/example/todo/domain/repository/todo/TodoRepositoryDueDateTest.java`

```java
package com.example.todo.domain.repository.todo;

import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.time.LocalDate;
import java.time.LocalDateTime;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;

/**
 * 期限日（発展B）の登録・更新のテスト。
 */
@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class TodoRepositoryDueDateTest {

    static final LocalDateTime NOW = LocalDateTime.of(2026, 4, 1, 9, 0);

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    AccountRepository accountRepository;

    @BeforeEach
    void setUp() {
        account(accountRepository, "due_me");
    }

    @Test
    void 期限日なしで登録できる() {
        Todo todo = todo(todoRepository, "due_me", "期限なし", false, NOW);

        assertNull(todoRepository.findById(todo.getTodoId()).orElseThrow().getDueDate());
    }

    @Test
    void 期限日を更新して取得できる() {
        Todo todo = todo(todoRepository, "due_me", "期限あり", false, NOW);
        todo.setDueDate(LocalDate.of(2026, 12, 24));

        todoRepository.update(todo);

        assertEquals(LocalDate.of(2026, 12, 24),
                todoRepository.findById(todo.getTodoId()).orElseThrow().getDueDate());
    }
}
```

### `src/test/java/com/example/todo/app/todo/TodoDueDateControllerTest.java`

```java
package com.example.todo.app.todo;

import static com.example.todo.domain.repository.TestData.account;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.time.LocalDate;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

/**
 * 期限日（発展B）の画面のテスト。
 */
class TodoDueDateControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    Account me;

    @BeforeEach
    void setUp() {
        me = account(accountRepository, "due_web_me");
    }

    RequestPostProcessor loginAs(Account account) {
        return user(new AccountUserDetails(account));
    }

    @Test
    void 期限日を付けて作成できる() throws Exception {
        LocalDate tomorrow = LocalDate.now().plusDays(1);
        // <input type="date"> と同じ「yyyy-MM-dd」の形で送る
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限あり").param("dueDate", tomorrow.toString()))
                .andExpect(redirectedUrl("/todo/list"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me))).andReturn();
        Page<?> page = (Page<?>) result.getModelAndView().getModel().get("page");
        assertEquals(tomorrow, ((Todo) page.getContent().get(0)).getDueDate());
    }

    @Test
    void 過去の期限日では作成できない_B08() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限切れ").param("dueDate", LocalDate.now().minusDays(1).toString()))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "dueDate", "FutureOrPresent"));
    }

    @Test
    void 日付でない値はエラーになる() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限").param("dueDate", "あした"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "dueDate", "typeMismatch"));
    }
}
```

### `styles.css`

期限切れの表示に使うスタイルです。

```css
/* @import url(https://fonts.googleapis.com/css?family=Lato:300italic,700italic,300,700); */

body {
    padding: 50px;
    font: 14px/1.5 Lato, "Helvetica Neue", Helvetica, Arial, sans-serif;
    color: #777;
    font-weight: 300;
}

h1,
h2,
h3,
h4,
h5,
h6 {
    color: #222;
    margin: 0 0 20px;
}

p,
ul,
ol,
table,
pre,
dl {
    margin: 0 0 20px;
}

h1,
h2,
h3 {
    line-height: 1.1;
}

h1 {
    font-size: 28px;
}

h2 {
    color: #393939;
}

h3,
h4,
h5,
h6 {
    color: #494949;
}

a {
    color: #39c;
    font-weight: 400;
    text-decoration: none;
}

a small {
    font-size: 11px;
    color: #777;
    margin-top: -0.6em;
    display: block;
}

.wrapper {
    width: 860px;
    margin: 0 auto;
}

blockquote {
    border-left: 1px solid #e5e5e5;
    margin: 0;
    padding: 0 0 0 20px;
    font-style: italic;
}

code,
pre {
    font-family: Monaco, Bitstream Vera Sans Mono, Lucida Console, Terminal;
    color: #333;
    font-size: 12px;
}

pre {
    padding: 8px 15px;
    background: #f8f8f8;
    border-radius: 5px;
    border: 1px solid #e5e5e5;
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th,
td {
    text-align: left;
    padding: 5px 10px;
    border-bottom: 1px solid #e5e5e5;
}

dt {
    color: #444;
    font-weight: 700;
}

th {
    color: #444;
}

img {
    max-width: 100%;
}

header {
    width: 270px;
    float: left;
    position: fixed;
}

header ul {
    list-style: none;
    height: 40px;

    padding: 0;

    background: #eee;
    background: -moz-linear-gradient(top, #f8f8f8 0%, #dddddd 100%);
    background: -webkit-gradient(linear, left top, left bottom, color-stop(0%, #f8f8f8), color-stop(100%, #dddddd));
    background: -webkit-linear-gradient(top, #f8f8f8 0%, #dddddd 100%);
    background: -o-linear-gradient(top, #f8f8f8 0%, #dddddd 100%);
    background: -ms-linear-gradient(top, #f8f8f8 0%, #dddddd 100%);
    background: linear-gradient(top, #f8f8f8 0%, #dddddd 100%);

    border-radius: 5px;
    border: 1px solid #d2d2d2;
    box-shadow: inset #fff 0 1px 0, inset rgba(0, 0, 0, 0.03) 0 -1px 0;
    width: 270px;
}

header li {
    width: 89px;
    float: left;
    border-right: 1px solid #d2d2d2;
    height: 40px;
}

header ul a {
    line-height: 1;
    font-size: 11px;
    color: #999;
    display: block;
    text-align: center;
    padding-top: 6px;
    height: 40px;
}

strong {
    color: #222;
    font-weight: 700;
}

header ul li + li {
    width: 88px;
    border-left: 1px solid #fff;
}

header ul li + li + li {
    border-right: none;
    width: 89px;
}

header ul a strong {
    font-size: 14px;
    display: block;
    color: #222;
}

section {
    width: 500px;
    float: right;
    padding-bottom: 50px;
}

small {
    font-size: 11px;
}

hr {
    border: 0;
    background: #e5e5e5;
    height: 1px;
    margin: 0 0 20px;
}

footer {
    width: 270px;
    float: left;
    position: fixed;
    bottom: 50px;
}

@media print, screen and (max-width: 960px) {
    div.wrapper {
        width: auto;
        margin: 0;
    }

    header,
    section,
    footer {
        float: none;
        position: static;
        width: auto;
    }

    header {
        padding-right: 320px;
    }

    section {
        border: 1px solid #e5e5e5;
        border-width: 1px 0;
        padding: 20px 0;
        margin: 0 0 20px;
    }

    header a small {
        display: inline;
    }

    header ul {
        position: absolute;
        right: 50px;
        top: 52px;
    }
}

@media print, screen and (max-width: 720px) {
    body {
        word-wrap: break-word;
    }

    header {
        padding: 0;
    }

    header ul,
    header p.view {
        position: static;
    }

    pre,
    code {
        word-wrap: normal;
    }
}

@media print, screen and (max-width: 480px) {
    body {
        padding: 15px;
    }

    header ul {
        display: none;
    }
}

@media print {
    body {
        padding: 0.4in;
        font-size: 12pt;
        color: #444;
    }
}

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
.overdue { color: #a94442; font-weight: 700; }
```
