package com.example.objmem.day4;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class OrderCopyTest {

    private static final String BEFORE = "A001 納品日2026-04-10 [ノート×2, ペン×1（包装）]";

    private Order original;

    @BeforeEach
    void setUp() {
        original = new Order("A001", LocalDate.of(2026, 4, 10));
        original.addItem(new OrderItem("ノート", 2));
        OrderItem pen = new OrderItem("ペン", 1);
        pen.setGiftWrap(true);
        original.addItem(pen);
    }

    @Test
    @DisplayName("明細のコピーコンストラクタは、商品名・数量・包装の指定をすべて写す")
    void itemCopyConstructorCopiesAllValues() {
        OrderItem item = new OrderItem("定規", 3);
        item.setGiftWrap(true);
        assertEquals("定規×3（包装）", new OrderItem(item).toString(),
                "OrderItem のコピーコンストラクタが、すべてのフィールドを写しているかを確かめてください");
    }

    @Test
    @DisplayName("複製した注文は、元の注文と同じ内容になる")
    void copiesAllValues() {
        assertEquals(BEFORE, new Order(original).toString(),
                "元の注文と内容が違います。注文と明細の、すべてのフィールドを写しているかを確かめてください");
        Order another = new Order("B002", LocalDate.of(2026, 5, 1));
        another.addItem(new OrderItem("消しゴム", 3));
        assertEquals("B002 納品日2026-05-01 [消しゴム×3]", new Order(another).toString());
    }

    @Test
    @DisplayName("複製した側の納品日を変えたり、明細を足したりしても、元の注文は変わらない")
    void changingCopyDoesNotChangeOriginal() {
        Order copy = new Order(original);
        copy.setDeliveryDate(LocalDate.of(2026, 4, 20));
        copy.addItem(new OrderItem("消しゴム", 1));
        assertEquals("A001 納品日2026-04-20 [ノート×2, ペン×1（包装）, 消しゴム×1]", copy.toString());
        assertEquals(BEFORE, original.toString());
    }

    @Test
    @DisplayName("複製した側の明細の数量や包装の指定を変えても、元の注文は変わらない")
    void changingCopiedItemDoesNotChangeOriginal() {
        Order copy = new Order(original);
        copy.getItems().get(0).setQuantity(5);
        copy.getItems().get(1).setGiftWrap(false);
        assertEquals("A001 納品日2026-04-10 [ノート×5, ペン×1]", copy.toString());
        assertEquals(BEFORE, original.toString(),
                "複製した側の明細を変えたら、元の注文も変わりました。2つの注文の明細が、同じ実体を指していないか、図で確かめてください");
    }

    @Test
    @DisplayName("元の注文の明細を変えても、複製した側は変わらない")
    void changingOriginalItemDoesNotChangeCopy() {
        Order copy = new Order(original);
        original.getItems().get(0).setQuantity(9);
        original.addItem(new OrderItem("消しゴム", 1));
        assertEquals(BEFORE, copy.toString(), "元の注文を変えたら、複製した側も変わりました");
    }
}
