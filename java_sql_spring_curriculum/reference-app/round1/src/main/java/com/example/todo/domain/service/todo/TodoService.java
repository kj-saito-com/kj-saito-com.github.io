package com.example.todo.domain.service.todo;

import java.util.Collection;

import com.example.todo.domain.model.Todo;

/**
 * ToDoの業務処理（Todoチュートリアルと同じ）。
 */
public interface TodoService {

    Collection<Todo> findAll();

    Todo create(Todo todo);

    Todo finish(String todoId);

    void delete(String todoId);
}
