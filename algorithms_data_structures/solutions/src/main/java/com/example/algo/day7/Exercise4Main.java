package com.example.algo.day7;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：ばらばらの順の n 件の注文を、金額の小さい順に並べる時間を、挿入ソートとマージソートで測る。
 * MergeSorterTest が全件通ってから実行する。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    /** 並べた結果。結果をどこにも使わないと、並べる処理そのものが省かれることがあるので、ここに入れる（変更しない） */
    static volatile List<DeliveryOrder> result;

    public static void main(String[] args) {
        Comparator<DeliveryOrder> byAmount = Comparator.comparingInt(DeliveryOrder::amount);
        InsertionSorter insertionSorter = new InsertionSorter();
        MergeSorter mergeSorter = new MergeSorter();

        // どちらの sort も、渡したリストを書き換えないので、同じリストを何度測ってもよい
        // 挿入ソート：1,000件から 8,000件まで、4段階で測る
        DoublingRunner.run("挿入ソートで n 件を並べる", 1_000, 4, n -> {
            List<DeliveryOrder> orders = orders(n);
            return () -> {
                result = insertionSorter.sort(orders, byAmount);
            };
        });

        // マージソート：速いので、8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("マージソートで n 件を並べる", 8_000, 6, n -> {
            List<DeliveryOrder> orders = orders(n);
            return () -> {
                result = mergeSorter.sort(orders, byAmount);
            };
        });
    }

    /** 金額がばらばらの注文を n 件作る（このメソッドは変更しない） */
    static List<DeliveryOrder> orders(int n) {
        // 乱数の種を固定しているので、何度実行しても同じデータになる
        Random random = new Random(1);
        List<DeliveryOrder> orders = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            orders.add(new DeliveryOrder(String.format("A-%07d", i), random.nextInt(1_000_000), null));
        }
        return orders;
    }
}
