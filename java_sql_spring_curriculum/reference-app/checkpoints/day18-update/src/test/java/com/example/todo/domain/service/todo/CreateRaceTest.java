package com.example.todo.domain.service.todo;

import static org.junit.jupiter.api.Assertions.*;

import java.sql.Connection;
import java.time.Duration;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import javax.sql.DataSource;

import org.junit.jupiter.api.Test;
import org.springframework.aop.support.AopUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.transaction.annotation.AnnotationTransactionAttributeSource;
import org.terasoluna.gfw.common.exception.BusinessException;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.domain.model.Todo;

// テスト自体はトランザクションで囲まない。各スレッドから確定済みの4件が見えるようにする。
class CreateRaceTest extends RaceFixture {
    @Test
    void 作成と作成が重なっても5件まで_B01() throws Exception {
        race(this::create);
    }
}

@SpringJUnitConfig(ApplicationContextConfig.class)
abstract class RaceFixture {
    @Autowired DataSource source;
    @Autowired TodoService service;
    @Autowired PlatformTransactionManager manager;
    final String user = "race_" + UUID.randomUUID();
    final String finishedId = UUID.randomUUID().toString();

    void create() {
        Todo todo = new Todo();
        todo.setUsername(user);
        todo.setTodoTitle("同時作成");
        service.create(todo);
    }

    void race(Runnable second) throws Exception {
        var db = new JdbcTemplate(source);
        var tx = new TransactionTemplate(manager);
        tx.executeWithoutResult(status -> {
            db.update("INSERT INTO account (username, password, first_name, last_name) VALUES (?, 'dummy', 'Test', 'Race')", user);
            for (int i = 0; i < 5; i++) {
                db.update("""
                        INSERT INTO todo (todo_id, username, todo_title, finished, created_at)
                        VALUES (?, ?, '準備', ?, CURRENT_TIMESTAMP)
                        """, i == 4 ? finishedId : UUID.randomUUID().toString(), user, i == 4);
            }
        });
        var pool = Executors.newFixedThreadPool(2);
        try {
            // 別接続で先にロックし、両方の処理が同じ行を待ってから解放する。
            try (Connection gate = source.getConnection()) {
                gate.setAutoCommit(false);
                try (var lock = gate.prepareStatement(
                        "SELECT pg_backend_pid() FROM account WHERE username = ? FOR UPDATE")) {
                    lock.setString(1, user);
                    int pid;
                    try (var row = lock.executeQuery()) {
                        assertTrue(row.next());
                        pid = row.getInt(1);
                    }
                    var first = pool.submit(attempt(this::create));
                    var other = pool.submit(attempt(second));
                    try {
                        waitForBoth(db, pid);
                    } finally {
                        gate.rollback();
                    }
                    assertNotEquals(first.get(10, TimeUnit.SECONDS), other.get(10, TimeUnit.SECONDS),
                            "成功1件、上限エラー1件のはずです");
                } finally {
                    gate.rollback();
                }
            }
            assertEquals(5, db.queryForObject("SELECT count(*) FROM todo WHERE username=? AND NOT finished",
                    Integer.class, user));
            // タイミング次第で偶然5件になる場合にも、メソッドを囲むトランザクションの宣言を確認する。
            var type = AopUtils.getTargetClass(service);
            for (var method : type.getMethods()) {
                if (method.getName().equals("create") || method.getName().equals("unfinish")) {
                    assertNotNull(new AnnotationTransactionAttributeSource().getTransactionAttribute(method, type),
                            method.getName() + " の @Transactional を確認してください");
                }
            }
        } finally {
            pool.shutdownNow();
            assertTrue(pool.awaitTermination(15, TimeUnit.SECONDS), "処理が終了しません");
            tx.executeWithoutResult(status -> {
                db.update("DELETE FROM todo WHERE username=?", user);
                db.update("DELETE FROM account WHERE username=?", user);
            });
        }
    }

    private Callable<Boolean> attempt(Runnable action) {
        return () -> {
            try {
                action.run();
                return true;
            } catch (BusinessException e) {
                assertEquals("e.td.todo.8001", e.getResultMessages().getList().get(0).getCode());
                return false;
            }
        };
    }

    private void waitForBoth(JdbcTemplate db, int pid) throws InterruptedException {
        // 待ち行列の2人目は1人目の後ろに並ぶこともある。外部キーの検査による INSERT 待ちは数えない。
        String sql = """
                WITH RECURSIVE chain(pid) AS (
                    SELECT CAST(? AS integer)
                    UNION
                    SELECT a.pid FROM pg_stat_activity a JOIN chain c ON c.pid = ANY(pg_blocking_pids(a.pid))
                )
                SELECT count(*) FROM chain JOIN pg_stat_activity USING(pid)
                WHERE state = 'active' AND wait_event_type = 'Lock' AND query ~* 'for[[:space:]]+update'
                """;
        long start = System.nanoTime();
        while (System.nanoTime() - start < Duration.ofSeconds(8).toNanos()) {
            if (db.queryForObject(sql, Integer.class, pid) == 2) {
                return;
            }
            Thread.sleep(40);
        }
        fail("2件の行ロック待ちを確認できません。件数を数える前の SELECT FOR UPDATE を確認してください。");
    }
}
