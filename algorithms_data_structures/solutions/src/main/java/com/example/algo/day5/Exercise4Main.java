package com.example.algo.day5;

import java.util.function.IntToLongFunction;

/**
 * 演習4：同じ計算を何度もする再帰と、結果を覚えておく再帰を比べる（このファイルは変更しない）。
 * n を10ずつ増やし、再帰のメソッドが呼び出された回数と、かかった時間を表示する。
 * 式のとおりの再帰は、n を2倍にするとすぐに終わらなくなるので、DoublingRunner は使わない。
 * Fibonacci の fibFast を直してから、右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    public static void main(String[] args) {
        Fibonacci fibonacci = new Fibonacci();
        measure("式のとおりの再帰（slow）", fibonacci, fibonacci::slow);
        measure("結果を覚えておく再帰（fast）", fibonacci, fibonacci::fast);
    }

    static void measure(String label, Fibonacci fibonacci, IntToLongFunction method) {
        System.out.println("== " + label + " ==");
        // 動かし始めは遅いので、0.3秒ほど空回しして、その時間は捨てる（DoublingRunner と同じ）
        long warmUpEnd = System.nanoTime() + 300_000_000L;
        do {
            method.applyAsLong(20);
        } while (System.nanoTime() < warmUpEnd);

        for (int n = 10; n <= 40; n += 10) {
            long start = System.nanoTime();
            long value = method.applyAsLong(n);
            double ms = (System.nanoTime() - start) / 1_000_000.0;
            System.out.printf("n = %d   値 = %,11d   呼び出し = %,11d 回   時間 = %9.3f ms%n",
                    n, value, fibonacci.calls(), ms);
        }
        System.out.println();
    }
}
