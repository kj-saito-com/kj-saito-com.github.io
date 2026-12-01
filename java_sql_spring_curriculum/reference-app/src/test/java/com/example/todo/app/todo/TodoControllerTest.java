package com.example.todo.app.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.flash;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.time.LocalDateTime;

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
import com.example.todo.domain.repository.todo.TodoRepository;
import com.example.todo.domain.service.userdetails.TodoUserDetails;

class TodoControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    @Autowired
    TodoRepository todoRepository;

    Account me;

    Account other;

    @BeforeEach
    void setUp() {
        me = createAccount("web_test_me");
        other = createAccount("web_test_other");
    }

    /** 指定したアカウントでログインしている状態にする。 */
    RequestPostProcessor loginAs(Account account) {
        return user(new TodoUserDetails(account));
    }

    @Test
    void 作成すると一覧に表示される() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("title", "牛乳を買う").param("description", "2本"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me)))
                .andExpect(status().isOk())
                .andExpect(view().name("todo/list"))
                .andReturn();
        Page<?> page = (Page<?>) result.getModelAndView().getModel().get("page");
        assertEquals(1, page.getTotalElements());
        assertEquals("牛乳を買う", ((Todo) page.getContent().get(0)).getTitle());
    }

    @Test
    void タイトルが空なら作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()).param("title", "  "))
                .andExpect(view().name("todo/form"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "title", "NotBlank"));
    }

    @Test
    void 未完了が5件あると作成できない() throws Exception {
        for (int i = 0; i < 5; i++) {
            createTodo(me, "ToDo" + i, false);
        }
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()).param("title", "6件目"))
                .andExpect(view().name("todo/form"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 更新できる_古いバージョンでは更新できない() throws Exception {
        Todo todo = createTodo(me, "変更前", false);
        String url = "/todo/" + todo.getTodoId() + "/update";

        mockMvc.perform(get(url).with(loginAs(me)))
                .andExpect(view().name("todo/form"))
                .andExpect(model().attribute("todoId", todo.getTodoId()));

        mockMvc.perform(post(url).with(loginAs(me)).with(csrf())
                .param("title", "変更後").param("version", "1"))
                .andExpect(redirectedUrl("/todo/list"));
        assertEquals("変更後", todoRepository.findById(todo.getTodoId()).orElseThrow().getTitle());

        // 同じ画面（version=1）からもう一度送ると、楽観ロックでエラーになる
        mockMvc.perform(post(url).with(loginAs(me)).with(csrf())
                .param("title", "古い画面からの更新").param("version", "1"))
                .andExpect(view().name("todo/form"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 完了と未完了に戻すができる() throws Exception {
        Todo todo = createTodo(me, "ToDo", false);

        mockMvc.perform(post("/todo/" + todo.getTodoId() + "/complete").with(loginAs(me)).with(csrf()))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todo.getTodoId()).orElseThrow().isCompleted());

        mockMvc.perform(post("/todo/" + todo.getTodoId() + "/reopen").with(loginAs(me)).with(csrf()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).orElseThrow().isCompleted());
    }

    @Test
    void 削除できる() throws Exception {
        Todo todo = createTodo(me, "ToDo", false);

        mockMvc.perform(post("/todo/" + todo.getTodoId() + "/delete").with(loginAs(me)).with(csrf()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
    }

    @Test
    void 他人のToDoは表示も削除もできない() throws Exception {
        Todo othersTodo = createTodo(other, "他人のToDo", false);

        mockMvc.perform(get("/todo/" + othersTodo.getTodoId() + "/update").with(loginAs(me)))
                .andExpect(status().isNotFound());
        mockMvc.perform(post("/todo/" + othersTodo.getTodoId() + "/delete").with(loginAs(me)).with(csrf()))
                .andExpect(status().isNotFound());
        assertTrue(todoRepository.findById(othersTodo.getTodoId()).isPresent());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).param("title", "ToDo"))
                .andExpect(status().isForbidden());
    }

    private Account createAccount(String username) {
        Account account = new Account();
        account.setUsername(username);
        account.setPassword("{pbkdf2}dummy");
        account.setEnabled(true);
        account.setCreatedAt(LocalDateTime.now());
        account.setUpdatedAt(LocalDateTime.now());
        accountRepository.create(account);
        return account;
    }

    private Todo createTodo(Account owner, String title, boolean completed) {
        Todo todo = new Todo();
        todo.setAccountId(owner.getAccountId());
        todo.setTitle(title);
        todo.setCompleted(completed);
        todo.setCreatedAt(LocalDateTime.now());
        todo.setUpdatedAt(LocalDateTime.now());
        todoRepository.create(todo);
        return todo;
    }
}
