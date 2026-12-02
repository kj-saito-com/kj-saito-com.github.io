package com.example.algo.day3;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：キューとして使ったときの ArrayList と ArrayDeque を測る。
 * n 件が並んだキューから、先頭から全部取り出す時間を測る。
 * 取り出すとキューが空になるので、runFresh で測るたびにキューを作り直す（作る時間は測らない）。
 * Day 1 で使った DoublingRunner を使う。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    public static void main(String[] args) {
        // ArrayList（remove(0) で取り出す）：20,000件から 160,000件まで、4段階で測る
        DoublingRunner.runFresh("ArrayList の remove(0) で全件取り出す", 20_000, 4, n -> {
            List<Integer> queue = new ArrayList<>(numbers(n));
            return () -> drainArrayList(queue);
        });

        // ArrayDeque（poll で取り出す）：250,000件から 4,000,000件まで、5段階で測る
        DoublingRunner.runFresh("ArrayDeque の poll で全件取り出す", 250_000, 5, n -> {
            Queue<Integer> queue = new ArrayDeque<>(numbers(n));
            return () -> drainArrayDeque(queue);
        });
    }

    /** remove(0) で先頭から全部取り出し、合計を返す（このメソッドは変更しない） */
    static long drainArrayList(List<Integer> queue) {
        long sum = 0;
        while (!queue.isEmpty()) {
            sum += queue.remove(0);
        }
        return sum;
    }

    /** poll で先頭から全部取り出し、合計を返す（このメソッドは変更しない） */
    static long drainArrayDeque(Queue<Integer> queue) {
        long sum = 0;
        Integer x;
        while ((x = queue.poll()) != null) {
            sum += x;
        }
        return sum;
    }

    /** 0〜n-1 の数を n 個作る（このメソッドは変更しない） */
    static List<Integer> numbers(int n) {
        List<Integer> list = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            list.add(i);
        }
        return list;
    }
}
