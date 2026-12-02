package com.example.todo.app.todo;

import static com.example.todo.domain.repository.TestData.account;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.time.LocalDate;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

/**
 * 期限日（Day20 追加課題）の画面のテスト。
 */
class TodoDueDateControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    Account me;

    @BeforeEach
    void setUp() {
        me = account(accountRepository, "due_web_me");
    }

    RequestPostProcessor loginAs(Account account) {
        return user(new AccountUserDetails(account));
    }

    @Test
    void 期限日を付けて作成できる() throws Exception {
        LocalDate tomorrow = LocalDate.now().plusDays(1);
        // <input type="date"> と同じ「yyyy-MM-dd」の形で送る
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限あり").param("dueDate", tomorrow.toString()))
                .andExpect(redirectedUrl("/todo/list"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me))).andReturn();
        Page<?> page = (Page<?>) result.getModelAndView().getModel().get("page");
        assertEquals(tomorrow, ((Todo) page.getContent().get(0)).getDueDate());
    }

    @Test
    void 過去の期限日では作成できない_B08() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限切れ").param("dueDate", LocalDate.now().minusDays(1).toString()))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "dueDate", "FutureOrPresent"));
    }

    @Test
    void 日付でない値はエラーになる() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "期限").param("dueDate", "あした"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "dueDate", "typeMismatch"));
    }
}
