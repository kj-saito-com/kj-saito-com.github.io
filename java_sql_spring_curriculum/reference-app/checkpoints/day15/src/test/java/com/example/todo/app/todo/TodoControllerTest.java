package com.example.todo.app.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.flash;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.model;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.view;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.servlet.MvcResult;

import com.example.todo.app.WebTestSupport;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoRepository;

/**
 * TodoController のテスト（Day15 の時点。まだログインはない）。
 * MockMvc で、ブラウザからのリクエストをまねて Controller を動かす。
 * Day16 でログインを作ったら、各リクエストに .with(demo()) を付けて「demo でログイン中」にする。
 */
class TodoControllerTest extends WebTestSupport {

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @BeforeEach
    void setUp() {
        jdbcTemplate.update("DELETE FROM todo");
    }

    @Test
    void 作成すると一覧に表示される() throws Exception {
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "牛乳を買う"))
                .andExpect(redirectedUrl("/todo/list"))
                .andExpect(flash().attributeExists("resultMessages"));

        List<Todo> todos = todosOnList();
        assertEquals(1, todos.size());
        assertEquals("牛乳を買う", todos.get(0).getTodoTitle());
    }

    @Test
    void タイトルが31文字だと作成できない() throws Exception {
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "a".repeat(31)))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeHasFieldErrorCode("todoForm", "todoTitle", "Size"));
    }

    @Test
    void 未完了が5件あると作成できない_B01() throws Exception {
        for (int i = 0; i < 5; i++) {
            mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "ToDo" + i));
        }
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "6件目"))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
        assertEquals(5, todosOnList().size());
    }

    @Test
    void 完了にできる_完了済みは完了にできない_B02() throws Exception {
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "ToDo"));
        String todoId = todosOnList().get(0).getTodoId();

        mockMvc.perform(post("/todo/finish").with(csrf()).param("todoId", todoId))
                .andExpect(redirectedUrl("/todo/list"));
        assertTrue(todoRepository.findById(todoId).orElseThrow().isFinished());

        mockMvc.perform(post("/todo/finish").with(csrf()).param("todoId", todoId))
                .andExpect(view().name("todo/list"))
                .andExpect(model().attributeExists("resultMessages"));
    }

    @Test
    void 削除できる() throws Exception {
        mockMvc.perform(post("/todo/create").with(csrf()).param("todoTitle", "ToDo"));
        String todoId = todosOnList().get(0).getTodoId();

        mockMvc.perform(post("/todo/delete").with(csrf()).param("todoId", todoId))
                .andExpect(redirectedUrl("/todo/list"));
        assertFalse(todoRepository.findById(todoId).isPresent());
    }

    @Test
    void 存在しないToDoを削除しようとすると404() throws Exception {
        mockMvc.perform(post("/todo/delete").with(csrf()).param("todoId", "no-such-id"))
                .andExpect(status().isNotFound());
    }

    @Test
    void CSRFトークンがないPOSTは受け付けない() throws Exception {
        mockMvc.perform(post("/todo/create").param("todoTitle", "ToDo"))
                .andExpect(status().isForbidden());
    }

    @SuppressWarnings("unchecked")
    private List<Todo> todosOnList() throws Exception {
        MvcResult result = mockMvc.perform(get("/todo/list"))
                .andExpect(status().isOk())
                .andReturn();
        return new ArrayList<>((Collection<Todo>) result.getModelAndView().getModel().get("todos"));
    }
}
