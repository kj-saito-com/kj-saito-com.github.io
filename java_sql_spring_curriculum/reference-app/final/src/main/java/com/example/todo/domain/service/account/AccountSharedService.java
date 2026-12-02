package com.example.todo.domain.service.account;

import com.example.todo.domain.model.Account;

/**
 * アカウントを探す処理（セキュリティチュートリアルと同じ）。
 * ほかの Service からも使う共通の処理なので SharedService という名前にしている。
 */
public interface AccountSharedService {

    /** 見つからなければ ResourceNotFoundException。 */
    Account findOne(String username);
}
