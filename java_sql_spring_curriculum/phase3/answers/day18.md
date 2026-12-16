---
layout: default
title: "Day 18: 検索とページ切り替え、未完了に戻す、行ロック - 解答例"
---
# Day 18: 検索とページ切り替え、未完了に戻す、行ロック - 解答例

このページのコードは、[`reference-app/final`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/final)（Day19 の完成形）から、Day19 で足すところを除いた形です（`reference-app/checkpoints/day18` で上書きして作ります）。GitHub Actions で、この形のビルド・テストと、Tomcat で起動して画面から操作できることを毎回確かめています。

## 演習1: 検索条件

### `src/main/java/com/example/todo/domain/repository/todo/TodoCriteria.java`

```java
package com.example.todo.domain.repository.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件（Day18）。
 */
public class TodoCriteria implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 必須。自分のToDoだけを探すため。 */
    private String username;

    /** 部分一致。空なら条件にしない。 */
    private String todoTitle;

    /** null なら条件にしない。 */
    private Boolean finished;

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public Boolean getFinished() {
        return finished;
    }

    public void setFinished(Boolean finished) {
        this.finished = finished;
    }
}
```

### `src/main/java/com/example/todo/app/todo/TodoSearchForm.java`

```java
package com.example.todo.app.todo;

import java.io.Serializable;

/**
 * ToDo一覧の検索条件の入力値（Day18）。
 */
public class TodoSearchForm implements Serializable {

    private static final long serialVersionUID = 1L;

    /** タイトル（部分一致）。 */
    private String todoTitle;

    /** 完了状態。未選択なら null。 */
    private Boolean finished;

    public String getTodoTitle() {
        return todoTitle;
    }

    public void setTodoTitle(String todoTitle) {
        this.todoTitle = todoTitle;
    }

    public Boolean getFinished() {
        return finished;
    }

    public void setFinished(Boolean finished) {
        this.finished = finished;
    }
}
```

### `src/main/java/com/example/todo/app/todo/TodoMapper.java`

```java
package com.example.todo.app.todo;

import org.mapstruct.Mapper;
import org.mapstruct.Mapping;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoCriteria;

/**
 * Form から ドメインのオブジェクトへの詰め替え（MapStruct が実装クラスを自動で作る）。
 */
@Mapper
public interface TodoMapper {

    /** 作成日時・完了状態・持ち主は画面から受け取らない（Service と Controller で決める）。 */
    @Mapping(target = "createdAt", ignore = true)
    @Mapping(target = "finished", ignore = true)
    @Mapping(target = "username", ignore = true)
    Todo map(TodoForm form);

    /** 検索条件の詰め替え（Day18）。持ち主は Controller でログイン中のユーザーを入れる。 */
    @Mapping(target = "username", ignore = true)
    TodoCriteria map(TodoSearchForm form);
}
```

## 演習2: Repository

### `src/main/java/com/example/todo/domain/repository/todo/TodoRepository.java`

```java
package com.example.todo.domain.repository.todo;

import java.util.List;
import java.util.Optional;

import org.apache.ibatis.annotations.Param;
import org.springframework.data.domain.Pageable;

import com.example.todo.domain.model.Todo;

/**
 * todo テーブルを操作する Repository。
 * このインタフェースがそのまま MyBatis の Mapper になる（実装クラスは作らない）。
 * SQL は src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml に書く。
 */
public interface TodoRepository {

    /** Todoチュートリアルと同じ。 */
    Optional<Todo> findById(String todoId);

    /** Day18：検索条件に合うToDoを1ページ分取得する（チュートリアルの findAll を置き換え）。 */
    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
            @Param("pageable") Pageable pageable);

    /** Day18：検索条件に合うToDoの件数。 */
    long countByCriteria(@Param("criteria") TodoCriteria criteria);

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

`findPageByCriteria` と `countByCriteria` は、同じ `whereByCriteria` を使うので、件数と一覧の条件がずれることはありません。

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

    <!-- 検索条件。件数取得と一覧取得で同じ条件を使うので、共通にしておく（Day18） -->
    <sql id="whereByCriteria">
        <where>
            username = #{criteria.username}
            <if test="criteria.todoTitle != null and criteria.todoTitle != ''">
                <!-- %や_を含むタイトルでも正しく部分一致検索できるよう、TERASOLUNAの部品でエスケープする -->
                <bind name="todoTitleContaining"
                    value="@org.terasoluna.gfw.common.query.QueryEscapeUtils@toContainingCondition(criteria.todoTitle)" />
                AND todo_title LIKE #{todoTitleContaining} ESCAPE '~'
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

    /** Day18：SELECT … FOR UPDATE でアカウント行をロックする（業務ルール B01 用）。 */
    Optional<Account> findByIdForUpdate(String username);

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

    <!-- FOR UPDATE（Day18）：この行をロックする。同じ行をロックしようとした別のトランザクションは、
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

### `src/test/java/com/example/todo/domain/repository/todo/TodoRepositoryTest.java`

「%」で検索したときに1件になるのは、`%` がエスケープされて普通の文字として扱われているからです。エスケープしていなければ、`%%%`（すべてに一致）になり、3件になります。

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
import org.springframework.data.domain.PageRequest;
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
    void 検索条件で自分のToDoだけを絞り込める() {
        todo(todoRepository, "repo_me", "牛乳を買う", false, NOW);
        todo(todoRepository, "repo_me", "報告書を書く", true, NOW);
        todo(todoRepository, "repo_me", "100%の確認", false, NOW);
        todo(todoRepository, "repo_other", "牛乳を買う（他人）", false, NOW);

        TodoCriteria criteria = new TodoCriteria();
        criteria.setUsername("repo_me");
        assertEquals(3, todoRepository.countByCriteria(criteria));

        criteria.setTodoTitle("牛乳");
        assertEquals(1, todoRepository.countByCriteria(criteria));

        // % や _ は LIKE の特殊文字だが、エスケープしているので文字として検索できる
        criteria.setTodoTitle("%");
        assertEquals(1, todoRepository.countByCriteria(criteria));

        criteria.setTodoTitle(null);
        criteria.setFinished(true);
        List<Todo> finished = todoRepository.findPageByCriteria(criteria, PageRequest.of(0, 10));
        assertEquals(1, finished.size());
        assertEquals("報告書を書く", finished.get(0).getTodoTitle());
    }

    @Test
    void ページ単位で新しい順に取得できる() {
        for (int i = 1; i <= 12; i++) {
            todo(todoRepository, "repo_me", "ToDo" + i, false, NOW.plusMinutes(i));
        }
        TodoCriteria criteria = new TodoCriteria();
        criteria.setUsername("repo_me");

        List<Todo> page1 = todoRepository.findPageByCriteria(criteria, PageRequest.of(0, 10));
        List<Todo> page2 = todoRepository.findPageByCriteria(criteria, PageRequest.of(1, 10));

        assertEquals(10, page1.size());
        assertEquals("ToDo12", page1.get(0).getTodoTitle());
        assertEquals(2, page2.size());
        assertEquals("ToDo1", page2.get(1).getTodoTitle());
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

## 演習3: Service

### `src/main/java/com/example/todo/domain/service/todo/TodoService.java`

```java
package com.example.todo.domain.service.todo;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoCriteria;

/**
 * ToDoの業務処理。
 */
public interface TodoService {

    /** Day18：検索条件に合うToDoを1ページ分取得する（チュートリアルの findAll を置き換え）。 */
    Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);

    /** Day17：自分のものでなければ ResourceNotFoundException（B03）。 */
    Todo findOne(String todoId, String username);

    /** Todoチュートリアル：B01。 */
    Todo create(Todo todo);

    /** Day17：B03、B05。 */
    Todo update(Todo todo);

    /** Todoチュートリアル：B02（Day17 から B03 も）。 */
    Todo finish(String todoId, String username);

    /** Day18：B01、B03、B04。 */
    Todo unfinish(String todoId, String username);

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
# ToDoアプリのメッセージ（Day17。アカウントのものは Day19。コードの付け方は統一仕様の 5.6 を参照）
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
        assertEquals(1, created.getVersion());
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
    void unfinish_完了済みを未完了に戻せる() {
        lockAccount();
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, true)));
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(4L);
        when(todoRepository.update(any())).thenReturn(true);

        assertFalse(todoService.unfinish("id-1", ME).isFinished());
    }

    @Test
    void unfinish_未完了が5件なら戻せない_B01() {
        lockAccount();
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, true)));
        when(todoRepository.countByUsernameAndFinished(ME, false)).thenReturn(5L);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.unfinish("id-1", ME));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).update(any());
    }

    @Test
    void unfinish_未完了のToDoは戻せない_B04() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", ME, false)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.unfinish("id-1", ME));

        assertEquals("e.td.todo.8003", e.getResultMessages().getList().get(0).getCode());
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

## 演習4: Controller と画面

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

    /** 未完了に戻すときだけチェックするグループ（Day18）。 */
    public static interface TodoUnfinish {
    }

    private static final long serialVersionUID = 1L;

    @NotEmpty(groups = { TodoFinish.class, TodoDelete.class, TodoUpdate.class, TodoUnfinish.class })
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

    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails,
            TodoSearchForm todoSearchForm, @PageableDefault(size = PAGE_SIZE) Pageable pageable,
            Model model) {
        TodoCriteria criteria = beanMapper.map(todoSearchForm);
        criteria.setUsername(userDetails.getUsername());

        Page<Todo> page = todoService.findPage(criteria, pageable);
        model.addAttribute("page", page);
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、検索条件なしの1ページ目で一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return list(userDetails, new TodoSearchForm(), PageRequest.of(0, PAGE_SIZE), model);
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

        <%-- 検索フォーム（Day18）。検索条件を URL に残すため GET で送る --%>
        <form:form action="${pageContext.request.contextPath}/todo/list" method="get"
            modelAttribute="todoSearchForm" cssClass="search">
            <form:label path="todoTitle">タイトル</form:label>
            <form:input path="todoTitle" />
            <form:label path="finished">状態</form:label>
            <form:select path="finished">
                <form:option value="">すべて</form:option>
                <form:option value="false">未完了</form:option>
                <form:option value="true">完了</form:option>
            </form:select>
            <form:button>検索</form:button>
        </form:form>

        <div id="todoList">
            <c:choose>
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
                            <th>作成日時</th>
                            <th>操作</th>
                        </tr>
                        <c:forEach items="${page.content}" var="todo">
                            <tr>
                                <%-- f:h() で HTML エスケープする（XSS対策）。画面に出す値は必ずエスケープする --%>
                                <td class="${todo.finished ? 'strike' : ''}">${f:h(todo.todoTitle)}</td>
                                <td>${f:h(todo.todoDescription)}</td>
                                <%-- spring:eval は Todo の @DateTimeFormat に従って日時を整形し、HTMLエスケープもする --%>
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

                    <%-- ページ切り替えのリンク（Day18）。criteriaQuery で検索条件もリンクに付ける --%>
                    <t:pagination page="${page}" outerElementClass="pagination"
                        criteriaQuery="${f:query(todoSearchForm)}" />
                </c:otherwise>
            </c:choose>
        </div>
        <p><a href="${pageContext.request.contextPath}/">Home</a></p>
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
        Page<?> page = (Page<?>) result.getModelAndView().getModel().get("page");
        assertEquals(1, page.getTotalElements());
        Todo todo = (Todo) page.getContent().get(0);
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
    void 完了と未完了に戻すができる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/finish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());

        mockMvc.perform(post("/todo/unfinish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());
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

## 演習5: ブラウザで動かす

- 手順2：ページ切り替えのリンクの URL は、`/todo/list?page=1&size=10&todoTitle=…&finished=` のようになります。`criteriaQuery` で付けた検索条件が、リンクに入っています。
- 手順4：`page=99` を開くと、`page.totalElements` は 0 ではなく、`page.numberOfElements`（そのページの件数）が 0 になります。この2つを分けて判定しているので、「ToDoはありません。」ではなく「このページにはToDoがありません」と表示されます。

## 演習6: Day14 の6件が、5件で止まるか確かめる

### 1. Day14 と同じ操作に、ロックを足す

| 見るところ | Day14（ロックなし） | 今日の実際 |
|---|---|---|
| B が数えた件数 | 4 | **5** |
| 最後の未完了の件数 | 6 | **5** |

②の B の `SELECT … FOR UPDATE` は、すぐには結果が返ってきません。③で A が `COMMIT` した瞬間に、B の結果が返ります。そのあとで数えるので、A が作成した1件も入って、5件になります。

### 2. アプリで、「作成」と「作成」を同時に行う

A が `COMMIT` するまで、2つとも待ちます。アプリの `checkUnfinishedCount` が、同じ `demo` の行を `FOR UPDATE` でロックしようとするからです。

`COMMIT` すると、片方のタブには「ToDoを作成しました。」、もう片方には「未完了のToDoは5件までです。どれかを完了にしてから操作してください。」と表示されます。未完了は **5件** です。どちらが成功するかは、先に `demo` の行をロックできた方で決まるので、逆になってもかまいません。

**2つのタブが待っただけでは、ロックが効いているとは言えません。** `FOR UPDATE` を書き忘れても、クラスの `@Transactional` を付け忘れても、2つのタブは同じように待ちますが、`COMMIT` したあとに両方とも作成できてしまうことがあります。

- **`FOR UPDATE` がないとき**：数えるところでは待たないので、2つとも4件と数えます。待つのはそのあと、`todo` に登録するところです。外部キーがあるので、PostgreSQL は `account` に `demo` の行があることを確かめます。その行は A がロックしているので、ここで待ちます。
- **`@Transactional` がないとき**：行をロックする SQL で待ちますが、その SQL だけで1つのトランザクションが終わり、ロックもすぐに外れます。1つ目が登録する前に、2つ目もロックして4件と数えられます（2つの進み方がたまたまずれて、5件で済むこともあります）。

### 3. アプリで、「作成」と「未完了に戻す」を同時に行う

こちらも、2つとも待ったあと、片方だけが成功し、もう片方は同じ業務エラーになります。未完了は **5件** です。

「Unfinish」を押したタブが待つのは、`unfinish` も `checkUnfinishedCount` で `demo` の行をロックしようとするからです。未完了に戻す SQL は `todo` の `finished` と `version` を変えるだけで、外部キーの `username` を変えないので、作成のように外部キーの確認で待つことはありません。「Unfinish」だけがすぐに終わったら、ロックせずに戻しています。

### 説明する

1. **B が数えた件数が変わった理由**：Day14 の B は、A が登録する前に数えました。今日の B は、数える前に同じ行をロックしようとして、A が確定するまで待ちました。待ったあとで数えたので、A の登録も数に入りました。足したのは、数える前の1行だけです。
2. **`unfinish` がロックせずに数えていたら**：たとえば、次の順番で6件になります。

   | 順番 | 作成（ロックする） | 未完了に戻す（ロックしない） |
   |---|---|---|
   | 1 | `demo` の行をロックして、4件と数える | |
   | 2 | ToDo を登録する（まだ確定していない） | |
   | 3 | | 待たずに数える。作成はまだ確定していないので、4件と数える |
   | 4 | 確定する（5件） | |
   | 5 | | 未完了に戻して、確定する（**6件**） |

   片方だけがロックしても、もう片方が待たないので、ルールは守れません。**件数が増える操作は、全部が同じ行をロックしてから数える** 必要があります。`TodoServiceImpl` では、作成と未完了に戻すの両方が、同じ `checkUnfinishedCount` を呼んでいます。

**時間があれば**の答え

- `FOR UPDATE` を付けない `SELECT` は、待たされません。PostgreSQL では、ロックされている行でも、普通の `SELECT` は読めます（確定している最新の値が読めます）。行ロックで待たされるのは、同じ行をロックしようとする処理（`FOR UPDATE`、`UPDATE`、`DELETE`）だけです。そのため、ロックしている間も、一覧の表示は待たされません。
- 別のユーザーの行も、待たされません。ロックしているのは `demo` の **行** だけなので、ほかのユーザーの処理を待たせることはありません。

> ロックを取ったまま長く待たせると、ほかの処理がすべて止まってしまいます。アプリでは、ロックを取ってから `COMMIT` までを1回のリクエストの中で短く終わらせることが大切です（画面を開いている間はロックしない＝Day17 の楽観ロック）。
