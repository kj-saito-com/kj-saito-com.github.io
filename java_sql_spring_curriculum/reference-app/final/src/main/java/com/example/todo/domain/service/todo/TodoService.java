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
