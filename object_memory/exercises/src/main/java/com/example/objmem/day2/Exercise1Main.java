package com.example.objmem.day2;

import java.util.List;

/**
 * 演習1：注文番号で注文を探す（このファイルは変更しない）。
 * 実行する前に、予想を notes/day2.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        List<Order> orders = List.of(
                new Order(new OrderId("A001"), List.of(new OrderItem("ノート", 2))),
                new Order(new OrderId("A002"), List.of(new OrderItem("ペン", 1))));
        OrderFinder finder = new OrderFinder();

        // 一覧の2件目から取り出した番号で探す
        OrderId fromList = orders.get(1).getOrderId();
        System.out.println("一覧から取り出した番号：" + finder.findById(orders, fromList));

        // 画面で入力された番号で探す
        OrderId fromScreen = new OrderId("A002");
        System.out.println("画面で入力した番号：" + finder.findById(orders, fromScreen));
    }
}
