package com.example.objmem.day2;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。演習1を終えてから実行する。
 */
class OrderTest {

    private static final List<OrderItem> ONE_PEN = List.of(new OrderItem("ペン", 1));
    private static final List<OrderItem> THREE_PENS = List.of(new OrderItem("ペン", 3));

    /** 注文番号を作る。番号の文字列も、呼ぶたびに別の実体になる */
    private static OrderId id(int number) {
        return new OrderId("A00" + number);
    }

    @Test
    @DisplayName("番号が同じなら、明細が違っても同じ注文")
    void sameIdIsSameOrder() {
        Order saved = new Order(id(2), ONE_PEN);
        // 数量を変え、明細の行も1つ足した
        Order edited = new Order(id(2), List.of(new OrderItem("ペン", 3), new OrderItem("ノート", 1)));
        assertEquals(saved, edited, "番号が同じ注文が、別の注文と判定されました（演習1がまだなら、先に演習1を終えてください）");
        assertEquals(saved.hashCode(), edited.hashCode(),
                "equals で同じなら、hashCode も同じ値にします。equals で比べるフィールドだけから計算してください");
    }

    @Test
    @DisplayName("番号が違えば、明細が同じでも別の注文")
    void differentIdIsDifferentOrder() {
        assertNotEquals(new Order(id(1), ONE_PEN), new Order(id(2), ONE_PEN));
    }

    @Test
    @DisplayName("番号がまだない注文は、自分自身とだけ同じ")
    void newOrderIsSameOnlyAsItself() {
        Order first = new Order(null, ONE_PEN);
        Order second = new Order(null, ONE_PEN);
        assertTrue(first.equals(first), "自分自身とは、番号がなくても同じにしてください");
        assertNotEquals(first, second, "番号がない注文どうしが、同じ注文と判定されました");
        assertDoesNotThrow(() -> first.hashCode(),
                "番号がない注文の hashCode で、例外が起きました。番号が null のときも、値を返してください");
    }

    @Test
    @DisplayName("番号がない注文と、番号がある注文は、どちらから比べても別の注文")
    void newOrderAndSavedOrderAreDifferent() {
        Order newOrder = new Order(null, ONE_PEN);
        Order saved = new Order(id(1), ONE_PEN);
        assertNotEquals(newOrder, saved);
        assertNotEquals(saved, newOrder);
        assertNotEquals(saved, null);
    }

    @Test
    @DisplayName("編集した注文を一覧に反映すると、元の注文と入れ替わる")
    void boardReplacesEditedOrder() {
        OrderBoard board = new OrderBoard();
        board.put(new Order(id(1), ONE_PEN));
        board.put(new Order(id(2), ONE_PEN));
        board.put(new Order(id(2), THREE_PENS));
        assertEquals("[A001[ペン×1], A002[ペン×3]]", board.toString());
    }

    @Test
    @DisplayName("新規の注文は、明細が同じでも、1件ずつ一覧に足される")
    void boardKeepsEachNewOrder() {
        OrderBoard board = new OrderBoard();
        board.put(new Order(null, ONE_PEN));
        board.put(new Order(null, ONE_PEN));
        assertEquals(2, board.size(), "新規の注文が、1件にまとめられてしまいました");
    }
}
