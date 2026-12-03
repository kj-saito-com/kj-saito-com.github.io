package com.example.objmem.day4;

import java.time.LocalDate;

/**
 * 演習1：注文の下書きを作って編集し、取り消す（このファイルは変更しない）。
 * 実行する前に、予想を notes/day4.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise1Main {

    public static void main(String[] args) {
        Order original = new Order("A001", LocalDate.of(2026, 4, 10));
        original.addItem(new OrderItem("ノート", 2));
        OrderItem pen = new OrderItem("ペン", 1);
        pen.setGiftWrap(true);
        original.addItem(pen);
        System.out.println("編集の前：" + original);

        // 編集画面用に、下書きを複製する
        Order draft = new Order(original);

        // 下書きだけを編集する
        draft.setDeliveryDate(LocalDate.of(2026, 4, 20));
        draft.addItem(new OrderItem("消しゴム", 1));
        draft.getItems().get(0).setQuantity(5);
        System.out.println("下書き　：" + draft);

        // お客さまが編集を取り消したので、下書きは使わず、元の注文をそのまま使う
        System.out.println("元の注文：" + original);
    }
}
