package com.example.todo.domain.repository.account;

import java.util.Optional;

import com.example.todo.domain.model.Account;

/**
 * account テーブルを操作する Repository。
 */
public interface AccountRepository {

    /** セキュリティチュートリアルと同じ。 */
    Optional<Account> findById(String username);

    /** Day18：SELECT … FOR UPDATE でアカウント行をロックする（業務ルール B01 用）。 */
    Optional<Account> findByIdForUpdate(String username);

    /** Day19：アカウントを登録する。 */
    void create(Account account);
}
