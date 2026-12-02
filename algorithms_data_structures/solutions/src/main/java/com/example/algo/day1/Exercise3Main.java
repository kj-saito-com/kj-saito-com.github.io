package com.example.algo.day1;

import java.util.List;

/**
 * 演習3：findSlow と find の時間を、件数を2倍ずつ増やしながら測る。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise3Main {

    public static void main(String[] args) {
        OrderMatcher matcher = new OrderMatcher();

        // 遅い版（findSlow）：1,000件から 8,000件まで、4段階で測る
        DoublingRunner.run("findSlow", 1_000, 4, n -> {
            List<Order> orders = SampleData.orders(n);
            List<String> active = SampleData.activeMemberIds(n);
            return () -> matcher.findSlow(orders, active);
        });

        // 速い版（find）：8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("find", 8_000, 6, n -> {
            List<Order> orders = SampleData.orders(n);
            List<String> active = SampleData.activeMemberIds(n);
            return () -> matcher.find(orders, active);
        });
    }
}
