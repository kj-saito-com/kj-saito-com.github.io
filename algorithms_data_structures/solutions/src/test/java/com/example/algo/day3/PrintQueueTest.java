package com.example.algo.day3;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 */
class PrintQueueTest {

    @Test
    @DisplayName("受け付けた順に取り出す")
    void firstInFirstOut() {
        PrintQueue queue = new PrintQueue();
        queue.submit("A");
        queue.submit("B");
        queue.submit("C");
        assertEquals("A", queue.next());
        assertEquals("B", queue.next());
        assertEquals("C", queue.next());
    }

    @Test
    @DisplayName("空なら null を返す")
    void emptyReturnsNull() {
        PrintQueue queue = new PrintQueue();
        assertNull(queue.next());
        queue.submit("A");
        queue.next();
        assertNull(queue.next());
    }

    @Test
    @DisplayName("取り出しながら受け付けても、受け付けた順に取り出す")
    void interleaved() {
        PrintQueue queue = new PrintQueue();
        queue.submit("A");
        queue.submit("B");
        assertEquals("A", queue.next());
        queue.submit("C");
        assertEquals("B", queue.next());
        assertEquals("C", queue.next());
        assertNull(queue.next());
    }

    @Test
    @DisplayName("size は並んでいる数を返す")
    void size() {
        PrintQueue queue = new PrintQueue();
        assertEquals(0, queue.size());
        queue.submit("A");
        queue.submit("B");
        assertEquals(2, queue.size());
        queue.next();
        assertEquals(1, queue.size());
    }

    @Test
    @DisplayName("50万件を受け付けてから全部取り出しても、1秒以内に終わる")
    void fastEnough() {
        PrintQueue queue = new PrintQueue();
        for (int i = 0; i < 500_000; i++) {
            queue.submit("job-" + i);
        }
        int[] taken = {0};
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> {
            while (queue.next() != null) {
                taken[0]++;
            }
        }, "1秒以内に終わりませんでした。先頭から取り出すたびに、残りの要素がずれていないか見直してください");
        assertEquals(500_000, taken[0], "受け付けた50万件を、すべて取り出せていません");
    }

    @Test
    @DisplayName("null の依頼は受け付けない（NullPointerException）")
    void rejectsNull() {
        PrintQueue queue = new PrintQueue();
        assertThrows(NullPointerException.class, () -> queue.submit(null));
        assertEquals(0, queue.size());
    }
}
