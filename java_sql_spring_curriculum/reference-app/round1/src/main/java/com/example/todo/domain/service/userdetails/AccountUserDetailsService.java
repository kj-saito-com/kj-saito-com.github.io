package com.example.todo.domain.service.userdetails;

import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.service.account.AccountSharedService;

/**
 * ログインのときに Spring Security から呼ばれ、ユーザー名からアカウントを探す。
 */
@Service
public class AccountUserDetailsService implements UserDetailsService {

    private final AccountSharedService accountSharedService;

    public AccountUserDetailsService(AccountSharedService accountSharedService) {
        this.accountSharedService = accountSharedService;
    }

    @Override
    @Transactional(readOnly = true)
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        try {
            Account account = accountSharedService.findOne(username);
            return new AccountUserDetails(account);
        } catch (ResourceNotFoundException e) {
            // Spring Security が「ユーザーが見つからない」と分かる例外に変換する
            throw new UsernameNotFoundException("user not found.", e);
        }
    }
}
