package com.example.objmem.day3;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト：ConfirmView（このファイルは変更しない）。
 */
class ConfirmViewTest {

    private final ConfirmView view = new ConfirmView();
    private final Order order = new Order("A001",
            new ArrayList<>(List.of(new OrderItem("ノート", 2), new OrderItem("ペン", 1))));

    @Test
    @DisplayName("明細の最後に、送料の行を足して返す")
    void addsShippingRow() {
        assertEquals("[ノート×2, ペン×1, 送料×1]", view.rows(order).toString());
        Order another = new Order("A002", new ArrayList<>(List.of(new OrderItem("消しゴム", 3))));
        assertEquals("[消しゴム×3, 送料×1]", view.rows(another).toString());
    }

    @Test
    @DisplayName("何回表示しても同じ行になり、注文の明細は変わらない")
    void doesNotChangeOrder() {
        view.rows(order);
        assertEquals("[ノート×2, ペン×1, 送料×1]", view.rows(order).toString(), "2回目の表示で、行が変わりました");
        assertEquals("[ノート×2, ペン×1]", order.getItems().toString(), "確認画面を表示したら、注文の明細が変わりました");
    }
}
