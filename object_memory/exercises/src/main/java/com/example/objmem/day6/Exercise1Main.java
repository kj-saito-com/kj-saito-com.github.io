package com.example.objmem.day6;

/**
 * 演習1：東京店と大阪店の売上レポートを、同じころに作る（このファイルは変更しない）。
 * 実行する前に、予想を notes/day6.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        ReportTask tokyo = new ReportTask(AppParts.WRITER, AppParts.SALES, "東京店");
        ReportTask osaka = new ReportTask(AppParts.WRITER, AppParts.SALES, "大阪店");

        // 2つの処理が、続けて文書を作る
        tokyo.begin();   // 1番の文書
        osaka.begin();   // 2番の文書

        // そのあとで、それぞれが売上を書き足す
        tokyo.writeSales();
        osaka.writeSales();

        System.out.println("--- 1番の文書");
        System.out.println(String.join("\n", AppParts.STORE.read(1)));   // 1行ずつ表示する
        System.out.println("--- 2番の文書");
        System.out.println(String.join("\n", AppParts.STORE.read(2)));   // 1行ずつ表示する
    }
}
