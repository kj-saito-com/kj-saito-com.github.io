package com.example.todo.domain.model;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;

import org.junit.jupiter.api.Test;

/**
 * Todo の期限切れの判定（Day20 追加課題）のテスト。データベースも Spring も使わない。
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
