---
layout: default
title: "Day 17: メッセージ、既存データの移行、持ち主と行ロック - 解答例"
---
# Day 17: メッセージ、既存データの移行、持ち主と行ロック - 解答例

区切りごとに、その時点で動くコードを載せています。最後に足す同時実行テストは問題ページのものをそのまま使います。

## 区切り1：メッセージをファイルに移す

<!-- answer-state: 17-1 -->

演習1の終わりのコードです。

### `ApplicationContextConfig.java`（`messageSource` メソッド）

```java
    /**
     * Configure {@link MessageSource} bean.
     * @return Bean of configured {@link ResourceBundleMessageSource}
     */
    @Bean("messageSource")
    public MessageSource messageSource() {
        ResourceBundleMessageSource bean = new ResourceBundleMessageSource();
        bean.setBasenames("i18n/application-messages");
        // メッセージファイルは UTF-8 で書く（日本語をそのまま書けるようにする）
        bean.setDefaultEncoding("UTF-8");
        return bean;
    }
```

### `src/main/resources/i18n/application-messages.properties`

ブランクプロジェクトに最初からあるメッセージ（`e.xx.fw.*`）は、そのまま残しています。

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
e.td.todo.5001 = ToDoが見つかりません。（ID：{0}）
e.td.todo.8001 = 未完了のToDoは{0}件までです。どれかを完了にしてから操作してください。
e.td.todo.8002 = このToDoはすでに完了しています。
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
```

### `src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java`（変えたメソッド）

```java
    private Todo findOne(String todoId) {
        return todoRepository.findById(todoId).orElseThrow(() -> new ResourceNotFoundException(
                ResultMessages.error().add("e.td.todo.5001", todoId)));
    }

    // ...

    @Override
    public Todo create(Todo todo) {
        // B01：未完了のToDoは5件まで
        long unfinishedCount = todoRepository.countByFinished(false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }

        // IDと作成日時は、画面から受け取らずにここで決める
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setCreatedAt(LocalDateTime.now());
        todo.setFinished(false);

        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo finish(String todoId) {
        Todo todo = findOne(todoId);
        // B02：完了済みのToDoは完了にできない
        if (todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
        }
        todo.setFinished(true);
        todoRepository.update(todo);
        return todo;
    }
```

自分で書き換えたのは、`finish` の業務エラーです。値を入れない文言なので、コードだけを渡します。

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

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0001"));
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

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0002"));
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

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0003"));
        return "redirect:/todo/list";
    }
}
```

### `src/test/java/com/example/todo/domain/service/todo/TodoServiceImplTest.java`（変えたテスト）

```java
    @Test
    void create_未完了が5件なら作成できない_B01() {
        when(todoRepository.countByFinished(false)).thenReturn(5L);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(new Todo()));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).create(any());
    }

    // ...

    @Test
    void finish_完了済みなら業務エラー_B02() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", true)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.finish("id-1"));

        assertEquals("e.td.todo.8002", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).update(any());
    }
```

## 区切り2：ToDo の持ち主

<!-- answer-state: 17-2 -->

演習2〜4の終わりのコードです。1周目の `findAll` と `countByFinished` は、もうありません。

### `src/main/resources/database/migration-day17.sql`

```sql
-- Day17：1周目（round1）の todo テーブルを、2周目の形に変える。
-- 1周目で作ったToDoは消さずに引き継ぐ。持ち主が決まっていないので、初期アカウント demo のものにする。
-- 1つのトランザクションにまとめ、途中で失敗したら何も変わらないようにする。
BEGIN;

-- ① 持ち主の列を足す。この時点では NOT NULL を付けない（既存の行は値が空なので、付けると失敗する）
ALTER TABLE todo ADD COLUMN username VARCHAR(128);

-- ② 既存の行の持ち主を demo にする
UPDATE todo SET username = 'demo' WHERE username IS NULL;

-- ③ 全部の行に値が入ったので、NOT NULL と外部キーを付ける
ALTER TABLE todo ALTER COLUMN username SET NOT NULL;
ALTER TABLE todo ADD CONSTRAINT todo_username_fkey FOREIGN KEY (username) REFERENCES account (username);

-- ④ 説明の列を足す（空でもよい列なので、そのまま足せる）
ALTER TABLE todo ADD COLUMN todo_description VARCHAR(1000);

-- ⑤ 楽観ロック用のバージョン番号の列を足す。DEFAULT 1 があるので、既存の行には 1 が入る
ALTER TABLE todo ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- ⑥ 「自分の未完了のToDoを数える」検索を速くするインデックス
CREATE INDEX idx_todo_username_finished ON todo (username, finished);

COMMIT;
```

### `src/main/resources/database/schema.sql`

`todo` が `account` を参照するので、`DROP TABLE` は `todo` → `account`、`CREATE TABLE` は `account` → `todo` の順にします。

```sql
-- 完成形（Day19まで）のテーブル。何度実行しても同じ状態になる。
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
    version          INTEGER       NOT NULL DEFAULT 1
);

CREATE INDEX idx_todo_username_finished ON todo (username, finished);
```

### `src/main/java/com/example/todo/domain/model/Todo.java`

```java
package com.example.todo.domain.model;

import java.io.Serializable;
import java.time.LocalDateTime;

/**
 * ToDo（todo テーブルの1行）。
 * todoId〜createdAt は Todoチュートリアルと同じ。username は Day17 で追加。
 */
public class Todo implements Serializable {

    private static final long serialVersionUID = 1L;

    private String todoId;

    private String todoTitle;

    private boolean finished;

    private LocalDateTime createdAt;

    /** 持ち主のユーザー名（Day17）。 */
    private String username;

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

    /**
     * 指定したユーザーの持ち物かどうかを返す（業務ルール B03 用）。
     * @param username ユーザー名
     * @return 持ち主が同じなら true
     */
    public boolean isOwnedBy(String username) {
        return this.username != null && this.username.equals(username);
    }
}
```

### `src/main/java/com/example/todo/domain/repository/todo/TodoRepository.java`

```java
package com.example.todo.domain.repository.todo;

import java.util.List;
import java.util.Optional;

import org.apache.ibatis.annotations.Param;

import com.example.todo.domain.model.Todo;

/**
 * todo テーブルを操作する Repository。
 * このインタフェースがそのまま MyBatis の Mapper になる（実装クラスは作らない）。
 * SQL は src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml に書く。
 */
public interface TodoRepository {

    /** Todoチュートリアルと同じ。 */
    Optional<Todo> findById(String todoId);

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え。Day19 でページ単位の検索に置き換える）。 */
    List<Todo> findAllByUsername(String username);

    /** Todoチュートリアルと同じ。 */
    void create(Todo todo);

    /** Todoチュートリアルと同じ。更新できたら true。 */
    boolean update(Todo todo);

    /** Todoチュートリアルと同じ。 */
    void delete(Todo todo);

    /** Day17：ユーザーごとに数える（チュートリアルの countByFinished を置き換え）。 */
    long countByUsernameAndFinished(@Param("username") String username,
            @Param("finished") boolean finished);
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
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username
    </sql>

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <!-- 自分のToDoを新しい順に全件取得する（Day17。Day19 でページ単位の検索に置き換える） -->
    <select id="findAllByUsername" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        WHERE
            username = #{username}
        ORDER BY
            created_at DESC, todo_id
    </select>

    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at,
            username
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt},
            #{username}
        )
    </insert>

    <update id="update" parameterType="Todo">
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            finished = #{finished}
        WHERE
            todo_id = #{todoId}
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

### `src/main/java/com/example/todo/domain/repository/account/AccountRepository.java`

```java
package com.example.todo.domain.repository.account;

import java.util.Optional;

import com.example.todo.domain.model.Account;

/**
 * account テーブルを操作する Repository。
 */
public interface AccountRepository {

    /** セキュリティチュートリアルと同じ。 */
    Optional<Account> findById(String username);

    /** Day17：アカウントを登録する（テストで別のユーザーを作るのに使う。発展A でアカウント登録画面からも使う）。 */
    void create(Account account);
}
```

### `src/main/resources/com/example/todo/domain/repository/account/AccountRepository.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.example.todo.domain.repository.account.AccountRepository">

    <resultMap id="accountResultMap" type="Account">
        <id property="username" column="username" />
        <result property="password" column="password" />
        <result property="firstName" column="first_name" />
        <result property="lastName" column="last_name" />
    </resultMap>

    <select id="findById" parameterType="String" resultMap="accountResultMap">
        SELECT
            username,
            password,
            first_name,
            last_name
        FROM
            account
        WHERE
            username = #{username}
    </select>

    <insert id="create" parameterType="Account">
        INSERT INTO account (
            username,
            password,
            first_name,
            last_name
        ) VALUES (
            #{username},
            #{password},
            #{firstName},
            #{lastName}
        )
    </insert>
</mapper>
```

### `src/test/java/com/example/todo/domain/repository/TestData.java`

```java
package com.example.todo.domain.repository;

import java.time.LocalDateTime;
import java.util.UUID;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * テストデータを作るための小さな部品。
 */
public final class TestData {

    private TestData() {
    }

    public static Account account(AccountRepository repository, String username) {
        Account account = new Account();
        account.setUsername(username);
        account.setPassword("{pbkdf2}dummy");
        account.setFirstName("First");
        account.setLastName("Last");
        repository.create(account);
        return account;
    }

    public static Todo todo(TodoRepository repository, String username, String title, boolean finished,
            LocalDateTime createdAt) {
        Todo todo = new Todo();
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setUsername(username);
        todo.setTodoTitle(title);
        todo.setFinished(finished);
        todo.setCreatedAt(createdAt);
        repository.create(todo);
        return todo;
    }
}
```

### `src/test/java/com/example/todo/domain/repository/todo/TodoRepositoryTest.java`

```java
package com.example.todo.domain.repository.todo;

import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;

/**
 * TodoRepository のテスト。実際の PostgreSQL（todo データベース）に接続して SQL を確認する。
 * テストごとにトランザクションをロールバックするので、データベースの中身は変わらない。
 */
@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class TodoRepositoryTest {

    static final LocalDateTime NOW = LocalDateTime.of(2026, 4, 1, 9, 0);

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    AccountRepository accountRepository;

    @BeforeEach
    void setUp() {
        account(accountRepository, "repo_me");
        account(accountRepository, "repo_other");
    }

    @Test
    void createしたToDoをfindByIdで取得できる() {
        Todo todo = todo(todoRepository, "repo_me", "牛乳を買う", false, NOW);

        Todo found = todoRepository.findById(todo.getTodoId()).orElseThrow();

        assertEquals("牛乳を買う", found.getTodoTitle());
        assertEquals("repo_me", found.getUsername());
        assertEquals(NOW, found.getCreatedAt());
    }

    @Test
    void 自分のToDoだけを新しい順に取得できる() {
        todo(todoRepository, "repo_me", "古い", false, NOW);
        todo(todoRepository, "repo_me", "新しい", true, NOW.plusMinutes(1));
        todo(todoRepository, "repo_other", "他人のToDo", false, NOW.plusMinutes(2));

        List<Todo> todos = todoRepository.findAllByUsername("repo_me");

        assertEquals(2, todos.size());
        assertEquals("新しい", todos.get(0).getTodoTitle());
        assertEquals("古い", todos.get(1).getTodoTitle());
    }

    @Test
    void ユーザーごとに未完了の件数を数えられる() {
        todo(todoRepository, "repo_me", "a", false, NOW);
        todo(todoRepository, "repo_me", "b", false, NOW);
        todo(todoRepository, "repo_me", "c", true, NOW);
        todo(todoRepository, "repo_other", "d", false, NOW);

        assertEquals(2, todoRepository.countByUsernameAndFinished("repo_me", false));
        assertEquals(1, todoRepository.countByUsernameAndFinished("repo_me", true));
    }

    @Test
    void 更新できる() {
        Todo todo = todo(todoRepository, "repo_me", "変更前", false, NOW);

        todo.setTodoTitle("変更後");
        assertTrue(todoRepository.update(todo));

        Todo found = todoRepository.findById(todo.getTodoId()).orElseThrow();
        assertEquals("変更後", found.getTodoTitle());
    }

    @Test
    void 削除できる() {
        Todo todo = todo(todoRepository, "repo_me", "消す", false, NOW);

        todoRepository.delete(todo);

        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
    }
}
```

### `src/test/java/com/example/todo/domain/repository/account/AccountRepositoryTest.java`

```java
package com.example.todo.domain.repository.account;

import static com.example.todo.domain.repository.TestData.account;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Account;

@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class AccountRepositoryTest {

    @Autowired
    AccountRepository accountRepository;

    @Test
    void 初期データのdemoユーザーを取得できる() {
        Account demo = accountRepository.findById("demo").orElseThrow();
        assertTrue(demo.getPassword().startsWith("{pbkdf2}"));
        assertEquals("Taro", demo.getFirstName());
    }

    @Test
    void 登録したアカウントを取得できる() {
        assertFalse(accountRepository.findById("new_user").isPresent());

        account(accountRepository, "new_user");

        assertTrue(accountRepository.findById("new_user").isPresent());
    }

    @Test
    void 同じユーザー名は登録できない() {
        account(accountRepository, "dup_user");
        assertThrows(DuplicateKeyException.class, () -> account(accountRepository, "dup_user"));
    }
}
```

### `src/main/java/com/example/todo/domain/service/todo/TodoService.java`

```java
package com.example.todo.domain.service.todo;

import java.util.List;

import com.example.todo.domain.model.Todo;

/**
 * ToDoの業務処理。
 */
public interface TodoService {

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え）。 */
    List<Todo> findAll(String username);

    /** Day17：自分のものでなければ ResourceNotFoundException（B03）。 */
    Todo findOne(String todoId, String username);

    /** Todoチュートリアル：B01。 */
    Todo create(Todo todo);

    /** Todoチュートリアル：B02（Day17 から B03 も）。 */
    Todo finish(String todoId, String username);

    /** Todoチュートリアル（Day17 から B03 も）。 */
    void delete(String todoId, String username);
}
```

### `src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java`

```java
package com.example.todo.domain.service.todo;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

@Service
@Transactional
public class TodoServiceImpl implements TodoService {

    /** 業務ルール B01：未完了のToDoの上限。 */
    static final long MAX_UNFINISHED_COUNT = 5;

    private final TodoRepository todoRepository;

    public TodoServiceImpl(TodoRepository todoRepository) {
        this.todoRepository = todoRepository;
    }

    @Override
    @Transactional(readOnly = true)
    public List<Todo> findAll(String username) {
        return todoRepository.findAllByUsername(username);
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
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo finish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        // B02：完了済みのToDoは完了にできない
        if (todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
        }
        todo.setFinished(true);
        todoRepository.update(todo);
        return todo;
    }

    @Override
    public void delete(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        todoRepository.delete(todo);
    }

    /**
     * 業務ルール B01 のチェック。Day17 から、ユーザーごとに数える。
     * （同時に作成されたときに破れることがある。区切り3で、数える前にアカウント行をロックする）
     */
    private void checkUnfinishedCount(String username) {
        long unfinishedCount = todoRepository.countByUsernameAndFinished(username, false);
        if (unfinishedCount >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }
    }
}
```

`findOne` では、`filter` で「自分のものでない」ときを空の `Optional` にして、「ID に合う ToDo がない」ときと同じ例外にまとめています。呼び出す側からは、2つの違いが分かりません。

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

    /** 作成日時・完了状態・持ち主は画面から受け取らない（Service と Controller で決める）。 */
    @Mapping(target = "createdAt", ignore = true)
    @Mapping(target = "finished", ignore = true)
    @Mapping(target = "username", ignore = true)
    Todo map(TodoForm form);
}
```

### `src/main/java/com/example/todo/app/todo/TodoController.java`

```java
package com.example.todo.app.todo;

import java.util.List;

import jakarta.validation.groups.Default;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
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
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.app.todo.TodoForm.TodoCreate;
import com.example.todo.app.todo.TodoForm.TodoDelete;
import com.example.todo.app.todo.TodoForm.TodoFinish;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.service.todo.TodoService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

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

    /** Day17：ログイン中のユーザーのToDoだけを表示する。 */
    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        List<Todo> todos = todoService.findAll(userDetails.getUsername());
        model.addAttribute("todos", todos);
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return list(userDetails, model);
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
}
```

`create` で持ち主に入れるのは、画面から送られた値ではなく、ログイン中のユーザー名です。Day18の `update` でも同じです。

### `src/test/java/com/example/todo/domain/service/todo/TodoServiceImplTest.java`

```java
package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * TodoServiceImpl の単体テスト。Repository はモック（偽物）に置き換えて、業務ルールだけを確認する。
 */
@ExtendWith(MockitoExtension.class)
class TodoServiceImplTest {

    static final String ME = "me";

    @Mock
    TodoRepository todoRepository;

    @InjectMocks
    TodoServiceImpl todoService;

    @Test
    void findOne_自分のToDoなら取得できる() {
        Todo todo = todo("id-1", ME, false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        assertEquals(todo, todoService.findOne("id-1", ME));
    }

    @Test
    void findOne_他人のToDoは見つからない扱いになる_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.findOne("id-1", ME));
    }

    @Test
    void create_未完了が4件なら作成できる() {
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(4L);
        Todo todo = new Todo();
        todo.setUsername(ME);
        todo.setTodoTitle("新しいToDo");

        Todo created = todoService.create(todo);

        assertNotNull(created.getTodoId());
        assertNotNull(created.getCreatedAt());
        assertFalse(created.isFinished());
        assertEquals(ME, created.getUsername());
        verify(todoRepository).create(todo);
    }

    @Test
    void create_未完了が5件なら作成できない_B01() {
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(5L);
        Todo todo = new Todo();
        todo.setUsername(ME);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(todo));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).create(any());
    }

    @Test
    void finish_未完了なら完了にできる() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(true);

        assertTrue(todoService.finish("id-1", ME).isFinished());
    }

    @Test
    void finish_完了済みなら業務エラー_B02() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, true)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.finish("id-1", ME));

        assertEquals("e.td.todo.8002", e.getResultMessages().getList().get(0).getCode());
    }

    @Test
    void finish_他人のToDoは完了にできない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.finish("id-1", ME));
        verify(todoRepository, never()).update(any());
    }

    @Test
    void delete_他人のToDoは削除できない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.delete("id-1", ME));
        verify(todoRepository, never()).delete(any());
    }

    private Todo todo(String todoId, String username, boolean finished) {
        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setUsername(username);
        todo.setTodoTitle("ToDo");
        todo.setFinished(finished);
        return todo;
    }
}
```

### `src/test/java/com/example/todo/app/todo/TodoControllerTest.java`

```java
package com.example.todo.app.todo;

import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.flash;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoRepository;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

class TodoControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    @Autowired
    TodoRepository todoRepository;

    Account me;

    @BeforeEach
    void setUp() {
        me = account(accountRepository, "web_me");
        account(accountRepository, "web_other");
    }

    /** 指定したアカウントでログインしている状態にする。 */
    RequestPostProcessor loginAs(Account account) {
        return user(new AccountUserDetails(account));
    }

    @Test
    void 作成すると一覧に表示される() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "牛乳を買う"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me)))
                .andExpect(status().isOk())
                .andExpect(view().name("todo/list"))
                .andReturn();
        List<?> todos = (List<?>) result.getModelAndView().getModel().get("todos");
        assertEquals(1, todos.size());
        Todo todo = (Todo) todos.get(0);
        assertEquals("牛乳を買う", todo.getTodoTitle());
        assertEquals("web_me", todo.getUsername());
    }

    @Test
    void タイトルが空なら作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "todoTitle", "NotNull"));
    }

    @Test
    void 未完了が5件あると作成できない_B01() throws Exception {
        for (int i = 0; i < 5; i++) {
            todo(todoRepository, "web_me", "ToDo" + i, false, LocalDateTime.now());
        }
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()).param("todoTitle", "6件目"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 完了にできる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/finish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());
    }

    @Test
    void 一覧には自分のToDoだけが表示される_B03() throws Exception {
        todo(todoRepository, "web_me", "自分のToDo", false, LocalDateTime.now());
        todo(todoRepository, "web_other", "他人のToDo", false, LocalDateTime.now());

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me))).andReturn();
        List<?> todos = (List<?>) result.getModelAndView().getModel().get("todos");
        assertEquals(1, todos.size());
        assertEquals("自分のToDo", ((Todo) todos.get(0)).getTodoTitle());
    }

    @Test
    void 削除できる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
    }

    @Test
    void 他人のToDoは削除できない_B03() throws Exception {
        Todo others = todo(todoRepository, "web_other", "他人のToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
        assertTrue(todoRepository.findById(others.getTodoId()).isPresent());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).param("todoTitle", "ToDo"))
                .andExpect(status().isForbidden());
    }
}
```

## 区切り3：行ロック

<!-- answer-state: 17 -->

### 演習5の手順3：`InOrder` で分かることと、PostgreSQL を使わないと分からないこと

`InOrder` で分かるのは、メソッドを呼んだ順序です。SQL で本当に同じ行をロックしたかは、別々の接続を使う `CreateRaceTest` で確かめます。先に登録した人が確定したあと、次の処理が数えると5件なので、6件目の作成を防げます。

### `src/main/java/com/example/todo/domain/repository/account/AccountRepository.java`

```java
package com.example.todo.domain.repository.account;

import java.util.Optional;

import com.example.todo.domain.model.Account;

/**
 * account テーブルを操作する Repository。
 */
public interface AccountRepository {

    /** セキュリティチュートリアルと同じ。 */
    Optional<Account> findById(String username);

    /** Day17：SELECT … FOR UPDATE でアカウント行をロックする（業務ルール B01 用）。 */
    Optional<Account> findByIdForUpdate(String username);

    /** Day17：アカウントを登録する（テストで別のユーザーを作るのに使う。発展A でアカウント登録画面からも使う）。 */
    void create(Account account);
}
```

### `src/main/resources/com/example/todo/domain/repository/account/AccountRepository.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
    "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.example.todo.domain.repository.account.AccountRepository">

    <resultMap id="accountResultMap" type="Account">
        <id property="username" column="username" />
        <result property="password" column="password" />
        <result property="firstName" column="first_name" />
        <result property="lastName" column="last_name" />
    </resultMap>

    <select id="findById" parameterType="String" resultMap="accountResultMap">
        SELECT
            username,
            password,
            first_name,
            last_name
        FROM
            account
        WHERE
            username = #{username}
    </select>

    <!-- FOR UPDATE（Day17）：この行をロックする。同じ行をロックしようとした別のトランザクションは、
         こちらのトランザクションが終わるまで待たされる -->
    <select id="findByIdForUpdate" parameterType="String" resultMap="accountResultMap">
        SELECT
            username,
            password,
            first_name,
            last_name
        FROM
            account
        WHERE
            username = #{username}
        FOR UPDATE
    </select>

    <insert id="create" parameterType="Account">
        INSERT INTO account (
            username,
            password,
            first_name,
            last_name
        ) VALUES (
            #{username},
            #{password},
            #{firstName},
            #{lastName}
        )
    </insert>
</mapper>
```

### `src/test/java/com/example/todo/domain/repository/account/AccountRepositoryTest.java`

```java
package com.example.todo.domain.repository.account;

import static com.example.todo.domain.repository.TestData.account;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Account;

@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class AccountRepositoryTest {

    @Autowired
    AccountRepository accountRepository;

    @Test
    void 初期データのdemoユーザーを取得できる() {
        Account demo = accountRepository.findById("demo").orElseThrow();
        assertTrue(demo.getPassword().startsWith("{pbkdf2}"));
        assertEquals("Taro", demo.getFirstName());
    }

    @Test
    void 登録したアカウントを取得できる() {
        assertFalse(accountRepository.findById("new_user").isPresent());

        account(accountRepository, "new_user");

        assertTrue(accountRepository.findById("new_user").isPresent());
        assertTrue(accountRepository.findByIdForUpdate("new_user").isPresent());
    }

    @Test
    void 同じユーザー名は登録できない() {
        account(accountRepository, "dup_user");
        assertThrows(DuplicateKeyException.class, () -> account(accountRepository, "dup_user"));
    }
}
```

### `src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java`

```java
package com.example.todo.domain.service.todo;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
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
    public List<Todo> findAll(String username) {
        return todoRepository.findAllByUsername(username);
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
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo finish(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        // B02：完了済みのToDoは完了にできない
        if (todo.isFinished()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
        }
        todo.setFinished(true);
        todoRepository.update(todo);
        return todo;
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
}
```

### `src/test/java/com/example/todo/domain/service/todo/TodoServiceImplTest.java`

```java
package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.inOrder;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InOrder;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * TodoServiceImpl の単体テスト。Repository はモック（偽物）に置き換えて、業務ルールだけを確認する。
 */
@ExtendWith(MockitoExtension.class)
class TodoServiceImplTest {

    static final String ME = "me";

    @Mock
    TodoRepository todoRepository;

    @Mock
    AccountRepository accountRepository;

    @InjectMocks
    TodoServiceImpl todoService;

    void lockAccount() {
        Account account = new Account();
        account.setUsername(ME);
        when(accountRepository.findByIdForUpdate(ME)).thenReturn(Optional.of(account));
    }

    @Test
    void findOne_自分のToDoなら取得できる() {
        Todo todo = todo("id-1", ME, false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        assertEquals(todo, todoService.findOne("id-1", ME));
    }

    @Test
    void findOne_他人のToDoは見つからない扱いになる_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.findOne("id-1", ME));
    }

    @Test
    void create_未完了が4件なら作成でき_アカウント行をロックしてから数える() {
        lockAccount();
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(4L);
        Todo todo = new Todo();
        todo.setUsername(ME);
        todo.setTodoTitle("新しいToDo");

        Todo created = todoService.create(todo);

        assertNotNull(created.getTodoId());
        assertNotNull(created.getCreatedAt());
        assertFalse(created.isFinished());
        assertEquals(ME, created.getUsername());
        // 件数を数える前にアカウント行をロックしていること（B01 を確実に守るため）
        InOrder order = inOrder(accountRepository, todoRepository);
        order.verify(accountRepository).findByIdForUpdate(ME);
        order.verify(todoRepository).countByUsernameAndFinished(ME, false);
        order.verify(todoRepository).create(todo);
    }

    @Test
    void create_未完了が5件なら作成できない_B01() {
        lockAccount();
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(5L);
        Todo todo = new Todo();
        todo.setUsername(ME);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(todo));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).create(any());
    }

    @Test
    void finish_未完了なら完了にできる() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(true);

        assertTrue(todoService.finish("id-1", ME).isFinished());
    }

    @Test
    void finish_完了済みなら業務エラー_B02() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, true)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.finish("id-1", ME));

        assertEquals("e.td.todo.8002", e.getResultMessages().getList().get(0).getCode());
    }

    @Test
    void finish_他人のToDoは完了にできない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.finish("id-1", ME));
        verify(todoRepository, never()).update(any());
    }

    @Test
    void delete_他人のToDoは削除できない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.delete("id-1", ME));
        verify(todoRepository, never()).delete(any());
    }

    private Todo todo(String todoId, String username, boolean finished) {
        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setUsername(username);
        todo.setTodoTitle("ToDo");
        todo.setFinished(finished);
        return todo;
    }
}
```

### `src/test/java/com/example/todo/domain/service/todo/CreateRaceTest.java`

```java
package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.*;

import java.sql.Connection;
import java.time.Duration;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import javax.sql.DataSource;

import org.junit.jupiter.api.Test;
import org.springframework.aop.support.AopUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.transaction.annotation.AnnotationTransactionAttributeSource;
import org.terasoluna.gfw.common.exception.BusinessException;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;

// テスト自体はトランザクションで囲まない。各スレッドから確定済みの4件が見えるようにする。
class CreateRaceTest extends RaceFixture {
    @Test
    void 作成と作成が重なっても5件まで_B01() throws Exception {
        race(this::create);
    }
}

@SpringJUnitConfig(ApplicationContextConfig.class)
abstract class RaceFixture {
    @Autowired DataSource source;
    @Autowired TodoService service;
    @Autowired PlatformTransactionManager manager;
    final String user = "race_" + UUID.randomUUID();
    final String finishedId = UUID.randomUUID().toString();

    void create() {
        Todo todo = new Todo();
        todo.setUsername(user);
        todo.setTodoTitle("同時作成");
        service.create(todo);
    }

    void race(Runnable second) throws Exception {
        var db = new JdbcTemplate(source);
        var tx = new TransactionTemplate(manager);
        tx.executeWithoutResult(status -> {
            db.update("INSERT INTO account (username, password, first_name, last_name) VALUES (?, 'dummy', 'Test', 'Race')", user);
            for (int i = 0; i < 5; i++) {
                db.update("""
                        INSERT INTO todo (todo_id, username, todo_title, finished, created_at)
                        VALUES (?, ?, '準備', ?, CURRENT_TIMESTAMP)
                        """, i == 4 ? finishedId : UUID.randomUUID().toString(), user, i == 4);
            }
        });
        var pool = Executors.newFixedThreadPool(2);
        try {
            // 別接続で先にロックし、両方の処理が同じ行を待ってから解放する。
            try (Connection gate = source.getConnection()) {
                gate.setAutoCommit(false);
                try (var lock = gate.prepareStatement(
                        "SELECT pg_backend_pid() FROM account WHERE username = ? FOR UPDATE")) {
                    lock.setString(1, user);
                    int pid;
                    try (var row = lock.executeQuery()) {
                        assertTrue(row.next());
                        pid = row.getInt(1);
                    }
                    var first = pool.submit(attempt(this::create));
                    var other = pool.submit(attempt(second));
                    try {
                        waitForBoth(db, pid);
                    } finally {
                        gate.rollback();
                    }
                    assertNotEquals(first.get(10, TimeUnit.SECONDS), other.get(10, TimeUnit.SECONDS),
                            "成功1件、上限エラー1件のはずです");
                } finally {
                    gate.rollback();
                }
            }
            assertEquals(5, db.queryForObject("SELECT count(*) FROM todo WHERE username=? AND NOT finished",
                    Integer.class, user));
            // タイミング次第で偶然5件になる場合にも、メソッドを囲むトランザクションの宣言を確認する。
            var type = AopUtils.getTargetClass(service);
            for (var method : type.getMethods()) {
                if (method.getName().equals("create") || method.getName().equals("unfinish")) {
                    assertNotNull(new AnnotationTransactionAttributeSource().getTransactionAttribute(method, type),
                            method.getName() + " の @Transactional を確認してください");
                }
            }
        } finally {
            pool.shutdownNow();
            assertTrue(pool.awaitTermination(15, TimeUnit.SECONDS), "処理が終了しません");
            tx.executeWithoutResult(status -> {
                db.update("DELETE FROM todo WHERE username=?", user);
                db.update("DELETE FROM account WHERE username=?", user);
            });
        }
    }

    private Callable<Boolean> attempt(Runnable action) {
        return () -> {
            try {
                action.run();
                return true;
            } catch (BusinessException e) {
                assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
                return false;
            }
        };
    }

    private void waitForBoth(JdbcTemplate db, int pid) throws InterruptedException {
        // 待ち行列の2人目は1人目の後ろに並ぶこともある。外部キーの検査による INSERT 待ちは数えない。
        String sql = """
                WITH RECURSIVE chain(pid) AS (
                    SELECT CAST(? AS integer)
                    UNION
                    SELECT a.pid FROM pg_stat_activity a JOIN chain c ON c.pid = ANY(pg_blocking_pids(a.pid))
                )
                SELECT count(*) FROM chain JOIN pg_stat_activity USING(pid)
                WHERE state = 'active' AND wait_event_type = 'Lock' AND query ~* 'for[[:space:]]+update'
                """;
        long start = System.nanoTime();
        while (System.nanoTime() - start < Duration.ofSeconds(8).toNanos()) {
            if (db.queryForObject(sql, Integer.class, pid) == 2) {
                return;
            }
            Thread.sleep(40);
        }
        fail("2件の行ロック待ちを確認できません。件数を数える前の SELECT FOR UPDATE を確認してください。");
    }
}
```
