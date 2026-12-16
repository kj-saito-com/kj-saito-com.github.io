package com.example.todo.domain.service.todo;

import java.util.List;

import com.example.todo.domain.model.Todo;

/**
 * ToDoの業務処理。
 */
public interface TodoService {

    /** Day17：自分のToDoを新しい順に全件取得する（チュートリアルの findAll を置き換え）。 */
    List<Todo> findAll(String username);

    /** Day17：自分のものでなければ ResourceNotFoundException（B03）。 */
    Todo findOne(String todoId, String username);

    /** Todoチュートリアル：B01。 */
    Todo create(Todo todo);

    /** Day18：B03、B05。 */
    Todo update(Todo todo);

    /** Todoチュートリアル：B02（Day17 から B03 も）。 */
    Todo finish(String todoId, String username);

    /** Todoチュートリアル（Day17 から B03 も）。 */
    void delete(String todoId, String username);

    /** Day18：B01、B03、B04。 */
    Todo unfinish(String todoId, String username);
}
