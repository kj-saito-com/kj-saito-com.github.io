package com.example.algo.day10;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Random;

/**
 * 計測とテストに使う注文を作る（このファイルは変更しない）。
 * 乱数の種を固定しているので、何度実行しても同じデータになる。
 */
public final class NightlyData {

    private NightlyData() {
    }

    /** 注文を n 件作る。約5%は、前に届いた注文がもう一度届いたもの。会員は n / 2 人くらい */
    public static List<SalesOrder> received(int n) {
        Random random = new Random(1);
        List<SalesOrder> orders = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            if (i > 0 && random.nextInt(20) == 0) {
                orders.add(orders.get(random.nextInt(i)));
            } else {
                orders.add(new SalesOrder(String.format(Locale.ROOT, "O-%07d", i),
                        String.format(Locale.ROOT, "M-%07d", random.nextInt(n / 2 + 1)), random.nextInt(100) * 100));
            }
        }
        return orders;
    }
}
