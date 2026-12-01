package com.example.todo.domain.service.account;

import com.example.todo.domain.model.Account;

/**
 * アカウントの業務処理。
 */
public interface AccountService {

    /** R05：ユーザー名が使われていれば BusinessException。R06：パスワードはハッシュ化して保存する。 */
    Account register(String username, String rawPassword);
}
