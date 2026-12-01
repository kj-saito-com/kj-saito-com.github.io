package com.example.todo.domain.repository.todo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.PageRequest;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.annotation.Transactional;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Account;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;

/**
 * TodoRepository のテスト。実際の PostgreSQL（todo データベース）に接続して SQL を確認する。
 * テストごとにトランザクションをロールバックするので、データベースの中身は変わらない。
 */
@SpringJUnitConfig(ApplicationContextConfig.class)
@Transactional
class TodoRepositoryTest {

    @Autowired
    TodoRepository todoRepository;

    @Autowired
    AccountRepository accountRepository;

    Long accountId;

    Long otherAccountId;

    @BeforeEach
    void setUp() {
        accountId = createAccount("repo-test-user");
        otherAccountId = createAccount("repo-test-other");
    }

    @Test
    void createしたToDoをfindByIdで取得できる() {
        Todo todo = newTodo(accountId, "牛乳を買う", false);
        todoRepository.create(todo);

        assertNotNull(todo.getTodoId(), "採番したIDが設定される");
        Optional<Todo> found = todoRepository.findById(todo.getTodoId());
        assertTrue(found.isPresent());
        assertEquals("牛乳を買う", found.get().getTitle());
        assertEquals(accountId, found.get().getAccountId());
        assertEquals(1, found.get().getVersion());
    }

    @Test
    void 存在しないIDならfindByIdは空を返す() {
        assertFalse(todoRepository.findById(-1L).isPresent());
    }

    @Test
    void 検索条件で自分のToDoだけを絞り込める() {
        todoRepository.create(newTodo(accountId, "牛乳を買う", false));
        todoRepository.create(newTodo(accountId, "報告書を書く", true));
        todoRepository.create(newTodo(accountId, "100%の確認", false));
        todoRepository.create(newTodo(otherAccountId, "牛乳を買う（他人）", false));

        TodoCriteria criteria = new TodoCriteria();
        criteria.setAccountId(accountId);
        assertEquals(3, todoRepository.countByCriteria(criteria));

        criteria.setTitle("牛乳");
        assertEquals(1, todoRepository.countByCriteria(criteria));

        // % や _ は LIKE の特殊文字だが、エスケープしているので文字として検索できる
        criteria.setTitle("%");
        assertEquals(1, todoRepository.countByCriteria(criteria));

        criteria.setTitle(null);
        criteria.setCompleted(true);
        List<Todo> completed = todoRepository.findPageByCriteria(criteria, PageRequest.of(0, 10));
        assertEquals(1, completed.size());
        assertEquals("報告書を書く", completed.get(0).getTitle());
    }

    @Test
    void ページ単位で新しい順に取得できる() {
        for (int i = 1; i <= 12; i++) {
            Todo todo = newTodo(accountId, "ToDo" + i, false);
            todo.setCreatedAt(LocalDateTime.of(2026, 1, 1, 0, 0).plusMinutes(i));
            todoRepository.create(todo);
        }
        TodoCriteria criteria = new TodoCriteria();
        criteria.setAccountId(accountId);

        List<Todo> page1 = todoRepository.findPageByCriteria(criteria, PageRequest.of(0, 10));
        List<Todo> page2 = todoRepository.findPageByCriteria(criteria, PageRequest.of(1, 10));

        assertEquals(10, page1.size());
        assertEquals("ToDo12", page1.get(0).getTitle());
        assertEquals(2, page2.size());
        assertEquals("ToDo1", page2.get(1).getTitle());
    }

    @Test
    void 未完了の件数を数えられる() {
        todoRepository.create(newTodo(accountId, "a", false));
        todoRepository.create(newTodo(accountId, "b", false));
        todoRepository.create(newTodo(accountId, "c", true));

        assertEquals(2, todoRepository.countByAccountIdAndCompleted(accountId, false));
        assertEquals(1, todoRepository.countByAccountIdAndCompleted(accountId, true));
    }

    @Test
    void バージョンが一致すれば更新でき_バージョンが1増える() {
        Todo todo = newTodo(accountId, "変更前", false);
        todoRepository.create(todo);

        todo.setTitle("変更後");
        assertTrue(todoRepository.update(todo));

        Todo found = todoRepository.findById(todo.getTodoId()).orElseThrow();
        assertEquals("変更後", found.getTitle());
        assertEquals(2, found.getVersion());
    }

    @Test
    void バージョンが古ければ更新されない_楽観ロック() {
        Todo todo = newTodo(accountId, "変更前", false);
        todoRepository.create(todo);
        Todo first = todoRepository.findById(todo.getTodoId()).orElseThrow();
        Todo second = todoRepository.findById(todo.getTodoId()).orElseThrow();

        first.setTitle("先に更新");
        assertTrue(todoRepository.update(first));

        second.setTitle("あとから更新");
        assertFalse(todoRepository.update(second), "先に更新されたのでバージョンが合わない");
        assertEquals("先に更新", todoRepository.findById(todo.getTodoId()).orElseThrow().getTitle());
    }

    @Test
    void 削除できる() {
        Todo todo = newTodo(accountId, "消す", false);
        todoRepository.create(todo);

        todoRepository.delete(todo.getTodoId());

        assertFalse(todoRepository.findById(todo.getTodoId()).isPresent());
    }

    private Long createAccount(String username) {
        Account account = new Account();
        account.setUsername(username);
        account.setPassword("{pbkdf2}dummy");
        account.setEnabled(true);
        account.setCreatedAt(LocalDateTime.now());
        account.setUpdatedAt(LocalDateTime.now());
        accountRepository.create(account);
        return account.getAccountId();
    }

    private Todo newTodo(Long accountId, String title, boolean completed) {
        LocalDateTime now = LocalDateTime.now();
        Todo todo = new Todo();
        todo.setAccountId(accountId);
        todo.setTitle(title);
        todo.setCompleted(completed);
        todo.setCompletedAt(completed ? now : null);
        todo.setCreatedAt(now);
        todo.setUpdatedAt(now);
        todo.setVersion(1); // create は version=1 で登録する
        return todo;
    }
}
