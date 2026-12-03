package com.example.objmem.day3;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト：Order（このファイルは変更しない）。
 */
class OrderTest {

    private final OrderItem note = new OrderItem("ノート", 2);
    private final OrderItem pen = new OrderItem("ペン", 1);
    private final OrderItem eraser = new OrderItem("消しゴム", 1);

    private Order newOrder() {
        return new Order("A001", new ArrayList<>(List.of(note, pen)));
    }

    @Test
    @DisplayName("明細を、渡した順番で返す")
    void returnsItems() {
        assertEquals(List.of(note, pen), newOrder().getItems());
    }

    @Test
    @DisplayName("getItems で受け取ったリストは変更できず、注文の明細も変わらない")
    void returnedListCannotBeChanged() {
        Order order = newOrder();
        assertThrows(UnsupportedOperationException.class, () -> order.getItems().add(eraser),
                "getItems で受け取ったリストに、明細を足せてしまいました");
        assertThrows(UnsupportedOperationException.class, () -> order.getItems().remove(0),
                "getItems で受け取ったリストから、明細を取り除けてしまいました");
        assertThrows(UnsupportedOperationException.class, () -> order.getItems().set(0, eraser),
                "getItems で受け取ったリストの明細を、別の明細に入れ替えられてしまいました");
        assertEquals(List.of(note, pen), order.getItems());
    }

    @Test
    @DisplayName("注文を作ったあとで、渡したリストを変えても、注文の明細は変わらない")
    void constructorCopiesList() {
        List<OrderItem> items = new ArrayList<>(List.of(note, pen));
        Order order = new Order("A001", items);
        items.add(eraser);
        assertEquals(List.of(note, pen), order.getItems(),
                "渡した側がリストに足したら、注文の明細も増えました。受け取ったリストを、そのまま持たないでください");
    }

    @Test
    @DisplayName("addItem で明細が増える。前に受け取ったリストは、受け取ったときのまま")
    void addItemDoesNotChangeReturnedList() {
        Order order = newOrder();
        List<OrderItem> before = order.getItems();
        order.addItem(eraser);
        assertEquals(List.of(note, pen, eraser), order.getItems());
        assertEquals(List.of(note, pen), before,
                "addItem をしたら、前に受け取ったリストも変わりました。getItems では、別のリストに入れて返してください");
    }

    @Test
    @DisplayName("変更できないリストを渡して作った注文にも、addItem で明細を足せる")
    void addItemWorksWithUnmodifiableArgument() {
        Order order = new Order("A001", List.of(note, pen));
        assertDoesNotThrow(() -> order.addItem(eraser),
                "addItem で例外が起きました。注文の中では、足し引きできるリスト（ArrayList）に入れて持ってください");
        assertEquals(List.of(note, pen, eraser), order.getItems());
    }
}
