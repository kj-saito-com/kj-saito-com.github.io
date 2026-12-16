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

    @Mock
    TodoRepository todoRepository;

    @InjectMocks
    TodoServiceImpl todoService;

    @Test
    void create_未完了が4件なら作成でき_IDと作成日時が入る() {
        when(todoRepository.countByFinished(false)).thenReturn(4L);
        Todo todo = new Todo();
        todo.setTodoTitle("新しいToDo");
        todo.setFinished(true);     // 完了済みで渡しても、未完了で作られることを確かめるため

        Todo created = todoService.create(todo);

        assertNotNull(created.getTodoId());
        assertEquals(36, created.getTodoId().length(), "UUID は36文字");
        assertNotNull(created.getCreatedAt());
        assertFalse(created.isFinished());
        verify(todoRepository).create(todo);
    }

    @Test
    void create_未完了が5件なら作成できない_B01() {
        when(todoRepository.countByFinished(false)).thenReturn(5L);

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.create(new Todo()));

        assertTrue(e.getResultMessages().getList().get(0).getText().startsWith("[E001]"));
        verify(todoRepository, never()).create(any());
    }

    @Test
    void finish_未完了なら完了にできる() {
        Todo todo = todo("id-1", false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        Todo finished = todoService.finish("id-1");

        assertTrue(finished.isFinished());
        verify(todoRepository).update(todo);
    }

    @Test
    void finish_完了済みなら業務エラー_B02() {
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo("id-1", true)));

        BusinessException e = assertThrows(BusinessException.class, () -> todoService.finish("id-1"));

        assertTrue(e.getResultMessages().getList().get(0).getText().startsWith("[E002]"));
        verify(todoRepository, never()).update(any());
    }

    @Test
    void finish_存在しないToDoはResourceNotFoundException() {
        when(todoRepository.findById("no-such-id")).thenReturn(Optional.empty());

        assertThrows(ResourceNotFoundException.class, () -> todoService.finish("no-such-id"));
    }

    @Test
    void delete_ToDoを削除できる() {
        Todo todo = todo("id-1", false);
        when(todoRepository.findById("id-1")).thenReturn(Optional.of(todo));

        todoService.delete("id-1");

        verify(todoRepository).delete(todo);
    }

    private Todo todo(String todoId, boolean finished) {
        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setTodoTitle("ToDo");
        todo.setFinished(finished);
        return todo;
    }
}
