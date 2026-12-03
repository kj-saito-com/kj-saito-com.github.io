package com.example.algo.day10;

import java.util.List;

/**
 * 演習2：夜間処理（NightlyJob）の、メソッドごとの時間と割合を表示する（このファイルは変更しない）。
 * 直す前と、1か所直すたびに実行する。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise2Main {

    /** 受け付けた注文の件数 */
    private static final int N = 20_000;

    /** 結果をどこにも使わないと、処理そのものが省かれることがあるので、ここに入れる */
    static volatile Object result;

    public static void main(String[] args) {
        NightlyJob job = new NightlyJob();
        List<SalesOrder> received = NightlyData.received(N);
        // あとのメソッドに渡す注文は、直す前でも直したあとでも同じになるように、先に作っておく
        List<SalesOrder> orders = new SlowNightlyJob().removeDuplicates(received);

        String[] names = {"removeDuplicates", "totalByMember", "shippingFee", "shipments", "topOrders", "toCsv"};
        Runnable[] steps = {
            () -> result = job.removeDuplicates(received),
            () -> result = job.totalByMember(orders),
            () -> result = job.shippingFee(orders),
            () -> result = job.shipments(orders),
            () -> result = job.topOrders(orders, 10),
            () -> result = job.toCsv(orders),
        };

        double[] times = new double[steps.length];
        double total = 0;
        for (int i = 0; i < steps.length; i++) {
            times[i] = Math.min(measure(steps[i]), measure(steps[i]));    // 2回測って、速いほうを使う
            total += times[i];
        }
        System.out.printf("== 夜間処理（受け付けた注文 %,d件） ==%n", N);
        for (int i = 0; i < steps.length; i++) {
            System.out.printf("%-18s %10.2f ms   %5.1f %%%n", names[i], times[i], times[i] / total * 100);
        }
        System.out.printf("%-18s %10.2f ms%n", "total", total);
    }

    /** task の時間（ミリ秒）を返す */
    private static double measure(Runnable task) {
        long start = System.nanoTime();
        task.run();
        return (System.nanoTime() - start) / 1_000_000.0;
    }
}
