package com.example.todo.domain.service.userdetails;

import java.util.List;

import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.User;

import com.example.todo.domain.model.Account;

/**
 * ログイン中のユーザーの情報。Spring Security の User を継承し、Account を持たせる。
 * Controller では @AuthenticationPrincipal TodoUserDetails userDetails で受け取る。
 */
public class TodoUserDetails extends User {

    private static final long serialVersionUID = 1L;

    private final Account account;

    public TodoUserDetails(Account account) {
        super(account.getUsername(), account.getPassword(), account.isEnabled(), true, true, true,
                List.of(new SimpleGrantedAuthority("ROLE_USER")));
        this.account = account;
    }

    public Account getAccount() {
        return account;
    }
}
