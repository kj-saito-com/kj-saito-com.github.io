package com.example.todo.app.account;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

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
        assertEquals("Yamada", account.getLastName());
    }

    @Test
    void 登録画面はログインしなくても表示できる() throws Exception {
        mockMvc.perform(get("/account/createForm"))
                .andExpect(status().isOk())
                .andExpect(view().name("account/createForm"));
    }

    @Test
    void 登録したアカウントでログインできる() throws Exception {
        mockMvc.perform(create("new_user", "password123", "password123"))
                .andExpect(redirectedUrl("/login/loginForm"));

        mockMvc.perform(formLogin("/login").user("new_user").password("password123"))
                .andExpect(redirectedUrl("/"));
    }

    @Test
    void 日本語や長いパスワードでも登録してログインできる() throws Exception {
        for (String[] c : new String[][] { { "ja_user", "あいうえおかきくけこ" }, { "long_user", "a".repeat(128) } }) {
            mockMvc.perform(create(c[0], c[1], c[1])).andExpect(redirectedUrl("/login/loginForm"));
            mockMvc.perform(formLogin("/login").user(c[0]).password(c[1])).andExpect(redirectedUrl("/"));
        }
    }

    @Test
    void 確認用パスワードが違うとエラーになる() throws Exception {
        mockMvc.perform(create("new_user", "password123", "password999"))
                .andExpect(view().name("account/createForm"))
                .andExpect(model().attributeHasFieldErrorCode("accountCreateForm", "confirmPassword",
                        "e.td.account.8002"));
    }

    @Test
    void パスワードが短すぎたり長すぎたりするとエラーになる() throws Exception {
        for (String password : new String[] { "a".repeat(7), "a".repeat(129) }) {
            mockMvc.perform(create("new_user", password, password))
                    .andExpect(view().name("account/createForm"))
                    .andExpect(model().attributeHasFieldErrorCode("accountCreateForm", "password", "Size"));
        }
    }

    @Test
    void 使われているユーザー名は登録できない_B06() throws Exception {
        mockMvc.perform(create("demo", "password123", "password123"))
                .andExpect(view().name("account/createForm"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    private MockHttpServletRequestBuilder create(String username, String password, String confirmPassword) {
        return post("/account/create").with(csrf())
                .param("username", username)
                .param("password", password)
                .param("confirmPassword", confirmPassword)
                .param("firstName", "Hanako")
                .param("lastName", "Sato");
    }
}
