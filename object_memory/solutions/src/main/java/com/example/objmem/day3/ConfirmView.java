package com.example.objmem.day3;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習1：注文の確認画面。
 */
public class ConfirmView {

    /**
     * 確認画面に出す行を返す。注文の明細の最後に、送料の行を足す。注文の明細は変えない。
     */
    public List<OrderItem> rows(Order order) {
        List<OrderItem> rows = new ArrayList<>(order.getItems());   // 画面用のリストを作り、そこに足す
        rows.add(new OrderItem("送料", 1));
        return rows;
    }
}
