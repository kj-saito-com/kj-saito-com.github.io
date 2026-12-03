package com.example.objmem.day7;

import java.util.List;

/**
 * ある時点の注文の内容を写し取ったもの。中身まで不変（このファイルは変更しない）。
 *
 * @param orderId 注文番号
 * @param items 明細
 */
public record OrderSnapshot(String orderId, List<Item> items) {

    /** 明細1行を写し取ったもの。 */
    public record Item(String productName, int quantity) {

        @Override
        public String toString() {
            return productName + "×" + quantity;
        }
    }

    public OrderSnapshot {
        items = List.copyOf(items);
    }

    /** order の、今の内容を写し取る。 */
    public static OrderSnapshot of(Order order) {
        List<Item> items = order.getItems().stream()
                .map(item -> new Item(item.getProductName(), item.getQuantity()))
                .toList();
        return new OrderSnapshot(order.getOrderId(), items);
    }

    @Override
    public String toString() {
        return orderId + items;
    }
}
