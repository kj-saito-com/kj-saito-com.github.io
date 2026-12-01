package com.example.todo.domain.repository.account;

import java.util.Optional;

import com.example.todo.domain.model.Account;

/**
 * account テーブルを操作する Repository（MyBatis の Mapper）。
 */
public interface AccountRepository {

    Optional<Account> findByUsername(String username);

    boolean existsByUsername(String username);

    /** SELECT … FOR UPDATE でアカウント行をロックする（業務ルール R02 用）。 */
    Optional<Account> findByIdForUpdate(Long accountId);

    /** 採番した accountId を account に設定する。 */
    void create(Account account);
}
