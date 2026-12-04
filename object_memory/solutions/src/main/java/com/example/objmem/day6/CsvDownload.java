package com.example.objmem.day6;

/**
 * 店の売上を、CSV ファイルの中身にして返すサービス。Spring の DI コンテナが作り、みんなで使う。
 *
 * <p>条件：
 * <ul>
 *   <li>何回、どの順で呼ばれても、頼まれた店の売上だけが入っている</li>
 *   <li>SalesTable と CsvDownload の Bean は、1つのまま</li>
 *   <li>CsvBuilder は、書き換えずに使う。Bean にはしない</li>
 *   <li>CsvDownload のフィールドは、sales だけにする</li>
 * </ul>
 */
public class CsvDownload {

    private final SalesTable sales;

    public CsvDownload(SalesTable sales) {
        this.sales = sales;
    }

    /** 店の売上の CSV を返す。 */
    public String download(String shopName) {
        CsvBuilder csv = new CsvBuilder();
        csv.addRow("店", "今月", "先月");
        csv.addRow(shopName, sales.thisMonth(shopName), sales.lastMonth(shopName));
        return csv.build();
    }
}
