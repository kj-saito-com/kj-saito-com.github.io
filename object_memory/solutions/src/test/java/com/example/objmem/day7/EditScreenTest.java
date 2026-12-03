package com.example.objmem.day7;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 * OrderCache はアプリに1つなので、テストごとに違う注文番号を使う。
 */
class EditScreenTest {

    private static final String NOT_EDITING = "編集中ではありません";

    private final OrderCache cache = OrderCache.getInstance();

    private static Order newOrder(String orderId) {
        Order order = new Order(orderId);
        order.addItem(new OrderItem("ノート", 2));
        order.addItem(new OrderItem("ペン", 1));
        return order;
    }

    @Test
    @DisplayName("画面を開くと、開いたときの内容がキャッシュに入る")
    void openPutsOrder() {
        assertEquals(NOT_EDITING, cache.show("T001"));
        new EditScreen(newOrder("T001")).open();
        assertEquals("T001[ノート×2, ペン×1]", cache.show("T001"));
    }

    @Test
    @DisplayName("編集すると、注文そのものは変わる")
    void editChangesOrder() {
        Order order = newOrder("T002");
        EditScreen screen = new EditScreen(order);
        screen.open();
        screen.changeQuantity(0, 5);
        screen.addItem("消しゴム", 1);
        assertEquals("T002[ノート×5, ペン×1, 消しゴム×1]", order.toString(), "編集した内容が、注文に入っていません");
    }

    @Test
    @DisplayName("数量を変えても、キャッシュの内容は変わらない")
    void changeQuantityDoesNotChangeCache() {
        EditScreen screen = new EditScreen(newOrder("T003"));
        screen.open();
        screen.changeQuantity(0, 5);
        assertEquals("T003[ノート×2, ペン×1]", cache.show("T003"),
                "編集の途中の数量が、キャッシュから見えています。キャッシュが、編集中の明細を指していないかを、図で確かめてください");
    }

    @Test
    @DisplayName("明細を足しても、キャッシュの内容は変わらない")
    void addItemDoesNotChangeCache() {
        EditScreen screen = new EditScreen(newOrder("T004"));
        screen.open();
        screen.addItem("消しゴム", 1);
        assertEquals("T004[ノート×2, ペン×1]", cache.show("T004"),
                "編集の途中で足した明細が、キャッシュから見えています。キャッシュが、編集中の注文を指していないかを、図で確かめてください");
    }

    @Test
    @DisplayName("画面を閉じたら、キャッシュに残らない")
    void closeRemovesOrder() {
        int before = cache.size();
        EditScreen screen = new EditScreen(newOrder("T005"));
        screen.open();
        assertEquals("T005の編集を終えました", screen.close());
        assertEquals(NOT_EDITING, cache.show("T005"),
                "画面を閉じたのに、注文がキャッシュに残っています。閉じるときに、キャッシュからの矢印を外してください");
        assertEquals(before, cache.size(), "画面を閉じたあとの件数が、開く前と違います");
    }

    @Test
    @DisplayName("1つの画面を閉じても、ほかの編集中の注文は残る")
    void closeKeepsOtherOrders() {
        EditScreen first = new EditScreen(newOrder("T006"));
        EditScreen second = new EditScreen(newOrder("T007"));
        first.open();
        second.open();
        first.close();
        assertEquals("T007[ノート×2, ペン×1]", cache.show("T007"),
                "ほかの編集中の注文まで、キャッシュからなくなりました。閉じた画面の注文だけを取り除いてください");
    }
}
