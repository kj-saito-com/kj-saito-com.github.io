package com.example.objmem.day7;

import java.util.ArrayList;
import java.util.List;

/**
 * 入力中の注文。明細を足していける（このファイルは変更しない）。
 */
public class Order {

    private final List<OrderItem> items = new ArrayList<>();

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
        return items.toString();
    }
}
