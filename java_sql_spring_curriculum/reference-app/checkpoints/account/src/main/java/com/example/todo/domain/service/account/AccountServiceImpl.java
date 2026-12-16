package com.example.todo.domain.service.account;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@Service
@Transactional
public class AccountServiceImpl implements AccountService {

    private final AccountRepository accountRepository;

    private final PasswordEncoder passwordEncoder;

    // PasswordEncoder は3つあるので、ログイン時（SpringSecurityConfig）と同じ passwordEncoder を名前で指定する
    public AccountServiceImpl(AccountRepository accountRepository,
            @Qualifier("passwordEncoder") PasswordEncoder passwordEncoder) {
        this.accountRepository = accountRepository;
        this.passwordEncoder = passwordEncoder;
    }

    @Override
    public Account create(Account account, String rawPassword) {
        // B06：ユーザー名は重複できない
        if (accountRepository.findById(account.getUsername()).isPresent()) {
            throw new BusinessException(ResultMessages.error().add("e.td.account.8001"));
        }
        // B07：パスワードはハッシュ化して保存する
        account.setPassword(passwordEncoder.encode(rawPassword));
        try {
            accountRepository.create(account);
        } catch (DuplicateKeyException e) {
            // 存在チェックのあとに、別の人が同じユーザー名で登録した場合（主キー制約で検出）
            throw new BusinessException(ResultMessages.error().add("e.td.account.8001"), e);
        }
        return account;
    }
}
