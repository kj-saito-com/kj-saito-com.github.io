package com.example.objmem.day7;

import java.util.ArrayList;
import java.util.List;

/**
 * 注文。明細は、あとから足したり、数量を変えたりできる（このファイルは変更しない）。
 */
public class Order {

    private final String orderId;
    private final List<OrderItem> items = new ArrayList<>();

    public Order(String orderId) {
        this.orderId = orderId;
    }

    public String getOrderId() {
        return orderId;
    }

    /** 明細を1行足す。 */
    public void addItem(OrderItem item) {
        items.add(item);
    }

    /** 明細の一覧を、変更できないリストで返す。 */
    public List<OrderItem> getItems() {
        return List.copyOf(items);
    }

    @Override
    public String toString() {
        return orderId + items;
    }
}
