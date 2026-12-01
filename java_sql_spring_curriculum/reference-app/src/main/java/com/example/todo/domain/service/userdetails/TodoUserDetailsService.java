package com.example.todo.domain.service.userdetails;

import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.domain.repository.account.AccountRepository;

/**
 * ログインのときに Spring Security から呼ばれ、ユーザー名からアカウントを探す。
 */
@Service
@Transactional(readOnly = true)
public class TodoUserDetailsService implements UserDetailsService {

    private final AccountRepository accountRepository;

    public TodoUserDetailsService(AccountRepository accountRepository) {
        this.accountRepository = accountRepository;
    }

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        return accountRepository.findByUsername(username)
                .map(TodoUserDetails::new)
                .orElseThrow(() -> new UsernameNotFoundException("user not found"));
    }
}
