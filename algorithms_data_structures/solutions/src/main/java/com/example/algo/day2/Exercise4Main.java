package com.example.algo.day2;

import java.util.ArrayList;
import java.util.LinkedList;
import java.util.List;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：ArrayList と LinkedList で、「get(i) で全件を読む」時間を測る。
 * Day 1 で使った DoublingRunner を使う。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    public static void main(String[] args) {
        // ArrayList：250,000件から 4,000,000件まで、5段階で測る（速いので件数を多くする）
        DoublingRunner.run("ArrayList を get(i) で全件読む", 250_000, 5, n -> {
            List<Integer> list = new ArrayList<>(numbers(n));
            return () -> sumByIndex(list);
        });

        // LinkedList：2,000件から 32,000件まで、5段階で測る
        DoublingRunner.run("LinkedList を get(i) で全件読む", 2_000, 5, n -> {
            List<Integer> list = new LinkedList<>(numbers(n));
            return () -> sumByIndex(list);
        });
    }

    /** get(i) で全件を読み、合計を返す（このメソッドは変更しない） */
    static long sumByIndex(List<Integer> list) {
        long sum = 0;
        for (int i = 0; i < list.size(); i++) {
            sum += list.get(i);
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
