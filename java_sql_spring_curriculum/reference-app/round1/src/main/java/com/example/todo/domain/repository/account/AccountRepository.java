package com.example.todo.domain.repository.account;

import java.util.Optional;

import com.example.todo.domain.model.Account;

/**
 * account テーブルを操作する Repository（セキュリティチュートリアルと同じ）。
 */
public interface AccountRepository {

    Optional<Account> findById(String username);
}
