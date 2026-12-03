package com.example.algo.day5;

import java.util.HashMap;
import java.util.Map;

/**
 * 演習4：フィボナッチ数（0, 1, 1, 2, 3, 5, 8, …。前の2つを足した数が並ぶ）の n 番目を、再帰で求める。
 * 0番目が 0、1番目が 1。再帰のメソッドが呼び出された回数も数える。
 */
public class Fibonacci {

    /** slow で求められるのは 45番目まで（それより先は、時間がかかりすぎるため） */
    private static final int SLOW_MAX_N = 45;

    /** fast で求められるのは 92番目まで（それより先は、値が long に入らないため） */
    private static final int FAST_MAX_N = 92;

    /** 最後に slow か fast を呼んだときの、再帰のメソッドが呼び出された回数 */
    private long calls;

    /** n 番目を、式のとおりに求める。n は 0〜45（それ以外は IllegalArgumentException） */
    public long slow(int n) {
        checkRange(n, SLOW_MAX_N);
        calls = 0;
        return fibSlow(n);
    }

    /** n 番目を、一度求めた結果を覚えておいて求める。n は 0〜92（それ以外は IllegalArgumentException） */
    public long fast(int n) {
        checkRange(n, FAST_MAX_N);
        calls = 0;
        return fibFast(n, new HashMap<>());
    }

    /** 最後に slow か fast を呼んだときの、再帰のメソッドが呼び出された回数を返す */
    public long calls() {
        return calls;
    }

    private long fibSlow(int n) {
        calls++;
        if (n <= 1) {
            return n;
        }
        return fibSlow(n - 1) + fibSlow(n - 2);
    }

    /** memo は、もう求めた結果を覚えておく Map（何番目か → その値） */
    private long fibFast(int n, Map<Integer, Long> memo) {
        calls++;   // 呼び出された回数を数える（この行は残す）
        if (n <= 1) {
            return n;
        }
        Long known = memo.get(n);
        if (known != null) {
            return known;   // もう求めてあるので、計算しない
        }
        long result = fibFast(n - 1, memo) + fibFast(n - 2, memo);
        memo.put(n, result);
        return result;
    }

    private static void checkRange(int n, int max) {
        if (n < 0 || n > max) {
            throw new IllegalArgumentException("n は 0 から " + max + " までにしてください：" + n);
        }
    }
}
