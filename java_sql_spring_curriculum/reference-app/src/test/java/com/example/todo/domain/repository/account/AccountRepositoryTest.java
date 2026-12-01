package com.example.todo.domain.repository.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDateTime;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Account;

@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class AccountRepositoryTest {

    @Autowired
    AccountRepository accountRepository;

    @Test
    void 初期データのdemoユーザーを取得できる() {
        Account demo = accountRepository.findByUsername("demo").orElseThrow();
        assertTrue(demo.getPassword().startsWith("{bcrypt}"));
        assertTrue(demo.isEnabled());
    }

    @Test
    void 登録してユーザー名で存在確認できる() {
        assertFalse(accountRepository.existsByUsername("new_user"));

        Account account = newAccount("new_user");
        accountRepository.create(account);

        assertNotNull(account.getAccountId());
        assertTrue(accountRepository.existsByUsername("new_user"));
        assertEquals(account.getAccountId(),
                accountRepository.findByIdForUpdate(account.getAccountId()).orElseThrow().getAccountId());
    }

    @Test
    void 同じユーザー名は登録できない() {
        accountRepository.create(newAccount("dup_user"));
        assertThrows(DuplicateKeyException.class, () -> accountRepository.create(newAccount("dup_user")));
    }

    private Account newAccount(String username) {
        Account account = new Account();
        account.setUsername(username);
        account.setPassword("{bcrypt}dummy");
        account.setEnabled(true);
        account.setCreatedAt(LocalDateTime.now());
        account.setUpdatedAt(LocalDateTime.now());
        return account;
    }
}
