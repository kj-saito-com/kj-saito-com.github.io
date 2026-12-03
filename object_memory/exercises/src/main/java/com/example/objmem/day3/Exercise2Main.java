package com.example.objmem.day3;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習2：変更できないリストから取り出した明細の、数量を変える（このファイルは変更しない）。
 * 実行する前に、予想を notes/day3.md に書く。
 */
public class Exercise2Main {

    public static void main(String[] args) {
        List<OrderItem> original = new ArrayList<>();
        original.add(new OrderItem("ノート", 2));
        original.add(new OrderItem("ペン", 1));

        List<OrderItem> copied = List.copyOf(original);
        try {
            copied.add(new OrderItem("消しゴム", 1));
            System.out.println("copied に足せた");
        } catch (UnsupportedOperationException e) {
            System.out.println("copied には足せない");
        }

        copied.get(0).setQuantity(5);
        System.out.println("copied：" + copied);
        System.out.println("original：" + original);
    }
}
