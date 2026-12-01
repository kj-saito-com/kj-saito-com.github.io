package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.inOrder;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.Clock;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.Optional;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InOrder;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.time.ClockFactory;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * TodoServiceImpl の単体テスト。Repository はモック（偽物）に置き換えて、業務ルールだけを確認する。
 */
@ExtendWith(MockitoExtension.class)
class TodoServiceImplTest {

    static final Long ACCOUNT_ID = 1L;

    static final LocalDateTime NOW = LocalDateTime.of(2026, 4, 1, 9, 0);

    @Mock
    TodoRepository todoRepository;

    @Mock
    AccountRepository accountRepository;

    @Mock
    ClockFactory clockFactory;

    TodoServiceImpl todoService;

    @BeforeEach
    void setUp() {
        todoService = new TodoServiceImpl(todoRepository, accountRepository, clockFactory);
    }

    /** 現在時刻を NOW に固定する（テストのたびに結果が変わらないようにするため）。 */
    void fixClock() {
        ZoneId zone = ZoneId.systemDefault();
        Instant instant = NOW.atZone(zone).toInstant();
        when(clockFactory.tick()).thenReturn(Clock.fixed(instant, zone));
    }

    void lockAccount() {
        Account account = new Account();
        account.setAccountId(ACCOUNT_ID);
        when(accountRepository.findByIdForUpdate(ACCOUNT_ID)).thenReturn(Optional.of(account));
    }

    @Test
    void findOne_自分のToDoなら取得できる() {
        Todo todo = todo(10L, ACCOUNT_ID, false);
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo));

        assertEquals(todo, todoService.findOne(10L, ACCOUNT_ID));
    }

    @Test
    void findOne_他人のToDoは見つからない扱いになる_R01() {
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, 99L, false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.findOne(10L, ACCOUNT_ID));
    }

    @Test
    void create_未完了が4件なら作成できる() {
        fixClock();
        lockAccount();
        when(todoRepository.countByAccountIdAndCompleted(ACCOUNT_ID, false)).thenReturn(4L);
        Todo todo = new Todo();
        todo.setAccountId(ACCOUNT_ID);
        todo.setTitle("新しいToDo");

        Todo created = todoService.create(todo);

        assertFalse(created.isCompleted());
        assertEquals(NOW, created.getCreatedAt());
        assertEquals(1, created.getVersion());
        // 件数を数える前にアカウント行をロックしていること（R02 を確実に守るため）
        InOrder order = inOrder(accountRepository, todoRepository);
        order.verify(accountRepository).findByIdForUpdate(ACCOUNT_ID);
        order.verify(todoRepository).countByAccountIdAndCompleted(ACCOUNT_ID, false);
        order.verify(todoRepository).create(todo);
    }

    @Test
    void create_未完了が5件なら作成できない_R02() {
        lockAccount();
        when(todoRepository.countByAccountIdAndCompleted(ACCOUNT_ID, false)).thenReturn(5L);
        Todo todo = new Todo();
        todo.setAccountId(ACCOUNT_ID);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(todo));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).create(any());
    }

    @Test
    void update_バージョンが合わなければ業務エラー_R04() {
        fixClock();
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, false)));
        when(todoRepository.update(any())).thenReturn(false);
        Todo input = todo(10L, ACCOUNT_ID, false);
        input.setTitle("変更後");
        input.setVersion(1);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.update(input));

        assertEquals("e.td.todo.8004", e.getResultMessages().getList().get(0).getCode());
    }

    @Test
    void update_成功するとバージョンが1増える() {
        fixClock();
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, false)));
        when(todoRepository.update(any())).thenReturn(true);
        Todo input = todo(10L, ACCOUNT_ID, false);
        input.setTitle("変更後");
        input.setVersion(3);

        Todo updated = todoService.update(input);

        assertEquals("変更後", updated.getTitle());
        assertEquals(4, updated.getVersion());
        assertEquals(NOW, updated.getUpdatedAt());
    }

    @Test
    void complete_未完了なら完了にでき_完了日時が入る() {
        fixClock();
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, false)));
        when(todoRepository.update(any())).thenReturn(true);

        Todo completed = todoService.complete(10L, ACCOUNT_ID);

        assertTrue(completed.isCompleted());
        assertEquals(NOW, completed.getCompletedAt());
    }

    @Test
    void complete_完了済みなら業務エラー_R03() {
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, true)));

        BusinessException e = assertThrows(BusinessException.class,
                () -> todoService.complete(10L, ACCOUNT_ID));

        assertEquals("e.td.todo.8002", e.getResultMessages().getList().get(0).getCode());
    }

    @Test
    void reopen_完了済みを未完了に戻せる() {
        fixClock();
        lockAccount();
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, true)));
        when(todoRepository.countByAccountIdAndCompleted(ACCOUNT_ID, false)).thenReturn(4L);
        when(todoRepository.update(any())).thenReturn(true);

        Todo reopened = todoService.reopen(10L, ACCOUNT_ID);

        assertFalse(reopened.isCompleted());
        assertNull(reopened.getCompletedAt());
    }

    @Test
    void reopen_未完了が5件なら戻せない_R02() {
        lockAccount();
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, true)));
        when(todoRepository.countByAccountIdAndCompleted(ACCOUNT_ID, false)).thenReturn(5L);

        BusinessException e = assertThrows(BusinessException.class,
                () -> todoService.reopen(10L, ACCOUNT_ID));

        assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
        verify(todoRepository, never()).update(any());
    }

    @Test
    void reopen_未完了のToDoは戻せない_R03() {
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, false)));

        BusinessException e = assertThrows(BusinessException.class,
                () -> todoService.reopen(10L, ACCOUNT_ID));

        assertEquals("e.td.todo.8003", e.getResultMessages().getList().get(0).getCode());
    }

    @Test
    void delete_自分のToDoを削除できる() {
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, ACCOUNT_ID, false)));

        todoService.delete(10L, ACCOUNT_ID);

        verify(todoRepository).delete(10L);
    }

    @Test
    void delete_他人のToDoは削除できない_R01() {
        when(todoRepository.findById(10L)).thenReturn(Optional.of(todo(10L, 99L, false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.delete(10L, ACCOUNT_ID));
        verify(todoRepository, never()).delete(any());
    }

    private Todo todo(Long todoId, Long accountId, boolean completed) {
        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setAccountId(accountId);
        todo.setTitle("ToDo");
        todo.setCompleted(completed);
        todo.setCompletedAt(completed ? NOW.minusDays(1) : null);
        todo.setVersion(1);
        assertNotNull(todo);
        return todo;
    }
}
