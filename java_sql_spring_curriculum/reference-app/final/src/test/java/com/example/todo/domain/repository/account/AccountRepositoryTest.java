package com.example.todo.domain.repository.account;

import static com.example.todo.domain.repository.TestData.account;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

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
        Account demo = accountRepository.findById("demo").orElseThrow();
        assertTrue(demo.getPassword().startsWith("{pbkdf2}"));
        assertEquals("Taro", demo.getFirstName());
    }

    @Test
    void 登録したアカウントを取得できる() {
        assertFalse(accountRepository.findById("new_user").isPresent());

        account(accountRepository, "new_user");

        assertTrue(accountRepository.findById("new_user").isPresent());
        assertTrue(accountRepository.findByIdForUpdate("new_user").isPresent());
    }

    @Test
    void 同じユーザー名は登録できない() {
        account(accountRepository, "dup_user");
        assertThrows(DuplicateKeyException.class, () -> account(accountRepository, "dup_user"));
    }
}
