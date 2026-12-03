package com.example.algo.day7;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 */
class OrderSorterTest {

    private static final LocalDate APR_1 = LocalDate.of(2026, 4, 1);
    private static final LocalDate APR_5 = LocalDate.of(2026, 4, 5);
    private static final LocalDate MAY_1 = LocalDate.of(2026, 5, 1);

    private final OrderSorter sorter = new OrderSorter();

    private static DeliveryOrder order(String orderNo, int amount, LocalDate shipDate) {
        return new DeliveryOrder(orderNo, amount, shipDate);
    }

    private static List<String> orderNos(List<DeliveryOrder> orders) {
        return orders.stream().map(DeliveryOrder::orderNo).toList();
    }

    @Test
    @DisplayName("金額：大きい順に並ぶ")
    void amountDesc() {
        List<DeliveryOrder> orders = List.of(
                order("A-001", 3_000, null), order("A-002", 12_000, null),
                order("A-003", 500, null), order("A-004", 8_000, null));
        assertEquals(List.of("A-002", "A-004", "A-001", "A-003"), orderNos(sorter.sortByAmountDesc(orders)));
    }

    @Test
    @DisplayName("金額：同じ金額の注文は、注文番号の小さい順に並ぶ")
    void amountTie() {
        List<DeliveryOrder> orders = List.of(
                order("A-004", 3_000, null), order("A-002", 3_000, null),
                order("A-003", 9_000, null), order("A-001", 3_000, null));
        assertEquals(List.of("A-003", "A-001", "A-002", "A-004"), orderNos(sorter.sortByAmountDesc(orders)));
    }

    @Test
    @DisplayName("発送予定日：早い順に並ぶ")
    void shipDate() {
        List<DeliveryOrder> orders = List.of(
                order("A-001", 100, MAY_1), order("A-002", 100, APR_1), order("A-003", 100, APR_5));
        assertEquals(List.of("A-002", "A-003", "A-001"), orderNos(sorter.sortByShipDate(orders)));
    }

    @Test
    @DisplayName("発送予定日：未定（null）の注文は、最後に並ぶ")
    void shipDateUndecidedLast() {
        List<DeliveryOrder> orders = List.of(
                order("A-001", 100, null), order("A-002", 100, MAY_1), order("A-003", 100, APR_1));
        assertEquals(List.of("A-003", "A-002", "A-001"), orderNos(sorter.sortByShipDate(orders)));
    }

    @Test
    @DisplayName("発送予定日：同じ日どうし、未定どうしは、注文番号の小さい順に並ぶ")
    void shipDateTie() {
        List<DeliveryOrder> orders = List.of(
                order("A-006", 100, null), order("A-005", 100, APR_5), order("A-002", 100, null),
                order("A-003", 100, APR_5), order("A-004", 100, APR_1), order("A-001", 100, null));
        assertEquals(List.of("A-004", "A-003", "A-005", "A-001", "A-002", "A-006"),
                orderNos(sorter.sortByShipDate(orders)));
    }

    @Test
    @DisplayName("渡したリストは、書き換えられない")
    void keepsOriginal() {
        List<DeliveryOrder> orders = new ArrayList<>(List.of(
                order("A-003", 100, null), order("A-001", 500, MAY_1), order("A-002", 300, APR_1)));
        List<DeliveryOrder> before = List.copyOf(orders);
        sorter.sortByAmountDesc(orders);
        assertEquals(before, orders, "sortByAmountDesc が、渡したリストを書き換えています");
        sorter.sortByShipDate(orders);
        assertEquals(before, orders, "sortByShipDate が、渡したリストを書き換えています");
    }

    @Test
    @DisplayName("0件のリストなら、0件のリストが返る")
    void empty() {
        assertEquals(List.of(), sorter.sortByAmountDesc(List.of()));
        assertEquals(List.of(), sorter.sortByShipDate(List.of()));
    }
}
