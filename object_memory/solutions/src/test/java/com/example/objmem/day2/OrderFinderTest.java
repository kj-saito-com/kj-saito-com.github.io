package com.example.objmem.day2;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class OrderFinderTest {

    private final OrderFinder finder = new OrderFinder();

    private final Order a001 = new Order(id(1), List.of(new OrderItem("ノート", 2)));
    private final Order a002 = new Order(id(2), List.of(new OrderItem("ペン", 1)));
    private final List<Order> orders = List.of(a001, a002);

    /** 注文番号を作る。番号の文字列も、呼ぶたびに別の実体になる */
    private static OrderId id(int number) {
        return new OrderId("A00" + number);
    }

    @Test
    @DisplayName("一覧から取り出した番号で探すと、見つかる")
    void findsBySameInstance() {
        assertSame(a002, finder.findById(orders, a002.getOrderId()));
    }

    @Test
    @DisplayName("中身が同じなら、別に作った番号で探しても見つかる")
    void findsByAnotherInstance() {
        assertSame(a002, finder.findById(orders, id(2)),
                "A002 の注文が見つかりません。番号を何で比べているか、OrderId の equals が何を比べるかを確かめてください");
    }

    @Test
    @DisplayName("一覧にない番号なら、null を返す")
    void returnsNullWhenNotFound() {
        assertNull(finder.findById(orders, id(9)));
        assertNull(finder.findById(List.of(), id(1)));
    }

    @Test
    @DisplayName("OrderId は record で、中身が同じなら equals で同じになる")
    void orderIdComparesValue() {
        assertTrue(OrderId.class.isRecord(), "OrderId を record に書き換えてください");
        assertEquals(id(1), id(1), "中身が同じ OrderId が、equals で同じになりません");
        assertEquals(id(1).hashCode(), id(1).hashCode(), "equals で同じなら、hashCode も同じ値にします");
        assertNotEquals(id(1), id(2), "中身が違う OrderId が、equals で同じになっています");
    }
}
