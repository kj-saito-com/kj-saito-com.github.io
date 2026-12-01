package com.example.todo.domain.service.account;

import java.time.LocalDateTime;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;
import org.terasoluna.gfw.common.time.ClockFactory;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@Service
@Transactional
public class AccountServiceImpl implements AccountService {

    private final AccountRepository accountRepository;

    private final PasswordEncoder passwordEncoder;

    private final ClockFactory clockFactory;

    // PasswordEncoder は3つあるので、ログイン時（SpringSecurityConfig）と同じ passwordEncoder を名前で指定する
    public AccountServiceImpl(AccountRepository accountRepository,
            @Qualifier("passwordEncoder") PasswordEncoder passwordEncoder,
            ClockFactory clockFactory) {
        this.accountRepository = accountRepository;
        this.passwordEncoder = passwordEncoder;
        this.clockFactory = clockFactory;
    }

    @Override
    public Account register(String username, String rawPassword) {
        if (accountRepository.existsByUsername(username)) {
            throw new BusinessException(ResultMessages.error().add("e.td.account.8001"));
        }
        LocalDateTime now = LocalDateTime.now(clockFactory.tick());
        Account account = new Account();
        account.setUsername(username);
        account.setPassword(passwordEncoder.encode(rawPassword));
        account.setEnabled(true);
        account.setCreatedAt(now);
        account.setUpdatedAt(now);
        try {
            accountRepository.create(account);
        } catch (DuplicateKeyException e) {
            // 存在チェックのあとに、別の人が同じユーザー名で登録した場合（UNIQUE制約で検出）
            throw new BusinessException(ResultMessages.error().add("e.td.account.8001"), e);
        }
        return account;
    }
}
