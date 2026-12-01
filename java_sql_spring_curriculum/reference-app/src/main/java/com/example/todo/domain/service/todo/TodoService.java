package com.example.todo.domain.service.todo;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoCriteria;

/**
 * ToDoの業務処理。
 */
public interface TodoService {

    /** 検索条件に合うToDoを1ページ分取得する。 */
    Page<Todo> findPage(TodoCriteria criteria, Pageable pageable);

    /** R01：自分のものでなければ ResourceNotFoundException。 */
    Todo findOne(Long todoId, Long accountId);

    /** R02：未完了が上限に達していれば BusinessException。 */
    Todo create(Todo todo);

    /** R01、R04：ほかの画面で先に更新されていれば BusinessException。 */
    Todo update(Todo todo);

    /** R01、R03。 */
    Todo complete(Long todoId, Long accountId);

    /** R01、R02、R03。 */
    Todo reopen(Long todoId, Long accountId);

    /** R01。 */
    void delete(Long todoId, Long accountId);
}
