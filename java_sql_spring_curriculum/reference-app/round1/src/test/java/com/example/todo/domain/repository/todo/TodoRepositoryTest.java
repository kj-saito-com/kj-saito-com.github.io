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
