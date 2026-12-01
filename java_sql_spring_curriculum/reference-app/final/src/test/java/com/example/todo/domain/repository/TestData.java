package com.example.todo.domain.repository;

import java.time.LocalDateTime;
import java.util.UUID;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * テストデータを作るための小さな部品。
 */
public final class TestData {

    private TestData() {
    }

    public static Account account(AccountRepository repository, String username) {
        Account account = new Account();
        account.setUsername(username);
        account.setPassword("{pbkdf2}dummy");
        account.setFirstName("First");
        account.setLastName("Last");
        repository.create(account);
        return account;
    }

    public static Todo todo(TodoRepository repository, String username, String title, boolean finished,
            LocalDateTime createdAt) {
        Todo todo = new Todo();
        todo.setTodoId(UUID.randomUUID().toString());
        todo.setUsername(username);
        todo.setTodoTitle(title);
        todo.setFinished(finished);
        todo.setCreatedAt(createdAt);
        todo.setVersion(1); // create は version=1 で登録する
        repository.create(todo);
        return todo;
    }
}
