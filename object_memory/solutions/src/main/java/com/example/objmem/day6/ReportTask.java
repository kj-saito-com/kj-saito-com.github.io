package com.example.objmem.day6;

/**
 * 売上レポートを1つ作る処理。「レポートを作る」ボタンが押されるたびに、1つ作る。
 */
public class ReportTask {

    private final DocumentWriter writer;
    private final SalesTable sales;
    private final String shopName;
    private int documentId;   // このレポートの文書の番号

    public ReportTask(DocumentWriter writer, SalesTable sales, String shopName) {
        this.writer = writer;
        this.sales = sales;
        this.shopName = shopName;
    }

    /** レポートの文書を作る。 */
    public void begin() {
        documentId = writer.create(shopName + "の売上レポート");
    }

    /** 作った文書に、売上を書き足す（先に begin を呼んでいるものとする）。 */
    public void writeSales() {
        writer.append(documentId, shopName + "の今月：" + sales.thisMonth(shopName) + "万円");
        writer.append(documentId, shopName + "の先月：" + sales.lastMonth(shopName) + "万円");
    }
}
