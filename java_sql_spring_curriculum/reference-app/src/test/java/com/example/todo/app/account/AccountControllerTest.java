package com.example.todo.app.account;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import org.junit.jupiter.api.Test;

import com.example.todo.app.WebTestSupport;

class AccountControllerTest extends WebTestSupport {

    @Test
    void 登録画面はログインしなくても表示できる() throws Exception {
        mockMvc.perform(get("/account/register"))
                .andExpect(status().isOk())
                .andExpect(view().name("account/registerForm"));
    }

    @Test
    void 登録したアカウントでログインできる() throws Exception {
        mockMvc.perform(post("/account/register").with(csrf())
                .param("username", "new_user")
                .param("password", "password123")
                .param("confirmPassword", "password123"))
                .andExpect(redirectedUrl("/login"));

        mockMvc.perform(formLogin("/login").user("new_user").password("password123"))
                .andExpect(redirectedUrl("/todo/list"));
    }

    @Test
    void 確認用パスワードが違うとエラーになる() throws Exception {
        mockMvc.perform(post("/account/register").with(csrf())
                .param("username", "new_user")
                .param("password", "password123")
                .param("confirmPassword", "password999"))
                .andExpect(view().name("account/registerForm"))
                .andExpect(model().attributeHasFieldErrorCode("accountForm", "confirmPassword",
                        "e.td.account.8002"));
    }

    @Test
    void パスワードが短すぎたり長すぎたりするとエラーになる() throws Exception {
        for (String password : new String[] { "a".repeat(7), "a".repeat(129) }) {
            mockMvc.perform(post("/account/register").with(csrf())
                    .param("username", "new_user")
                    .param("password", password)
                    .param("confirmPassword", password))
                    .andExpect(view().name("account/registerForm"))
                    .andExpect(model().attributeHasFieldErrorCode("accountForm", "password", "Size"));
        }
    }

    @Test
    void 長いパスワードや日本語のパスワードでも登録してログインできる() throws Exception {
        for (String[] c : new String[][] { { "long_user", "a".repeat(128) }, { "ja_user", "あいうえおかきくけこ" } }) {
            mockMvc.perform(post("/account/register").with(csrf())
                    .param("username", c[0])
                    .param("password", c[1])
                    .param("confirmPassword", c[1]))
                    .andExpect(redirectedUrl("/login"));
            mockMvc.perform(formLogin("/login").user(c[0]).password(c[1]))
                    .andExpect(redirectedUrl("/todo/list"));
        }
    }

    @Test
    void 使われているユーザー名は登録できない() throws Exception {
        mockMvc.perform(post("/account/register").with(csrf())
                .param("username", "demo")
                .param("password", "password123")
                .param("confirmPassword", "password123"))
                .andExpect(view().name("account/registerForm"))
                .andExpect(model().attributeExists("resultMessages"));
    }
}
