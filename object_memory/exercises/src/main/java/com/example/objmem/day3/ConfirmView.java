package com.example.objmem.day3;

import java.util.List;

/**
 * 演習1：注文の確認画面。
 */
public class ConfirmView {

    /**
     * 確認画面に出す行を返す。注文の明細の最後に、送料の行を足す。注文の明細は変えない。
     */
    public List<OrderItem> rows(Order order) {
        // TODO: 演習1 Order を直したあとで、注文の明細とは別のリストに足すように直す
        List<OrderItem> rows = order.getItems();
        rows.add(new OrderItem("送料", 1));
        return rows;
    }
}
