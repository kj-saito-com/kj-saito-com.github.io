package com.example.algo.day9;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：式のとおりの再帰の呼び出しの回数を見てから、動的計画法の時間を測る。
 * BoxPlannerTest が全件通ってから実行する。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    /** 箱に入る個数（大きい順） */
    private static final int[] SIZES = {4, 3, 1};

    /** 求めた箱の数。結果をどこにも使わないと、計算そのものが省かれることがあるので、ここに入れる（変更しない） */
    static volatile int result;

    public static void main(String[] args) {
        BoxPlanner planner = new BoxPlanner();

        // 式のとおりの再帰：個数を2倍にするとすぐに終わらなくなるので、10個ずつ増やす
        System.out.println("== 式のとおりの再帰（slow） ==");
        for (int n = 10; n <= 40; n += 10) {
            long start = System.nanoTime();
            int boxes = planner.slow(SIZES, n);
            double ms = (System.nanoTime() - start) / 1_000_000.0;
            System.out.printf("n = %d   箱の数 = %2d   呼び出し = %,13d 回   時間 = %9.3f ms%n", n, boxes, planner.takeCalls(), ms);
        }
        System.out.println();

        // 動的計画法：100,000個から 3,200,000個まで、6段階で測る
        DoublingRunner.run("動的計画法（fewest）で、n 個を詰める", 100_000, 6, n -> {
            return () -> result = planner.fewest(SIZES, n);
        });
    }
}
