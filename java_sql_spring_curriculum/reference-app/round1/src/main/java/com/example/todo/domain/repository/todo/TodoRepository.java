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
