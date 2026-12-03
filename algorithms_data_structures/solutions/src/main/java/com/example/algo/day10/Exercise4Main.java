package com.example.algo.day10;

import java.util.List;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：夜間処理の全体の時間を、直す前と直したあとで測る。
 * 演習2が終わってから実行する（直す前に実行すると、何分もかかる）。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    /** 結果をどこにも使わないと、処理そのものが省かれることがあるので、ここに入れる（変更しない） */
    static volatile Object result;

    public static void main(String[] args) {
        // 直す前：遅いので、1,000件から 8,000件まで、4段階で測る
        SlowNightlyJob slow = new SlowNightlyJob();
        DoublingRunner.run("直す前（SlowNightlyJob）", 1_000, 4, n -> {
            List<SalesOrder> received = NightlyData.received(n);
            return () -> result = slow.run(received);
        });

        // 直したあと：8,000件から 256,000件まで、6段階で測る
        NightlyJob fast = new NightlyJob();
        DoublingRunner.run("直したあと（NightlyJob）", 8_000, 6, n -> {
            List<SalesOrder> received = NightlyData.received(n);
            return () -> result = fast.run(received);
        });
    }
}
