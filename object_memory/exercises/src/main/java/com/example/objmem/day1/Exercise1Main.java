package com.example.objmem.day1;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習1：割引対象の件数と、注文一覧の件数・合計を表示する（このファイルは変更しない）。
 * 実行する前に、予想を notes/day1.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        List<Order> orders = new ArrayList<>();
        orders.add(new Order("A001", 3000));
        orders.add(new Order("A002", 8000));
        orders.add(new Order("A003", 12000));
        orders.add(new Order("A004", 1500));
        System.out.println("受け付けた注文：" + orders.size() + "件");

        DiscountSelector selector = new DiscountSelector();
        List<Order> targets = selector.selectTargets(orders);

        System.out.println("割引対象：" + targets.size() + "件");
        System.out.println("注文一覧：" + orders.size() + "件");
        System.out.println("注文一覧の合計：" + total(orders) + "円");
    }

    private static int total(List<Order> orders) {
        int total = 0;
        for (Order order : orders) {
            total += order.getAmount();
        }
        return total;
    }
}
