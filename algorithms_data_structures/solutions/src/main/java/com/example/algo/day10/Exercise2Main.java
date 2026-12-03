package com.example.algo.day10;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;

/**
 * 演習2：夜間処理（NightlyJob）の、メソッドごとの時間と割合を、2万件で表示する（このファイルは変更しない）。
 * 直す前と、1か所直すたびに実行する。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise2Main {

    /** 受け付けた注文の件数。直す前でもすぐ終わるように、想定最大（20万件）の10分の1にしている */
    private static final int N = 20_000;

    /** 結果をどこにも使わないと、処理そのものが省かれることがあるので、ここに入れる */
    static volatile Object result;

    public static void main(String[] args) {
        printTimes(N, 2);    // 2回測って、速いほうを使う
    }

    /**
     * 受け付けた注文が n 件のときの、メソッドごとの時間と割合を表示し、合計（ミリ秒）を返す。
     * run は、6つのメソッドを1回ずつ呼ぶだけなので、合計を夜間処理の全体の時間と考える。
     *
     * @param repeat メソッドごとに何回測るか。一番速かった回の時間を使う
     */
    static double printTimes(int n, int repeat) {
        NightlyJob job = new NightlyJob();
        List<SalesOrder> received = NightlyData.received(n);
        // あとのメソッドに渡す注文は、直す前でも直したあとでも同じになるように、先に作っておく
        // （このデータでは、2回届いた注文は中身も全部同じなので、Set に入れれば1件になる）
        List<SalesOrder> orders = new ArrayList<>(new LinkedHashSet<>(received));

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
            times[i] = measure(steps[i]);
            for (int k = 1; k < repeat; k++) {
                times[i] = Math.min(times[i], measure(steps[i]));
            }
            total += times[i];
        }
        System.out.printf("== 夜間処理（受け付けた注文 %,d件） ==%n", n);
        for (int i = 0; i < steps.length; i++) {
            System.out.printf("%-18s %10.2f ms   %5.1f %%%n", names[i], times[i], times[i] / total * 100);
        }
        System.out.printf("%-18s %10.2f ms%n", "total", total);
        return total;
    }

    /** task の時間（ミリ秒）を返す */
    private static double measure(Runnable task) {
        long start = System.nanoTime();
        task.run();
        return (System.nanoTime() - start) / 1_000_000.0;
    }
}
