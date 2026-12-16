---
layout: default
title: "Day 13: ドメイン層とRepository（MyBatis） - 解答例"
---
# Day 13: ドメイン層とRepository（MyBatis） - 解答例

このページのコードは、1周目の完成版 [`reference-app/round1`](https://github.com/kj-saito-com/kj-saito-com.github.io/tree/main/java_sql_spring_curriculum/reference-app/round1) から取っています。GitHub Actions で、PostgreSQL 18 につないでテストが通ることを毎回確かめています。

## 演習1: Model を作る

### `src/main/java/com/example/todo/domain/model/Todo.java`

```java
package com.example.todo.domain.model;

import java.io.Serializable;
import java.time.LocalDateTime;

/**
 * ToDo（todo テーブルの1行）。Todoチュートリアルと同じ項目。
 */
public class Todo implements Serializable {

    private static final long serialVersionUID = 1L;

    private String todoId;

    private String todoTitle;

    private boolean finished;

    private LocalDateTime createdAt;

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
}
```

## 演習2: Repository のインタフェースを作る

### `src/main/java/com/example/todo/domain/repository/todo/TodoRepository.java`

```java
package com.example.todo.domain.repository.todo;

import java.util.Collection;
import java.util.Optional;

import com.example.todo.domain.model.Todo;

/**
 * todo テーブルを操作する Repository（Todoチュートリアルと同じ）。
 * このインタフェースがそのまま MyBatis の Mapper になる（実装クラスは作らない）。
 * SQL は src/main/resources/com/example/todo/domain/repository/todo/TodoRepository.xml に書く。
 */
public interface TodoRepository {

    Optional<Todo> findById(String todoId);

    Collection<Todo> findAll();

    void create(Todo todo);

    /** 更新できたら true。 */
    boolean update(Todo todo);

    void delete(Todo todo);

    long countByFinished(boolean finished);
}
```

## 演習3: SQL を XML に書く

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
    </resultMap>

    <select id="findById" parameterType="String" resultMap="todoResultMap">
        SELECT
            todo_id,
            todo_title,
            finished,
            created_at
        FROM
            todo
        WHERE
            todo_id = #{todoId}
    </select>

    <select id="findAll" resultMap="todoResultMap">
        SELECT
            todo_id,
            todo_title,
            finished,
            created_at
        FROM
            todo
        ORDER BY
            created_at DESC, todo_id
    </select>

    <insert id="create" parameterType="Todo">
        INSERT INTO todo (
            todo_id,
            todo_title,
            finished,
            created_at
        ) VALUES (
            #{todoId},
            #{todoTitle},
            #{finished},
            #{createdAt}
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

    <select id="countByFinished" parameterType="_boolean" resultType="_long">
        SELECT
            COUNT(*)
        FROM
            todo
        WHERE
            finished = #{finished}
    </select>
</mapper>
```

### 解説

1. **`findAll` の並び順**：`ORDER BY created_at DESC, todo_id` で、作成日時の新しい順に並べます。作成日時がまったく同じ ToDo があると、`created_at` だけでは並び順が決まらず、実行するたびに順番が変わることがあります。2番目の条件に、必ず値が違う `todo_id` を入れておくと、順番が毎回同じになります。
2. **`create`**：`parameterType="Todo"` なので、`#{todoId}` などは `Todo` のゲッターから値を取り出します。
3. **`update`**：作成日時は変えないので、`SET` には `todo_title` と `finished` だけを書きます。戻り値が `boolean` のメソッドでは、MyBatis が「更新した行数が1以上なら `true`」に変換します。
4. **`countByFinished`**：`parameterType="_boolean"`・`resultType="_long"` は、基本型の `boolean`・`long` を表します。引数が1つだけのときは、`#{finished}` のように、引数の名前で値を取り出せます。

## 演習4: Repository をテストする

### `src/test/java/com/example/todo/domain/repository/todo/TodoRepositoryTest.java`

```java
package com.example.todo.domain.repository.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;

/**
 * TodoRepository のテスト。実際の PostgreSQL（todo データベース）に接続して SQL を確認する。
 * テストごとにトランザクションをロールバックするので、データベースの中身は変わらない。
 */
@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class TodoRepositoryTest {

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @BeforeEach
    void setUp() {
        // ほかの人が作ったデータに影響されないよう、テストの中では todo を空にしてから始める（最後にロールバックされる）
        jdbcTemplate.update("DELETE FROM todo");
    }

    @Test
    void createしたToDoをfindByIdで取得できる() {
        Todo todo = newTodo("牛乳を買う", false, LocalDateTime.of(2026, 4, 1, 9, 0));
        todoRepository.create(todo);

        Optional<Todo> found = todoRepository.findById(todo.getTodoId());

        assertTrue(found.isPresent());
        assertEquals("牛乳を買う", found.get().getTodoTitle());
        assertFalse(found.get().isFinished());
        assertEquals(LocalDateTime.of(2026, 4, 1, 9, 0), found.get().getCreatedAt());
    }

    @Test
    void 存在しないIDならfindByIdは空を返す() {
        assertFalse(todoRepository.findById("no-such-id").isPresent());
    }

    @Test
    void findAllは作成日時の新しい順に返す() {
        todoRepository.create(newTodo("古い", false, LocalDateTime.of(2026, 4, 1, 9, 0)));
        todoRepository.create(newTodo("新しい", false, LocalDateTime.of(2026, 4, 2, 9, 0)));

        List<Todo> todos = new ArrayList<>(todoRepository.findAll());

        assertEquals(2, todos.size());
        assertEquals("新しい", todos.get(0).getTodoTitle());
    }

    @Test
    void 完了状態ごとに件数を数えられる() {
        todoRepository.create(newTodo("a", false, LocalDateTime.now()));
        todoRepository.create(newTodo("b", false, LocalDateTime.now()));
        todoRepository.create(newTodo("c", true, LocalDateTime.now()));

        assertEquals(2, todoRepository.countByFinished(false));
        assertEquals(1, todoRepository.countByFinished(true));
    }

    @Test
    void 更新できる() {
        Todo todo = newTodo("ToDo", false, LocalDateTime.now());
        Todo other = newTodo("ほかのToDo", false, LocalDateTime.now());
        todoRepository.create(todo);
        todoRepository.create(other);

        todo.setTodoTitle("変更後");
        todo.setFinished(true);
        assertTrue(todoRepository.update(todo));

        Todo updated = todoRepository.findById(todo.getTodoId()).orElseThrow();
        assertEquals("変更後", updated.getTodoTitle());
        assertTrue(updated.isFinished());

        // 更新していない ToDo は、変わらずに残っていること
        Todo notUpdated = todoRepository.findById(other.getTodoId()).orElseThrow();
        assertEquals("ほかのToDo", notUpdated.getTodoTitle());
        assertFalse(notUpdated.isFinished());
    }

    @Test
    void 削除できる() {
        Todo todo = newTodo("ToDo", false, LocalDateTime.now());
        Todo other = newTodo("ほかのToDo", false, LocalDateTime.now());
        todoRepository.create(todo);
        todoRepository.create(other);

        todoRepository.delete(todo);

        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
        assertTrue(todoRepository.findById(other.getTodoId()).isPresent(), "削除していない ToDo は残る");
    }

    private Todo newTodo(String title, boolean finished, LocalDateTime createdAt) {
        Todo todo = new Todo();
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setTodoTitle(title);
        todo.setFinished(finished);
        todo.setCreatedAt(createdAt);
        return todo;
    }
}
```

### 実行結果

```
[INFO] Tests run: 6, Failures: 0, Errors: 0, Skipped: 0
```

### 解説

1. **`findAll` のテスト**：`findAll` の戻り値は `Collection<Todo>` で、「何番目」を指定して取り出せません。`new ArrayList<>(…)` で `List` に入れると、`get(0)` で1件目を取り出せます。わざと古い方を先に登録しているので、並べ替えが正しくなければ1件目が「古い」になり、テストが失敗します。
2. **件数のテスト**：完了と未完了の件数を変えておく（2件と1件）と、条件を逆に書いてしまった間違い（`finished` の条件の書き忘れなど）にも気付けます。
3. **更新と削除のテスト**：対象の ToDo が変わったことだけでなく、**もう1件が変わっていない** ことも確かめています。`WHERE` を書き忘れた `UPDATE`・`DELETE` は、エラーにならずに全部の行を変えてしまうので、ほかのデータを1件置いておかないと、間違いが見つかりません。「更新できる」では、`SET` の書き忘れに気付けるように、タイトルと完了状態の両方を変えています。
4. **`@BeforeEach` で `DELETE FROM todo` している理由**：テストは、自分のパソコンの `todo` データベースで動きます。Day15 以降に画面から ToDo を登録すると、そのデータが残っています。`findAll` や件数のテストが、残っているデータに左右されないよう、テストの最初に空にしています。`@Transactional` があるので、この `DELETE` もテストの最後に取り消され、画面から登録したデータは消えません。

### よくあるエラー

コンソールの **いちばん下の `Caused by:`** に、次のような文が出ていないか確認します。

| エラーの文 | 原因 | 対処 |
|---|---|---|
| `Connection to localhost:5432 refused` | PostgreSQL が動いていない | Windows は「サービス」で PostgreSQL を開始、Mac は Postgres.app で「Start」 |
| `password authentication failed for user "todo"` | パスワードが違う | `todo-infra.properties` の `database.password` を確認（後ろに空白がないか） |
| `relation "todo" does not exist` | `todo` テーブルがない、または別のデータベース・別のユーザーで作った | Day12 演習3 の `schema.sql` を、`todo` ユーザーで `todo` データベースに実行する |
| `Invalid bound statement (not found): com.example.todo.domain.repository.todo.TodoRepository.findById` | XML が見つからない、または `namespace`・`id` がインタフェースと合っていない | XML の置き場所（`src/main/resources` の下の、Repository と同じフォルダ構成）、`namespace` のつづり、`id` とメソッド名を確認 |
| `No qualifying bean of type 'com.example.todo.domain.repository.todo.TodoRepository'` | Repository のパッケージが `@MapperScan` の範囲（`com.example.todo.domain.repository` の下）の外にある | パッケージ名を確認 |

## 演習5: `#{…}` と `${…}` の違いを考える

1. **`abc` が渡されたとき**
   - A（`#{todoId}`）：次の SQL と、値 `abc` が **別々に** データベースに送られます。データベースは `?` の場所に値 `abc` を当てはめて実行します。

     ```sql
     -- 送られる SQL
     SELECT todo_id, todo_title, finished, created_at
     FROM todo
     WHERE todo_id = ?
     -- 別に送られる値：1番目の ? = abc（文字列）
     ```

   - B（`'${todoId}'`）：値が SQL の文字としてつながり、次の SQL がそのまま送られます。この場合は、結果だけ見ると A と同じです。

     ```sql
     SELECT todo_id, todo_title, finished, created_at
     FROM todo
     WHERE todo_id = 'abc'
     ```

2. **`' OR '1'='1` が渡されたとき**
   - B：次の SQL になります。

     ```sql
     SELECT todo_id, todo_title, finished, created_at
     FROM todo
     WHERE todo_id = '' OR '1'='1'
     ```

     `'${todoId}'` の前後の `'` と、値の中の `'` がつながって、条件が「`todo_id = ''`（空文字）」**または**「`'1'='1'`」に変わってしまいます。`'1'='1'` は常に正しいので、**すべての行** が条件に合ってしまいます。他人の ToDo を見られたり、`DELETE` の SQL なら全件消されたりする危険があります（**SQLインジェクション**）。
   - A：送られる SQL は、`abc` のときと **まったく同じ** です。変わるのは、別に送られる値だけです。

     ```sql
     -- 送られる SQL
     SELECT todo_id, todo_title, finished, created_at
     FROM todo
     WHERE todo_id = ?
     -- 別に送られる値：1番目の ? = ' OR '1'='1（文字列）
     ```

     データベースは、`' OR '1'='1` という11文字の **文字列そのもの** を ID として探すだけです。値の中の `'` はただの文字で、SQL の区切りにはなりません（あえて1本の SQL で書くと `WHERE todo_id = ''' OR ''1''=''1'` に当たります。`''` は文字列の中の `'` 1文字です）。そんな ID の ToDo はないので、何も見つかりません。
   - A では、値に何が入っても SQL の形（`WHERE todo_id = ?`）は変わりません。B では、値によって SQL の形そのものが変わってしまいます。ここが2つの違いです。
3. **Day10 との対応**：「プリペアドステートメントを使う」対策です。MyBatis の `#{…}` は、内部で JDBC の `PreparedStatement` を使っています。テストのログに出る `Preparing: … WHERE todo_id = ?` と `Parameters: …` は、SQL と値が別々に送られている様子です。
