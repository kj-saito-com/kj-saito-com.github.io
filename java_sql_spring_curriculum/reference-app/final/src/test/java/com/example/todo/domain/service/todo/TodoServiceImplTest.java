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
    void finish_他人のToDoは完了にできない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", false)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.finish("id-1", ME));
        verify(todoRepository, never()).update(any());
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

    @Test
    void unfinish_他人のToDoは戻せない_B03() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", "other", true)));

        assertThrows(ResourceNotFoundException.class, () -> todoService.unfinish("id-1", ME));
        verify(todoRepository, never()).update(any());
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
