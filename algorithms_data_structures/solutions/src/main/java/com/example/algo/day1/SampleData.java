package com.example.algo.day1;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * 計測とテストに使うデータを作る（このファイルは変更しない）。
 * 乱数の種を固定しているので、何度実行しても同じデータになる。
 */
public final class SampleData {

    private SampleData() {
    }

    /** 注文を n 件作る。会員IDは M-00000 〜 M-(2n-1) のどれか */
    public static List<Order> orders(int n) {
        Random random = new Random(1);
        List<Order> orders = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            orders.add(new Order(String.format("O-%05d", i), memberId(random.nextInt(2 * n))));
        }
        return orders;
    }

    /** 有効な会員の会員IDを n 件作る。M-00000 〜 M-(2n-1) のうち、偶数番号のもの */
    public static List<String> activeMemberIds(int n) {
        List<String> ids = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            ids.add(memberId(2 * i));
        }
        return ids;
    }

    /** 文字列を n 個作る（演習4で使う） */
    public static List<String> words(int n) {
        List<String> words = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            words.add(String.format("item-%06d", i));
        }
        return words;
    }

    private static String memberId(int number) {
        return String.format("M-%05d", number);
    }
}
