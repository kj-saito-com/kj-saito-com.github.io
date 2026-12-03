package com.example.objmem.day6;

/**
 * 4節：2人の注文を、2つのスレッドで同時に動かしたときと、1人ずつ順に動かしたときを比べる（このファイルは変更しない）。
 * 実行する前に、予想を notes/day6.md に書く。3回実行して、結果を比べる。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class ThreadMain {

    private static final int TIMES = 100_000;   // 1人が注文する回数

    public static void main(String[] args) throws InterruptedException {
        // 同時に：2つのスレッドが、1人分ずつ受け持つ
        OrderTask sato1 = new OrderTask(new Member("佐藤", "東京"), TIMES);
        OrderTask suzuki1 = new OrderTask(new Member("鈴木", "大阪"), TIMES);
        Thread satoThread = new Thread(sato1);
        Thread suzukiThread = new Thread(suzuki1);
        satoThread.start();    // 新しいスレッドで、sato1 の run を始める（終わるのを待たずに、次の行へ進む）
        suzukiThread.start();
        satoThread.join();     // スレッドが終わるまで待つ
        suzukiThread.join();
        System.out.println("同時に　　　：間違った案内は " + (sato1.getWrongCount() + suzuki1.getWrongCount()) + "回");

        // 1人ずつ順に：佐藤さんの処理がすべて終わってから、鈴木さんの処理を始める
        OrderTask sato2 = new OrderTask(new Member("佐藤", "東京"), TIMES);
        OrderTask suzuki2 = new OrderTask(new Member("鈴木", "大阪"), TIMES);
        sato2.run();
        suzuki2.run();
        System.out.println("1人ずつ順に：間違った案内は " + (sato2.getWrongCount() + suzuki2.getWrongCount()) + "回");
    }
}
