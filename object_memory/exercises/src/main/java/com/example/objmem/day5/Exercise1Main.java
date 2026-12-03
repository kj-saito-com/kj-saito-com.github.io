package com.example.objmem.day5;

/**
 * 演習1：1日の注文受付処理を動かす（このファイルは変更しない）。
 * 実行する前に、予想を notes/day5.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        DailyReception reception = new DailyReception("0410");
        System.out.println("1件目：" + reception.acceptFromWeb("ノート"));
        System.out.println("2件目：" + reception.acceptFromPhone("ペン"));
        System.out.println("3件目：" + reception.acceptFromWeb("消しゴム"));
    }
}
