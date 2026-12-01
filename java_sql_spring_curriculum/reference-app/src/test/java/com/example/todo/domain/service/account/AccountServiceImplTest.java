package com.example.todo.domain.service.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.Clock;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.time.ClockFactory;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@ExtendWith(MockitoExtension.class)
class AccountServiceImplTest {

    @Mock
    AccountRepository accountRepository;

    @Mock
    PasswordEncoder passwordEncoder;

    @Mock
    ClockFactory clockFactory;

    AccountServiceImpl accountService;

    @BeforeEach
    void setUp() {
        accountService = new AccountServiceImpl(accountRepository, passwordEncoder, clockFactory);
    }

    @Test
    void 登録するとパスワードはハッシュ化して保存される_R06() {
        when(clockFactory.tick()).thenReturn(Clock.systemDefaultZone());
        when(accountRepository.existsByUsername("taro")).thenReturn(false);
        when(passwordEncoder.encode("password123")).thenReturn("{pbkdf2}hashed");

        Account account = accountService.register("taro", "password123");

        assertEquals("taro", account.getUsername());
        assertEquals("{pbkdf2}hashed", account.getPassword());
        verify(accountRepository).create(account);
    }

    @Test
    void ユーザー名が使われていたら登録できない_R05() {
        when(accountRepository.existsByUsername("demo")).thenReturn(true);

        BusinessException e = assertThrows(BusinessException.class,
                () -> accountService.register("demo", "password123"));

        assertEquals("e.td.account.8001", e.getResultMessages().getList().get(0).getCode());
        verify(accountRepository, never()).create(any());
    }
}
