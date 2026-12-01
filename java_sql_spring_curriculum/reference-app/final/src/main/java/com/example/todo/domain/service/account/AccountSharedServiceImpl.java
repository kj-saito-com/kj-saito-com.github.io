package com.example.todo.domain.service.account;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;

import com.example.todo.domain.model.Account;
import com.example.todo.domain.repository.account.AccountRepository;

@Service
public class AccountSharedServiceImpl implements AccountSharedService {

    private final AccountRepository accountRepository;

    public AccountSharedServiceImpl(AccountRepository accountRepository) {
        this.accountRepository = accountRepository;
    }

    @Override
    @Transactional(readOnly = true)
    public Account findOne(String username) {
        return accountRepository.findById(username).orElseThrow(
                () -> new ResourceNotFoundException("The given account is not found! username=" + username));
    }
}
