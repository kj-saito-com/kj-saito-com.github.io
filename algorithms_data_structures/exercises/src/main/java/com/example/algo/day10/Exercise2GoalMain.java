package com.example.algo.day10;

/**
 * 演習2：夜間処理の全体が、想定最大の20万件で、目標の10秒に収まるかを確かめる（このファイルは変更しない）。
 * 2万件の時間から見積もって、目標に収まりそうになってから実行する（直す前に実行すると、何分もかかる）。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise2GoalMain {

    /** 想定している、1日の注文の最大の件数 */
    private static final int MAX_ORDERS = 200_000;

    /** 業務の目標（秒） */
    private static final int GOAL_SECONDS = 10;

    public static void main(String[] args) {
        double seconds = Exercise2Main.printTimes(MAX_ORDERS, 1) / 1_000;    // 夜間処理は1日1回なので、1回だけ測る
        System.out.printf("全体 %.1f 秒。目標の %d 秒に%s%n", seconds, GOAL_SECONDS,
                seconds <= GOAL_SECONDS ? "収まりました" : "収まっていません");
    }
}
