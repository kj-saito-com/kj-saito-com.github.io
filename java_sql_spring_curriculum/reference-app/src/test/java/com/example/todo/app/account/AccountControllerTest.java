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
    void パスワードが72バイトを超えるとエラーになる() throws Exception {
        // 日本語は UTF-8 で1文字3バイトなので、25文字で75バイトになる
        String password = "あ".repeat(25);
        mockMvc.perform(post("/account/register").with(csrf())
                .param("username", "new_user")
                .param("password", password)
                .param("confirmPassword", password))
                .andExpect(view().name("account/registerForm"))
                .andExpect(model().attributeHasFieldErrorCode("accountForm", "password", "ByteMax"));

        // 英数字73文字も同じ
        String ascii = "a".repeat(73);
        mockMvc.perform(post("/account/register").with(csrf())
                .param("username", "new_user")
                .param("password", ascii)
                .param("confirmPassword", ascii))
                .andExpect(model().attributeHasFieldErrorCode("accountForm", "password", "ByteMax"));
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
