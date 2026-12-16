package com.example.todo.app.todo;

import static com.example.todo.domain.repository.TestData.account;
import static com.example.todo.domain.repository.TestData.todo;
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
import com.example.todo.domain.service.userdetails.AccountUserDetails;

class TodoControllerTest extends WebTestSupport {

    @Autowired
    AccountRepository accountRepository;

    @Autowired
    TodoRepository todoRepository;

    Account me;

    @BeforeEach
    void setUp() {
        me = account(accountRepository, "web_me");
        account(accountRepository, "web_other");
    }

    /** 指定したアカウントでログインしている状態にする。 */
    RequestPostProcessor loginAs(Account account) {
        return user(new AccountUserDetails(account));
    }

    @Test
    void 作成すると一覧に表示される() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf())
                .param("todoTitle", "牛乳を買う").param("todoDescription", "2本"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me)))
                .andExpect(status().isOk())
                .andExpect(view().name("todo/list"))
                .andReturn();
        Page<?> page = (Page<?>) result.getModelAndView().getModel().get("page");
        assertEquals(1, page.getTotalElements());
        Todo todo = (Todo) page.getContent().get(0);
        assertEquals("牛乳を買う", todo.getTodoTitle());
        assertEquals("web_me", todo.getUsername());
    }

    @Test
    void タイトルが空なら作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "todoTitle", "NotNull"));
    }

    @Test
    void 未完了が5件あると作成できない_B01() throws Exception {
        for (int i = 0; i < 5; i++) {
            todo(todoRepository, "web_me", "ToDo" + i, false, LocalDateTime.now());
        }
        mockMvc.perform(post("/todo/create").with(loginAs(me)).with(csrf()).param("todoTitle", "6件目"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 更新できる_古いバージョンでは更新できない_B05() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "変更前", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", todo.getTodoId()))
                .andExpect(view().name("todo/updateForm"));

        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "変更後").param("version", "1"))
                .andExpect(redirectedUrl("/todo/list"));
        assertEquals("変更後", todoRepository.findById(todo.getTodoId()).orElseThrow().getTodoTitle());

        // 同じ画面（version=1）からもう一度送ると、楽観ロックでエラーになる
        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", todo.getTodoId()).param("todoTitle", "古い画面から").param("version", "1"))
                .andExpect(view().name("todo/updateForm"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 完了と未完了に戻すができる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/finish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());

        mockMvc.perform(post("/todo/unfinish").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).orElseThrow().isFinished());
    }

    @Test
    void 削除できる() throws Exception {
        Todo todo = todo(todoRepository, "web_me", "ToDo", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", todo.getTodoId()))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
    }

    @Test
    void 他人のToDoは表示も削除もできない_B03() throws Exception {
        Todo others = todo(todoRepository, "web_other", "他人のToDo", false, LocalDateTime.now());

        mockMvc.perform(get("/todo/updateForm").with(loginAs(me)).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
        mockMvc.perform(post("/todo/delete").with(loginAs(me)).with(csrf()).param("todoId", others.getTodoId()))
                .andExpect(status().isNotFound());
        assertTrue(todoRepository.findById(others.getTodoId()).isPresent());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        mockMvc.perform(post("/todo/create").with(loginAs(me)).param("todoTitle", "ToDo"))
                .andExpect(status().isForbidden());
    }

    @Test
    void 他人のToDoは更新できない_B03() throws Exception {
        Todo other = todo(todoRepository, "web_other", "変更前", false, LocalDateTime.now());

        mockMvc.perform(post("/todo/update").with(loginAs(me)).with(csrf())
                .param("todoId", other.getTodoId()).param("todoTitle", "変更後").param("version", "1"))
                .andExpect(status().isNotFound());
        assertEquals("変更前", todoRepository.findById(other.getTodoId()).orElseThrow().getTodoTitle());
    }

    @Test
    void 開始日が終了日より後なら検索しない_B09() throws Exception {
        mockMvc.perform(get("/todo/list").with(loginAs(me))
                .param("createdFrom", "2026-04-02").param("createdTo", "2026-04-01"))
                .andExpect(model().attributeHasFieldErrorCode("todoSearchForm", "createdTo", "e.td.todo.8005"))
                .andExpect(model().attributeDoesNotExist("page"));
    }

    @Test
    void 不正な日付なら変換エラーで検索しない() throws Exception {
        mockMvc.perform(get("/todo/list").with(loginAs(me)).param("createdFrom", "2026-02-30"))
                .andExpect(model().attributeHasFieldErrors("todoSearchForm", "createdFrom"))
                .andExpect(model().attributeDoesNotExist("page"));
    }

    @Test
    void 作成日の両端を含めて自分の分だけを検索できる_B09() throws Exception {
        LocalDateTime start = LocalDateTime.of(2026, 4, 1, 0, 0);
        todo(todoRepository, "web_me", "前日", false, start.minusSeconds(1));
        todo(todoRepository, "web_me", "当日朝", false, start);
        todo(todoRepository, "web_me", "当日夜", true, start.plusDays(1).minusSeconds(1));
        todo(todoRepository, "web_me", "翌日", false, start.plusDays(1));
        todo(todoRepository, "web_other", "他人", false, start);

        assertEquals(2, search("2026-04-01", "2026-04-01").getTotalElements());
        assertEquals(3, search("2026-04-01", "").getTotalElements());
        assertEquals(3, search("", "2026-04-01").getTotalElements());
        assertEquals(4, search("", "").getTotalElements());
    }

    private Page<?> search(String from, String to) throws Exception {
        MvcResult result = mockMvc.perform(get("/todo/list").with(loginAs(me))
                .param("createdFrom", from).param("createdTo", to))
                .andExpect(model().hasNoErrors()).andReturn();
        return (Page<?>) result.getModelAndView().getModel().get("page");
    }
}
