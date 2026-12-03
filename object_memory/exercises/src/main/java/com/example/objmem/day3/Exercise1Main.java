package com.example.objmem.day3;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習1：注文の確認画面を2回表示する（このファイルは変更しない）。
 * 実行する前に、予想を notes/day3.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        List<OrderItem> items = new ArrayList<>();
        items.add(new OrderItem("ノート", 2));
        items.add(new OrderItem("ペン", 1));
        Order order = new Order("A001", items);
        System.out.println("注文の明細：" + order.getItems().size() + "件");

        ConfirmView view = new ConfirmView();
        System.out.println("確認画面（1回目）：" + view.rows(order));
        System.out.println("確認画面（2回目）：" + view.rows(order));

        System.out.println("注文の明細：" + order.getItems().size() + "件");
    }
}
