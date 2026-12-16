---
layout: default
title: "Day 17: 2周目の始まり（メッセージ、ToDoの持ち主、更新と楽観ロック） - 解答例"
---
# Day 17: 2周目の始まり（メッセージ、ToDoの持ち主、更新と楽観ロック） - 解答例

このページには、**4つの区切りのそれぞれが終わった時点のコード** を載せています。いま進めている区切りのところを見てください。あとの区切りのコードには、まだ作っていない列やメソッドが出てきます。

- 区切り2は、変えたファイルを全部、そのままの形で載せています。
- 区切り1・3は、変えたところを中心に載せています。
- 区切り4は、今日の完成形です。この区切りで変えたファイルは全部、そのままの形で載せています。ここにないファイルは、区切り1〜3の形のままです。

どの時点のコードも、GitHub Actions で、ビルドとテストが成功することを毎回確かめています。完成形は、[`reference-app/final`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/final)（Day19 の完成形）から、Day18・19 で足すところを除いた形です（`reference-app/checkpoints` のファイルで上書きして作ります）。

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
# ToDoアプリのメッセージ（Day17。アカウントのものは Day19。コードの付け方は統一仕様の 5.6 を参照）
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
 * todoId〜createdAt は Todoチュートリアルと同じ。username・todoDescription・version は Day17 で追加。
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

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え。Day18 でページ単位の検索に置き換える）。 */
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

    <!-- 自分のToDoを新しい順に全件取得する（Day17。Day18 でページ単位の検索に置き換える） -->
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

    /** Day17：アカウントを登録する（テストで別のユーザーを作るのに使う。Day19 でアカウント登録画面からも使う）。 */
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
     * （同時に作成されたときに破れることがある。Day18 で、数える前にアカウント行をロックする）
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

`create` で持ち主に入れるのは、画面から送られた値ではなく、ログイン中のユーザー名です。区切り3の `update` でも同じです。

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

## 区切り3：説明と更新

<!-- answer-state: 17-3 -->

演習5の終わりのコードです。`version` は、まだ出てきません。

### `src/main/java/com/example/todo/domain/model/Todo.java`（足したところ）

```java
    /** 画面では <spring:eval> で表示すると、この形式になる。 */
    @DateTimeFormat(pattern = "yyyy/MM/dd HH:mm")
    private LocalDateTime createdAt;

    /** 持ち主のユーザー名（Day17）。 */
    private String username;

    /** 説明（Day17）。 */
    private String todoDescription;

    // ...

    public String getTodoDescription() {
        return todoDescription;
    }

    public void setTodoDescription(String todoDescription) {
        this.todoDescription = todoDescription;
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
    </resultMap>

    <sql id="selectColumns">
        todo_id,
        todo_title,
        finished,
        created_at,
        username,
        todo_description
    </sql>

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <!-- 自分のToDoを新しい順に全件取得する（Day17。Day18 でページ単位の検索に置き換える） -->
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

    /** Day17：B03。 */
    Todo update(Todo todo);

    /** Todoチュートリアル：B02（Day17 から B03 も）。 */
    Todo finish(String todoId, String username);

    /** Todoチュートリアル（Day17 から B03 も）。 */
    void delete(String todoId, String username);
}
```

### `src/main/java/com/example/todo/domain/service/todo/TodoServiceImpl.java`（`update` メソッド）

```java
    @Override
    public Todo update(Todo todo) {
        Todo current = findOne(todo.getTodoId(), todo.getUsername());
        current.setTodoTitle(todo.getTodoTitle());
        current.setTodoDescription(todo.getTodoDescription());
        todoRepository.update(current);
        return current;
    }
```

更新するときも `findOne` で取り出すので、他人の ToDo の ID が送られてきても、「見つからない」になります（B03）。

### `src/test/java/com/example/todo/domain/service/todo/TodoServiceImplTest.java`（足したテスト）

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

### `src/main/java/com/example/todo/app/todo/TodoForm.java`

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

    /** 更新のときだけチェックするグループ（Day17）。 */
    public static interface TodoUpdate {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class, TodoUpdate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoTitle;

    /** 説明（Day17）。 */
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

### `src/main/java/com/example/todo/app/todo/TodoController.java`（足したメソッド）

```java
    /** Day17：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        Todo todo = todoService.findOne(todoId, userDetails.getUsername());

        TodoForm todoForm = new TodoForm();
        todoForm.setTodoId(todo.getTodoId());
        todoForm.setTodoTitle(todo.getTodoTitle());
        todoForm.setTodoDescription(todo.getTodoDescription());
        model.addAttribute(todoForm);
        return "todo/updateForm";
    }

    /** Day17：ToDoを更新する。 */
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

        <%-- 作成フォーム（Todoチュートリアルと同じく一覧画面に置く。説明欄は Day17 で追加） --%>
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
                                <td>${f:h(todo.todoDescription)}</td>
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
            <%-- どのToDoを更新するかを送り返す --%>
            <form:hidden path="todoId" />
            <form:button>Update</form:button>
        </form:form>

        <p><a href="${pageContext.request.contextPath}/todo/list">一覧に戻る</a></p>
    </div>
</body>
</html>
```



### `src/test/java/com/example/todo/app/todo/TodoControllerTest.java`（変えたテスト）

```java
    @Test
    void 作成すると一覧に表示される() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "牛乳を買う").param("todoDescription", "2本"))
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

    // ...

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

    // ...

    @Test
    void 他人のToDoは表示も削除もできない_B03() throws Exception {
        Todo others = todo(todoRepository, "web_other", "他人のToDo", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
        assertTrue(todoRepository.findById(others.getTodoId()).isPresent());
    }
```

### 演習6: ブラウザで動かし、古い画面から保存する

- **`<b>重要</b>` と入れた説明**：`f:h()` で囲むと、`<` が `&lt;` に変わって HTML に出るので、入力したままの文字で表示されます。囲まないと、ブラウザが `<b>` をタグとして扱い、太字になります。`<script>` と書かれれば、ほかの利用者の画面で、その中身が動いてしまいます。
- **他人の更新画面の URL**：`findOne` が `ResourceNotFoundException` を投げ、TERASOLUNA の例外ハンドリングで 404 の画面になります。URL の ID を変えるだけで他人のデータを見られないことを、自分で確かめることが大切です。
- **古い画面からの保存**：タブ2の保存で、タイトルが「牛乳を買う」に戻ります。表の「1回目」は、演習8の答えにまとめています。

## 区切り4：楽観ロック

<!-- answer-state: 17 -->

演習7の終わりのコードで、今日の完成形です。

### `src/main/java/com/example/todo/domain/model/Todo.java`

```java
package com.example.todo.domain.model;

import java.io.Serializable;
import java.time.LocalDateTime;

import org.springframework.format.annotation.DateTimeFormat;

/**
 * ToDo（todo テーブルの1行）。
 * todoId〜createdAt は Todoチュートリアルと同じ。username・todoDescription・version は Day17 で追加。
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

    /** 説明（Day17）。 */
    private String todoDescription;

    /** 楽観ロック用のバージョン番号（Day17）。 */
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
}
```

### `src/main/java/com/example/todo/domain/repository/todo/TodoRepository.java`

自分のコードと違うのは、`create` と `update` のコメントだけです。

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

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え。Day18 でページ単位の検索に置き換える）。 */
    List<Todo> findAllByUsername(String username);

    /** Todoチュートリアルと同じ。version は 1 で登録する。 */
    void create(Todo todo);

    /** Todoチュートリアルと同じ。Day17 から、version が一致したときだけ更新する。更新できたら true。 */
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

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            <include refid="selectColumns" />
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <!-- 自分のToDoを新しい順に全件取得する（Day17。Day18 でページ単位の検索に置き換える） -->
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

    <!-- 楽観ロック（Day17）：画面を開いたときの version と一致したときだけ更新し、version を1増やす。
         ほかの画面で先に更新されていると、0件更新になる（戻り値は false） -->
    <update id="update" parameterType="Todo">
        UPDATE
            todo
        SET
            todo_title = #{todoTitle},
            todo_description = #{todoDescription},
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

`update` で `WHERE` に `version = #{version}` を入れているのが楽観ロックです。ほかの画面で先に更新されていると条件に合う行がなく、更新件数が 0 になり、`update` は `false` を返します。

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
        todo.setVersion(1); // create は version=1 で登録する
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
        assertEquals(1, found.getVersion());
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
        Todo todo = todo(todoRepository, "repo_me", "変更前", false, NOW);
        Todo first = todoRepository.findById(todo.getTodoId()).orElseThrow();
        Todo second = todoRepository.findById(todo.getTodoId()).orElseThrow();

        first.setTodoTitle("先に更新");
        assertTrue(todoRepository.update(first));

        second.setTodoTitle("あとから更新");
        assertFalse(todoRepository.update(second), "先に更新されたのでバージョンが合わない");
        assertEquals("先に更新", todoRepository.findById(todo.getTodoId()).orElseThrow().getTodoTitle());
    }

    @Test
    void 削除できる() {
        Todo todo = todo(todoRepository, "repo_me", "消す", false, NOW);

        todoRepository.delete(todo);

        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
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
        todo.setVersion(1);
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo update(Todo todo) {
        Todo current = findOne(todo.getTodoId(), todo.getUsername());
        current.setTodoTitle(todo.getTodoTitle());
        current.setTodoDescription(todo.getTodoDescription());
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
    public void delete(String todoId, String username) {
        Todo todo = findOne(todoId, username);
        todoRepository.delete(todo);
    }

    /**
     * 業務ルール B01 のチェック。Day17 から、ユーザーごとに数える。
     * （同時に作成されたときに破れることがある。Day18 で、数える前にアカウント行をロックする）
     */
    private void checkUnfinishedCount(String username) {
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

`save` で `version` を1増やすのは、戻り値の `Todo` を、データベースの行と同じ値にそろえるためです（SQL の `version = version + 1` で、データベースの方は1増えています）。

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
        assertEquals(1, created.getVersion());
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
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));
        when(todoRepository.update(any())).thenReturn(false);

        BusinessException e = assertThrows(BusinessException.class,
                () -> todoService.update(todo("id-1", ME, false)));

        assertEquals("e.td.todo.8004", e.getResultMessages().getList().get(0).getCode());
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
        todo.setVersion(1);
        return todo;
    }
}
```

### `src/main/java/com/example/todo/app/todo/TodoForm.java`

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

    /** 更新のときだけチェックするグループ（Day17）。 */
    public static interface TodoUpdate {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class })
    private String todoId;

    @NotNull(groups = { TodoCreate.class, TodoUpdate.class })
    @Size(min = 1, max = 30, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoTitle;

    /** 説明（Day17）。 */
    @Size(max = 1000, groups = { TodoCreate.class, TodoUpdate.class })
    private String todoDescription;

    /** 更新画面を開いたときのバージョン番号。hidden で持ち回る（Day17、楽観ロック用）。 */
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
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.app.todo.TodoForm.TodoCreate;
import com.example.todo.app.todo.TodoForm.TodoDelete;
import com.example.todo.app.todo.TodoForm.TodoFinish;
import com.example.todo.app.todo.TodoForm.TodoUpdate;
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

    /** Day17：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        Todo todo = todoService.findOne(todoId, userDetails.getUsername());

        TodoForm todoForm = new TodoForm();
        todoForm.setTodoId(todo.getTodoId());
        todoForm.setTodoTitle(todo.getTodoTitle());
        todoForm.setTodoDescription(todo.getTodoDescription());
        todoForm.setVersion(todo.getVersion());
        model.addAttribute(todoForm);
        return "todo/updateForm";
    }

    /** Day17：ToDoを更新する。 */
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
}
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
                .param("todoTitle", "牛乳を買う").param("todoDescription", "2本"))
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
    void 更新できる_古いバージョンでは更新できない_B05() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", todo.getTodoId()))
                .andExpect(view().name("todo/updateForm"));

        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "変更後").param("version", "1"))
                .andExpect(redirectedUrl("/todo/list"));
        assertEquals("変更後", todoRepository.findById(todo.getTodoId()).orElseThrow().getTodoTitle());

        // 同じ画面（version=1）からもう一度送ると、楽観ロックでエラーになる
        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "古い画面から").param("version", "1"))
                .andExpect(view().name("todo/updateForm"))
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
    void 他人のToDoは表示も削除もできない_B03() throws Exception {
        Todo others = todo(todoRepository, "web_other", "他人のToDo", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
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

### 演習8: もう一度、古い画面から保存する

| 見るところ | 1回目：楽観ロックなし | 2回目：楽観ロックあり |
|---|---|---|
| タブ2で保存したあとに出たメッセージ | ToDoを更新しました。 | ほかの画面で先に更新されました。一覧からやり直してください。 |
| 一覧のタイトル | 牛乳を買う（タブ1の変更が消えた） | 牛乳を2本買う（タブ1の変更が残った） |
| 一覧の説明 | スーパーで | 空のまま |

- **1回目の利用者は、気づけるか**：メッセージだけでは、気づけません。タブ1にもタブ2にも「ToDoを更新しました。」と出て、エラーは1つも出ないからです。保存したあとに出る一覧で、タイトルを見れば「牛乳を買う」に戻っていますが、タブ1で直した内容を覚えていて、見比べた人にしか分かりません。別の人が直していたら、なおさら気づけません。アプリから見ると、どちらの更新も成功しているので、ログにもエラーは残りません。
- **2回目に止められた理由**：2つのタブは、どちらも `version` が 1 のときに開きました。タブ1の保存で、データベースの `version` は 2 になります。タブ2が送るのは 1 のままなので、`UPDATE … WHERE todo_id = … AND version = 1` に合う行がなく、更新は0件です。`TodoServiceImpl` が、0件だったことを業務エラーにします。
- **仕上げの保存が成功する理由**：開き直した編集画面には、新しいタイトルと `version`（2）が入っています。データベースの `version` と同じなので、更新できます。

`version` は、2人の変更を自動で1つにまとめるものではありません。古い画面からの保存を止めて、今の内容を見てからやり直してもらうためのものです。
