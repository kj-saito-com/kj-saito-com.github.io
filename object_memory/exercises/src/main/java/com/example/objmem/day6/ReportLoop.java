package com.example.objmem.day6;

/**
 * 1つの店の売上レポートを、何度もくり返し作る処理（このファイルは変更しない）。
 * スレッド1つにつき、1つ作る。
 */
public class ReportLoop implements Runnable {

    private final DocumentWriter writer;
    private final String shopName;
    private final int times;

    public ReportLoop(DocumentWriter writer, String shopName, int times) {
        this.writer = writer;
        this.shopName = shopName;
        this.times = times;
    }

    /** スレッドが動かす処理。 */
    @Override
    public void run() {
        for (int i = 0; i < times; i++) {
            ReportTask task = new ReportTask(writer, AppParts.SALES, shopName);
            task.begin();
            task.writeSales();
        }
    }
}
