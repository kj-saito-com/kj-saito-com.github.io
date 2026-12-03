package com.example.objmem.day5;

import java.util.List;

/**
 * 演習1：注文ファイルを取り込む（このファイルは変更しない）。
 * 実行する前に、予想を notes/day5.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        List<OrderRow> rows = List.of(
                new OrderRow(1, "ノート", 2),
                new OrderRow(2, "", 1),
                new OrderRow(3, "ペン", 0));

        OrderImport orderImport = new OrderImport();
        orderImport.run(rows);

        List<String> errors = orderImport.getErrors();
        System.out.println("エラー：" + errors.size() + "件");
        for (String error : errors) {
            System.out.println(error);
        }
        if (errors.isEmpty()) {
            System.out.println(rows.size() + "行を取り込みました");
        } else {
            System.out.println("取り込みを中止しました");
        }
    }
}
