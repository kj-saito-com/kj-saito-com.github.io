package com.example.objmem.day2;

import java.util.List;

/**
 * 演習2：編集した注文と新規の注文を、一覧に反映する（このファイルは変更しない）。
 * 実行する前に、予想を notes/day2.md に書く。
 */
public class Exercise2Main {

    public static void main(String[] args) {
        // DB から読んだ注文を、一覧に出す
        OrderBoard board = new OrderBoard();
        board.put(new Order(new OrderId("A001"), List.of(new OrderItem("ノート", 2))));
        board.put(new Order(new OrderId("A002"), List.of(new OrderItem("ペン", 1))));
        System.out.println("編集の前：" + board.size() + "件");

        // 画面で、A002 のペンを3本に変えた
        board.put(new Order(new OrderId("A002"), List.of(new OrderItem("ペン", 3))));
        System.out.println("編集のあと：" + board.size() + "件");
        System.out.println(board);

        // 別の一覧に、新規の注文を2件足す。2人の会員が、たまたま同じ商品を注文した
        OrderBoard newOrders = new OrderBoard();
        newOrders.put(new Order(null, List.of(new OrderItem("消しゴム", 1))));
        newOrders.put(new Order(null, List.of(new OrderItem("消しゴム", 1))));
        System.out.println("新規の注文：" + newOrders.size() + "件");
    }
}
