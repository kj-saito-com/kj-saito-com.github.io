package com.example.algo.day2;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3のテスト（このファイルは変更しない）。
 */
class OrderCleanerTest {

    private final OrderCleaner cleaner = new OrderCleaner();

    private static OrderRow ok(String id) {
        return new OrderRow(id, false);
    }

    private static OrderRow cancelled(String id) {
        return new OrderRow(id, true);
    }

    @Test
    @DisplayName("キャンセルされた注文を取り除き、残りの順番は変えない")
    void removesCancelled() {
        List<OrderRow> rows = new ArrayList<>(List.of(ok("A"), cancelled("X"), ok("B"), cancelled("Y"), ok("C")));
        cleaner.removeCancelled(rows);
        assertEquals(List.of(ok("A"), ok("B"), ok("C")), rows);
    }

    @Test
    @DisplayName("キャンセルされた注文が続いていても、すべて取り除く")
    void consecutiveCancelled() {
        List<OrderRow> rows = new ArrayList<>(List.of(ok("A"), cancelled("X"), cancelled("Y"), ok("B")));
        cleaner.removeCancelled(rows);
        assertEquals(List.of(ok("A"), ok("B")), rows);
    }

    @Test
    @DisplayName("すべてキャンセルなら、空になる")
    void allCancelled() {
        List<OrderRow> rows = new ArrayList<>(List.of(cancelled("X"), cancelled("Y"), cancelled("Z")));
        cleaner.removeCancelled(rows);
        assertEquals(List.of(), rows);
    }

    @Test
    @DisplayName("キャンセルがなければ、何も変えない")
    void noneCancelled() {
        List<OrderRow> rows = new ArrayList<>(List.of(ok("A"), ok("B")));
        cleaner.removeCancelled(rows);
        assertEquals(List.of(ok("A"), ok("B")), rows);
    }

    @Test
    @DisplayName("LinkedList で渡されても、同じように取り除く")
    void worksWithLinkedList() {
        List<OrderRow> rows = new LinkedList<>(List.of(ok("A"), cancelled("X"), ok("B")));
        cleaner.removeCancelled(rows);
        assertEquals(List.of(ok("A"), ok("B")), rows);
    }

    @Test
    @DisplayName("20万行（半分がキャンセル）の ArrayList でも1秒以内に終わる")
    void fastEnough() {
        List<OrderRow> rows = new ArrayList<>();
        for (int i = 0; i < 200_000; i++) {
            rows.add(i % 2 == 0 ? ok("O-" + i) : cancelled("O-" + i));
        }
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> cleaner.removeCancelled(rows),
                "1秒以内に終わりませんでした。1件取り除くたびに、後ろの要素が何件ずれるか考えてください");
        assertEquals(100_000, rows.size());
    }
}
