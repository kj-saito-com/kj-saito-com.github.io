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
 * 期限日（Day20 追加課題）の登録・更新のテスト。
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
