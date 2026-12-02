package com.example.algo.day1;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.function.IntFunction;

/**
 * 件数を2倍ずつ増やしながら処理の時間を測り、前の件数との比を表示する（このファイルは変更しない）。
 * 計算量を決めるためではなく、コードから見積もった計算量と実際の増え方が合っているかを確かめるために使う。
 *
 * <p>使い方：
 * <pre>
 * DoublingRunner.run("処理の名前", 1_000, 5, n -&gt; {
 *     // ここで n 件のデータを作る（この部分は時間に入らない）
 *     List&lt;Order&gt; orders = SampleData.orders(n);
 *     return () -&gt; 測りたい処理(orders);   // 返した処理の時間だけを測る
 * });
 * </pre>
 */
public final class DoublingRunner {

    /** 1つの件数につき何回測るか。いちばん速かった回の時間を使う（ほかの処理の影響を受けにくくするため） */
    private static final int REPEAT = 3;

    private DoublingRunner() {
    }

    /**
     * @param label  表示する処理の名前
     * @param startN 最初の件数
     * @param steps  何段階測るか（2以上。件数は startN, 2×startN, 4×startN, … と増える）
     * @param task   件数を受け取り、測りたい処理を返す関数
     */
    public static void run(String label, int startN, int steps, IntFunction<Runnable> task) {
        if (steps < 2) {
            throw new IllegalArgumentException("steps は2以上にしてください（比を出すには2段階以上が必要です）");
        }
        System.out.println("== " + label + " ==");
        // はじめのうちは JIT コンパイル（よく動くコードを速い機械語に変える仕組み）が済んでいないので遅い。
        // 0.3秒ほど空回しして、その時間は捨てる
        Runnable warmUp = task.apply(startN);
        long warmUpEnd = System.nanoTime() + 300_000_000L;
        do {
            warmUp.run();
        } while (System.nanoTime() < warmUpEnd);

        double previous = 0;
        List<Double> ratios = new ArrayList<>();
        int n = startN;
        for (int i = 0; i < steps; i++, n *= 2) {
            Runnable r = task.apply(n);
            long best = Long.MAX_VALUE;
            for (int k = 0; k < REPEAT; k++) {
                long start = System.nanoTime();
                r.run();
                best = Math.min(best, System.nanoTime() - start);
            }
            double ms = best / 1_000_000.0;
            String ratio = "";
            if (previous > 0) {
                ratios.add(ms / previous);
                ratio = String.format("×%.1f", ms / previous);
            }
            System.out.printf("n = %,9d   時間 = %9.2f ms   前の件数との比 = %s%n", n, ms, ratio);
            previous = ms;
        }
        // 1段ごとの比は、ほかのソフトの動きなどでばらつく。真ん中の値（中央値）を見ると、はずれた値に引きずられない
        Collections.sort(ratios);
        double median = ratios.get(ratios.size() / 2);
        System.out.printf("比の中央値 = ×%.1f（コードから見積もった計算量の倍率と比べる。O(n)・O(n log n) は約 ×2、O(n²) は約 ×4）%n%n", median);
    }
}
