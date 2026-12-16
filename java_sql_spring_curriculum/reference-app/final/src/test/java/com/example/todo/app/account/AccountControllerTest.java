package com.example.todo.app.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.web.servlet.MvcResult;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Account;
import com.example.todo.domain.service.account.AccountSharedService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

class AccountControllerTest extends WebTestSupport {

    @Autowired
    AccountSharedService accountSharedService;

    @Test
    void ログイン中のアカウント情報を表示できる() throws Exception {
        AccountUserDetails demo = new AccountUserDetails(accountSharedService.findOne("demo"));

        MvcResult result = mockMvc.perform(get("/account").with(user(demo)))
                .andExpect(view().name("account/view"))
                .andReturn();

        Account account = (Account) result.getModelAndView().getModel().get("account");
        assertEquals("Taro", account.getFirstName());
        assertEquals("Yamada", account.getLastName());
    }
}
