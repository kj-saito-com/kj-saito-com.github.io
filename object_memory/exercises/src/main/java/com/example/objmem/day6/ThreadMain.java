package com.example.objmem.day6;

import java.util.List;

/**
 * 4節：2つの店のレポートを、2つのスレッドで同時に作ったときと、1つずつ順に作ったときを比べる（このファイルは変更しない）。
 * 実行する前に、予想を notes/day6.md に書く。3回実行して、結果を比べる。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class ThreadMain {

    private static final int TIMES = 50_000;   // 1つの店が作るレポートの数

    public static void main(String[] args) throws InterruptedException {
        SalesTable sales = new SalesTable();

        // 同時に：2つのスレッドが、1つの店ずつ受け持つ。どちらにも、同じ writer1 を渡す
        DocumentStore store1 = new DocumentStore();
        DocumentWriter writer1 = new DocumentWriter(store1);
        Thread tokyoThread = new Thread(new ReportLoop(writer1, sales, "東京店", TIMES));
        Thread osakaThread = new Thread(new ReportLoop(writer1, sales, "大阪店", TIMES));
        tokyoThread.start();   // 新しいスレッドで、東京店の run を始める（終わるのを待たずに、次の行へ進む）
        osakaThread.start();
        tokyoThread.join();    // スレッドが終わるまで待つ
        osakaThread.join();
        System.out.println("同時に　　　：間違った文書は " + countWrong(store1) + "件");

        // 1つずつ順に：東京店の処理がすべて終わってから、大阪店の処理を始める
        // （比べやすいように、文書の入れ物と DocumentWriter は、新しく作り直す）
        DocumentStore store2 = new DocumentStore();
        DocumentWriter writer2 = new DocumentWriter(store2);
        new ReportLoop(writer2, sales, "東京店", TIMES).run();
        new ReportLoop(writer2, sales, "大阪店", TIMES).run();
        System.out.println("1つずつ順に：間違った文書は " + countWrong(store2) + "件");
    }

    /** 間違った文書（ほかの店の行が入っている、行が足りない、など）の数を数える。 */
    private static int countWrong(DocumentStore store) {
        if (store.size() != TIMES * 2) {
            // 途中で例外が起きて終わったときに、少ない件数を表示しないようにする
            throw new IllegalStateException("レポートが、最後まで作られていません");
        }
        List<String> tokyo = List.of("東京店の売上レポート", "東京店の今月：120万円", "東京店の先月：100万円");
        List<String> osaka = List.of("大阪店の売上レポート", "大阪店の今月：80万円", "大阪店の先月：90万円");
        int tokyoCount = 0;
        int wrong = 0;
        for (int id = 1; id <= store.size(); id++) {
            List<String> document = store.read(id);
            if (document.get(0).equals(tokyo.get(0))) {
                tokyoCount++;
            }
            if (!document.equals(tokyo) && !document.equals(osaka)) {
                wrong++;
            }
        }
        if (tokyoCount != TIMES) {
            throw new IllegalStateException("東京店と大阪店のレポートが、同じ数だけ作られていません");
        }
        return wrong;
    }
}
