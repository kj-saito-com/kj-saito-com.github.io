package com.example.todo.domain.service.account;

import com.example.todo.domain.model.Account;

/**
 * アカウントの登録（Day19）。
 */
public interface AccountService {

    /** B06：ユーザー名が使われていれば BusinessException。B07：パスワードはハッシュ化して保存する。 */
    Account create(Account account, String rawPassword);
}
