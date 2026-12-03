package com.example.objmem.day2;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習2：画面に出している注文の一覧（このファイルは変更しない）。
 */
public class OrderBoard {

    private final List<Order> orders = new ArrayList<>();

    /**
     * 注文を一覧に反映する。同じ注文があれば入れ替え、なければ最後に足す。
     */
    public void put(Order order) {
        int index = orders.indexOf(order);   // equals で同じと判定される、最初の位置。なければ -1
        if (index >= 0) {
            orders.set(index, order);
        } else {
            orders.add(order);
        }
    }

    public int size() {
        return orders.size();
    }

    @Override
    public String toString() {
        return orders.toString();
    }
}
