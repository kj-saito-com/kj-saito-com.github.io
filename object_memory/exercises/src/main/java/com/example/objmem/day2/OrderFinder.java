package com.example.objmem.day2;

import java.util.List;

/**
 * 演習1：注文一覧から、番号で注文を探す。
 */
public class OrderFinder {

    /**
     * orders から、注文番号が orderId と同じ注文を探して返す。なければ null を返す。
     *
     * @param orders  探す注文一覧（どの注文にも、番号が付いている）
     * @param orderId 探す注文番号（null は渡さない）
     */
    public Order findById(List<Order> orders, OrderId orderId) {
        for (Order order : orders) {
            // TODO: 演習1 実装する前の問いに答えてから、番号の中身で比べるように直す
            if (order.getOrderId() == orderId) {
                return order;
            }
        }
        return null;
    }
}
