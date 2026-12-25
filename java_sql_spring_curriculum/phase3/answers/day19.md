---
layout: default
title: "Day 19: 検索、ページ切り替え、作成日の相関チェック - 解答例"
---
# Day 19: 検索、ページ切り替え、作成日の相関チェック - 解答例

検索フォームには `username` を持たせません。利用者の条件はログイン情報で決めます。タイトルや日付と違い、検索する人が選べる条件ではないからです。

一覧と件数の SQL は `whereByCriteria` を共有します。終端を翌日の0時未満にすると、終了日当日の深夜も取りこぼしません。逆順は空の一覧とは区別し、`page` を作らずにフォームへ戻します。

## 演習1：検索条件

### `src/main/java/com/example/todo/domain/repository/todo/TodoCriteria.java`

```java
package com.example.todo.domain.repository.todo;

import java.io.Serializable;
import java.time.LocalDate;

/**
 * ToDo一覧の検索条件（Day19）。
 */
public class TodoCriteria implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 必須。自分のToDoだけを探すため。 */
    private String username;

    /** 部分一致。空なら条件にしない。 */
    private String todoTitle;

    /** null なら条件にしない。 */
    private Boolean finished;

    private LocalDate createdFrom;

    private LocalDate createdTo;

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

    public LocalDate getCreatedFrom() {
        return createdFrom;
    }

    public void setCreatedFrom(LocalDate createdFrom) {
        this.createdFrom = createdFrom;
    }

    public LocalDate getCreatedTo() {
        return createdTo;
    }

    public void setCreatedTo(LocalDate createdTo) {
        this.createdTo = createdTo;
    }
}
```

### `src/main/java/com/example/todo/app/todo/TodoSearchForm.java`

```java
package com.example.todo.app.todo;

import java.io.Serializable;
import java.time.LocalDate;

import org.springframework.format.annotation.DateTimeFormat;

/**
 * ToDo一覧の検索条件の入力値（Day19）。
 */
public class TodoSearchForm implements Serializable {

    private static final long serialVersionUID = 1L;

    /** タイトル（部分一致）。 */
    private String todoTitle;

    /** 完了状態。未選択なら null。 */
    private Boolean finished;

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate createdFrom;

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    private LocalDate createdTo;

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

    public LocalDate getCreatedFrom() {
        return createdFrom;
    }

    public void setCreatedFrom(LocalDate createdFrom) {
        this.createdFrom = createdFrom;
    }

    public LocalDate getCreatedTo() {
        return createdTo;
    }

    public void setCreatedTo(LocalDate createdTo) {
        this.createdTo = createdTo;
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

    /** 検索条件の詰め替え（Day19）。持ち主は Controller でログイン中のユーザーを入れる。 */
    @Mapping(target = "username", ignore = true)
    TodoCriteria map(TodoSearchForm form);
}
```

### 演習1の④：見比べる

`TodoSearchForm` にないフィールドは、`username`（誰の ToDo を探すか）です。これを画面から受け取る作りにすると、**B03（他人の ToDo は、見ることも検索することもできない）** を守れなくなります。

**1. 守りたい業務ルール**

B03 です。一覧と検索に出てくるのは、ログインしている人の ToDo だけでなければいけません。

**2. 守るために必要なこと**

「誰の ToDo を探すか」を、利用者が自分で決められないようにすることです。利用者が決められると、自分以外の名前も指定できてしまいます。

**3. だから、`username` は Form に置かない**

画面から来る値（`TodoSearchForm` に入る値）は、利用者が書き換えられます。そこで、`username` は `TodoSearchForm` に置きません。ログインのときにサーバーが確かめた情報（`@AuthenticationPrincipal` で受け取る `AccountUserDetails`）から、Controller が `TodoCriteria` に入れます。演習4で `showPage` に書く `criteria.setUsername(userDetails.getUsername());` が、この1行です。

**4. もし Form に置いたら**

検索フォームは GET で送るので、検索条件は URL に付きます（例：`/todo/list?todoTitle=牛乳&finished=true`）。Spring MVC は、URL のパラメータと同じ名前のフィールドが Form にあれば、そこに値を入れます（Day15 の3.1節「Form」の **バインド**）。

`TodoSearchForm` に `username` があり、その値で検索する作りだと、アドレス欄で URL の最後に `&username=hanako` と書き足すだけで、hanako の ToDo を探す SQL が実行されます。画面に入力欄がなくても、URL は誰でも書き換えられます（入力欄のないフィールドにも値が入る例は、Day15 の3.1節「Form」にあります）。これでは B03 を守れません。

`TodoSearchForm` に `username` がなければ、URL に書いても入れる先がないので、無視されます。

**まとめ：2つのクラスの役割**

| クラス | 持つもの |
|---|---|
| `TodoSearchForm` | 画面から来る値だけ。利用者が書き換えられる |
| `TodoCriteria` | `TodoSearchForm` の値に、サーバーが確かめたユーザー名を足したもの。これを Repository に渡す |

**同じ B03 を、形を変えて守ってきました**

- Day17 の作成：持ち主を画面から受け取らず、ログイン中のユーザー名を入れます（Day17 の2.2節「自分の ToDo だけを扱う（B03）」）。`TodoMapper` の `map(TodoForm)` でも、`username` を `ignore` にしています。
- Day18 の更新と、未完了に戻す：ID で探した ToDo の持ち主が、ログイン中のユーザーかを確かめてから行います（Day18 の演習1「説明と更新」の `update` と、2節「未完了に戻す」の表の1番目）。

**自分のアプリで確かめる**（演習5のデータを入れたあと）

1. `demo` でログインし、演習5の手順2と同じ条件（タイトル `買い物19_%`、状態「完了」、作成日 2026年4月1日〜30日）で検索します。「12件中 1〜10件」と表示されます。
2. アドレス欄の URL の最後に `&username=hanako` を書き足して、Enter を押します。
3. 表示が変わらない（「12件中 1〜10件」のままで、hanako の `買い物19_% 13` が出ない）ことを確かめます。エラーにもなりません。`username` は、入れる先がないので無視されています。

## 演習2：Repository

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

    /** Day19：検索条件に合うToDoを1ページ分取得する（チュートリアルの findAll を置き換え）。 */
    List<Todo> findPageByCriteria(@Param("criteria") TodoCriteria criteria,
            @Param("pageable") Pageable pageable);

    /** Day19：検索条件に合うToDoの件数。 */
    long countByCriteria(@Param("criteria") TodoCriteria criteria);

    /** Todoチュートリアルと同じ。version は 1 で登録する。 */
    void create(Todo todo);

    /** Todoチュートリアルと同じ。Day18 から、version が一致したときだけ更新する。更新できたら true。 */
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

    <!-- 楽観ロック（Day18）：画面を開いたときの version と一致したときだけ更新し、version を1増やす。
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

## 演習3：1ページ分をまとめる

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

    /** Day19：検索条件に合うToDoを1ページ分取得する（チュートリアルの findAll を置き換え）。 */
    Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);

    /** Day17：自分のものでなければ ResourceNotFoundException（B03）。 */
    Todo findOne(String todoId, String username);

    /** Todoチュートリアル：B01。 */
    Todo create(Todo todo);

    /** Day18：B03、B05。 */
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

## 演習4：入力チェックと画面

### `src/main/java/com/example/todo/app/todo/TodoSearchFormValidator.java`

```java
package com.example.todo.app.todo;

import org.springframework.validation.Errors;
import org.springframework.validation.Validator;

public class TodoSearchFormValidator implements Validator {

    @Override
    public boolean supports(Class<?> clazz) {
        return TodoSearchForm.class.isAssignableFrom(clazz);
    }

    @Override
    public void validate(Object target, Errors errors) {
        if (errors.hasFieldErrors("createdFrom") || errors.hasFieldErrors("createdTo")) {
            return;
        }
        TodoSearchForm form = (TodoSearchForm) target;
        if (form.getCreatedFrom() != null && form.getCreatedTo() != null
                && form.getCreatedFrom().isAfter(form.getCreatedTo())) {
            errors.rejectValue("createdTo", "e.td.todo.8005");
        }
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

e.td.todo.8005 = 終了日は開始日以降の日付を入力してください。
typeMismatch.todoSearchForm.createdFrom = 開始日を正しい日付で入力してください。
typeMismatch.todoSearchForm.createdTo = 終了日を正しい日付で入力してください。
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

### 演習4の③：`${…}` の値は、どこで入れたか

| `${…}` | Model に入れた所 | 説明 |
|---|---|---|
| `${f:h(page.totalElements)}` | `showPage` の `model.addAttribute("page", page);` | `page` という名前で入れた `Page` の `getTotalElements()` が呼ばれる |
| `${f:h(todo.todoTitle)}` | 同じ `model.addAttribute("page", page);` | `todo` は、Model に入れた名前ではない。`list.jsp` の `<c:forEach items="${page.content}" var="todo">` が、`page` の中の `Todo` を1件ずつ取り出して付けた名前 |
| `${f:query(todoSearchForm)}` | `@ModelAttribute` を付けた `setUpSearchForm` の `return new TodoSearchForm();` | 戻り値が、クラス名の先頭を小文字にした名前（`todoSearchForm`）で Model に入る。だから `model.addAttribute` を書かなくても使える |

3つ目は、Model に入れる所と、URL の値を入れる所が別です。

1. `setUpSearchForm` が `list` より先に呼ばれ、**空の** `TodoSearchForm` が Model に入ります。
2. Spring MVC が、その `TodoSearchForm` に URL のパラメータの値を入れて、`list` の引数 `@Validated TodoSearchForm todoSearchForm` に渡します。Model の中と `list` の引数は、同じ1つのオブジェクトです。だから、JSP で使うときには、検索条件が入っています。

ToDo のタイトルも検索条件も、もとは利用者が入力した文字です。そのため、出す場所に合わせて変換します。一覧のタイトルは、`f:h()` でエスケープします（Day15 の7.2節「XSS 対策：画面に出す値は必ず `f:h()` でエスケープする」）。検索フォームの入力欄に戻す検索条件は、`<form:input>` が自動でエスケープします。リンクの URL に付ける検索条件は、`f:query()` が URL に使える形に変換します。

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

    @Test
    void 他人のToDoは更新できない_B03() throws Exception {
        Todo other = todo(todoRepository, "web_other", "変更前", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", other.getTodoId()).param("todoTitle", "変更後").param("version", "1"))
                .andExpect(status().isNotFound());
        assertEquals("変更前", todoRepository.findById(other.getTodoId()).orElseThrow().getTodoTitle());
    }

    @Test
    void 開始日が終了日より後なら検索しない_B09() throws Exception {
        mockMvc.perform(get("/todo/list").with(loginAs(me))
                .param("createdFrom", "2026-04-02").param("createdTo", "2026-04-01"))
                .andExpect(model().attributeHasFieldErrorCode("todoSearchForm", "createdTo", "e.td.todo.8005"))
                .andExpect(model().attributeDoesNotExist("page"));
    }

    @Test
    void 不正な日付なら変換エラーで検索しない() throws Exception {
        mockMvc.perform(get("/todo/list").with(loginAs(me)).param("createdFrom", "2026-02-30"))
                .andExpect(model().attributeHasFieldErrors("todoSearchForm", "createdFrom"))
                .andExpect(model().attributeDoesNotExist("page"));
    }

    @Test
    void 作成日の両端を含めて自分の分だけを検索できる_B09() throws Exception {
        LocalDateTime start = LocalDateTime.of(2026, 4, 1, 0, 0);
        todo(todoRepository, "web_me", "前日", false, start.minusSeconds(1));
        todo(todoRepository, "web_me", "当日朝", false, start);
        todo(todoRepository, "web_me", "当日夜", true, start.plusDays(1).minusSeconds(1));
        todo(todoRepository, "web_me", "翌日", false, start.plusDays(1));
        todo(todoRepository, "web_other", "他人", false, start);

        assertEquals(2, search("2026-04-01", "2026-04-01").getTotalElements());
        assertEquals(3, search("2026-04-01", "").getTotalElements());
        assertEquals(3, search("", "2026-04-01").getTotalElements());
        assertEquals(4, search("", "").getTotalElements());
    }

    private Page<?> search(String from, String to) throws Exception {
        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me))
                .param("createdFrom", from).param("createdTo", to))
                .andExpect(model().hasNoErrors()).andReturn();
        return (Page<?>) result.getModelAndView().getModel().get("page");
    }
}
```

## 演習5：検索条件が次のページに残るか

### `search-test-data.sql`

```sql
INSERT INTO account (username, password, first_name, last_name)
SELECT 'hanako', password, 'Hanako', 'Sato' FROM account WHERE username = 'demo'
ON CONFLICT (username) DO NOTHING;

INSERT INTO todo (todo_id, username, todo_title, finished, created_at)
SELECT 'search-day19-' || n, CASE WHEN n = 13 THEN 'hanako' ELSE 'demo' END,
       '買い物19_% ' || n, true, TIMESTAMP '2026-04-01 23:59:59' + (n - 1) * INTERVAL '1 day'
FROM generate_series(1, 13) AS sample(n)
ON CONFLICT (todo_id) DO NOTHING;
```

### 手順2・3：冒頭の依頼への答えと、終了日の夜の1件

「4月に作った完了済みの買い物だけ見たい」への答えは、この練習データでは12件です（1ページ目に10件、2ページ目に2件）。13件目は hanako の ToDo なので、`demo` の検索には出ません。

開始日・終了日ともに4月1日にすると、`買い物19_% 1`（4月1日 23時59分59秒）の1件が出ます。終了日の条件の書き方で、結果は次のように変わります。

| 終了日の条件 | 4月1日だけを指定したとき | 理由 |
|---|---|---|
| 4月1日の0時以下 | 0件 | 23時59分59秒は、4月1日の0時より後なので落ちる |
| 4月2日の0時未満（今日の SQL） | 1件 | 4月1日の終わりまで入る |

4月1日から30日の指定では、`demo` の検索対象は4月12日までなので、どちらの条件でも12件です。件数が合っていても、終了日当日のデータがなければ、条件の誤りには気づけません。手順3で終了日を4月1日にするのは、そのためです。

### 手順4：0件のときと、入力エラーのときの表示

| | 0件のとき（手順4） | 入力エラーのとき（手順3で、開始日だけを4月2日にしたとき） |
|---|---|---|
| 一覧の場所 | 「ToDoはありません。」 | 「検索条件を確かめてください。」 |
| 終了日の欄の横 | 何も出ない | 「終了日は開始日以降の日付を入力してください。」 |
| 検索したか | 検索した。条件に合う ToDo がなかった | 検索していない |

どちらも一覧の表は出ず、入力した検索条件は、検索フォームに残ります。0件は正しい検索の結果なので、エラーのメッセージは出ません。
