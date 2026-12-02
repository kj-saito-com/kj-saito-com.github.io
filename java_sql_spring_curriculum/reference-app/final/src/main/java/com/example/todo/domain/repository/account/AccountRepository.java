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

    /** Day17：アカウントを登録する（テストで別のユーザーを作るのに使う。Day19 でアカウント登録画面からも使う）。 */
    void create(Account account);
}
