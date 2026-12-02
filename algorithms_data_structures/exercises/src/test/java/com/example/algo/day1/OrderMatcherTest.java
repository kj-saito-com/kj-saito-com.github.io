package com.example.algo.day1;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 * 右クリック →「実行」→「JUnit テスト」で実行し、すべて緑になれば完成。
 */
class OrderMatcherTest {

    private final OrderMatcher matcher = new OrderMatcher();

    @Test
    @DisplayName("有効な会員の注文は返さず、それ以外の注文を元の順番で返す")
    void returnsOrdersOfInactiveMembersInOriginalOrder() {
        List<Order> orders = List.of(
                new Order("O-1", "M-1"),
                new Order("O-2", "M-9"),
                new Order("O-3", "M-2"),
                new Order("O-4", "M-8"),
                new Order("O-5", "M-9"));
        List<String> active = List.of("M-1", "M-2", "M-3");

        assertEquals(List.of(
                new Order("O-2", "M-9"),
                new Order("O-4", "M-8"),
                new Order("O-5", "M-9")), matcher.find(orders, active));
    }

    @Test
    @DisplayName("注文が0件なら、0件を返す")
    void noOrders() {
        assertEquals(List.of(), matcher.find(List.of(), List.of("M-1")));
    }

    @Test
    @DisplayName("有効な会員が0人なら、すべての注文を返す")
    void noActiveMembers() {
        List<Order> orders = List.of(new Order("O-1", "M-1"), new Order("O-2", "M-2"));
        assertEquals(orders, matcher.find(orders, List.of()));
    }

    @Test
    @DisplayName("引数のリストを変更しない")
    void doesNotModifyArguments() {
        List<Order> orders = new ArrayList<>(List.of(new Order("O-1", "M-1"), new Order("O-2", "M-2")));
        List<String> active = new ArrayList<>(List.of("M-1", "M-1"));
        matcher.find(orders, active);
        assertEquals(List.of(new Order("O-1", "M-1"), new Order("O-2", "M-2")), orders);
        assertEquals(List.of("M-1", "M-1"), active);
    }

    @Test
    @DisplayName("2,000件のデータで、findSlow と同じ結果になる")
    void sameAsSlowVersion() {
        List<Order> orders = SampleData.orders(2_000);
        List<String> active = SampleData.activeMemberIds(2_000);
        assertEquals(matcher.findSlow(orders, active), matcher.find(orders, active));
    }

    @Test
    @DisplayName("注文10万件・会員10万件でも1秒以内に終わる")
    void fastEnough() {
        List<Order> orders = SampleData.orders(100_000);
        List<String> active = SampleData.activeMemberIds(100_000);
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> matcher.find(orders, active),
                "1秒以内に終わりませんでした。ループの中で、毎回リストの先頭から探していないか見直してください");
    }
}
