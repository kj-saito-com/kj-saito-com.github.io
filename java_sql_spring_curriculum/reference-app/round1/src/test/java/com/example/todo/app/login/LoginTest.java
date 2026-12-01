package com.example.todo.app.login;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.logout;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.forwardedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;

import com.example.todo.app.WebTestSupport;

class LoginTest extends WebTestSupport {

    @Test
    void ログイン画面はログインしなくても表示できる() throws Exception {
        mockMvc.perform(get("/login/loginForm"))
                .andExpect(status().isOk())
                .andExpect(forwardedUrl("/WEB-INF/views/login/loginForm.jsp"));
    }

    @Test
    void ログインしていないとログイン画面に移動する() throws Exception {
        mockMvc.perform(get("/todo/list"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrl("/login/loginForm"));
    }

    @Test
    void 初期データのdemoユーザーでログインできる() throws Exception {
        mockMvc.perform(formLogin("/login").user("demo").password("demo"))
                .andExpect(redirectedUrl("/"));
    }

    @Test
    void パスワードが違うとログインできない() throws Exception {
        mockMvc.perform(formLogin("/login").user("demo").password("wrong-password"))
                .andExpect(redirectedUrl("/login/loginForm?error=true"));
    }

    @Test
    void ログアウトするとトップに戻る() throws Exception {
        mockMvc.perform(logout("/logout"))
                .andExpect(redirectedUrl("/"));
    }
}
