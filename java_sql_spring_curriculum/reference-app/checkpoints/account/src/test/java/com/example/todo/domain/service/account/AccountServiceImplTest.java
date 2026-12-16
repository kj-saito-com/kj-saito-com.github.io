package com.example.todo.domain.service.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.terasoluna.gfw.common.exception.BusinessException;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@ExtendWith(MockitoExtension.class)
class AccountServiceImplTest {

    @Mock
    AccountRepository accountRepository;

    @Mock
    PasswordEncoder passwordEncoder;

    @InjectMocks
    AccountServiceImpl accountService;

    @Test
    void 登録するとパスワードはハッシュ化して保存される_B07() {
        when(accountRepository.findById("taro")).thenReturn(Optional.empty());
        when(passwordEncoder.encode("password123")).thenReturn("{pbkdf2}hashed");
        Account account = new Account();
        account.setUsername("taro");

        Account created = accountService.create(account, "password123");

        assertEquals("{pbkdf2}hashed", created.getPassword());
        verify(accountRepository).create(account);
    }

    @Test
    void ユーザー名が使われていたら登録できない_B06() {
        when(accountRepository.findById("demo")).thenReturn(Optional.of(new Account()));
        Account account = new Account();
        account.setUsername("demo");

        BusinessException e = assertThrows(BusinessException.class,
                () -> accountService.create(account, "password123"));

        assertEquals("e.td.account.8001", e.getResultMessages().getList().get(0).getCode());
        verify(accountRepository, never()).create(any());
    }

    @Test
    void 同時に同じユーザー名が登録されたら登録できない_B06() {
        // 先の確認では見つからないのに、INSERT で主キー制約のエラーになる＝その間に別の人が登録した
        when(accountRepository.findById("taro")).thenReturn(Optional.empty());
        doThrow(new DuplicateKeyException("account_pkey")).when(accountRepository).create(any());
        Account account = new Account();
        account.setUsername("taro");

        BusinessException e = assertThrows(BusinessException.class,
                () -> accountService.create(account, "password123"));

        assertEquals("e.td.account.8001", e.getResultMessages().getList().get(0).getCode());
    }
}
