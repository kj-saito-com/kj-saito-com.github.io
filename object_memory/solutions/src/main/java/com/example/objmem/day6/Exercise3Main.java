package com.example.objmem.day6;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習3：どこまで共有しているかを読む（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day6.md に書く。
 * 右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise3Main {

    /** 受付の窓口。受け付けた人数を、ふつうのフィールドで数える */
    static class Desk {
        private int count = 0;

        int accept() {
            count++;
            return count;
        }
    }

    /** 受付の窓口。受け付けた人数を、static フィールドで数える */
    static class StaticDesk {
        private static int count = 0;

        int accept() {
            count++;
            return count;
        }
    }

    /** 受付の窓口。enum で書いたもの */
    enum EnumDesk {
        MAIN;

        private int count = 0;

        int accept() {
            count++;
            return count;
        }
    }

    /** 合計を計算する。金額のリストを、フィールドに持つ */
    static class FieldCalculator {
        private final List<Integer> prices = new ArrayList<>();

        int sum(List<Integer> newPrices) {
            prices.addAll(newPrices);
            int total = 0;
            for (int price : prices) {
                total += price;
            }
            return total;
        }
    }

    /** 合計を計算する。金額のリストを、ローカル変数に持つ */
    static class LocalCalculator {
        int sum(List<Integer> newPrices) {
            List<Integer> prices = new ArrayList<>();
            prices.addAll(newPrices);
            int total = 0;
            for (int price : prices) {
                total += price;
            }
            return total;
        }
    }

    public static void main(String[] args) {
        // (a)
        Desk a1 = new Desk();
        Desk a2 = new Desk();
        a1.accept();
        a1.accept();
        System.out.println("(a) " + a2.accept());

        // (b)
        StaticDesk b1 = new StaticDesk();
        StaticDesk b2 = new StaticDesk();
        b1.accept();
        b1.accept();
        System.out.println("(b) " + b2.accept());

        // (c)
        EnumDesk c1 = EnumDesk.MAIN;
        EnumDesk c2 = EnumDesk.MAIN;
        c1.accept();
        System.out.println("(c) " + c2.accept());

        // (d)
        FieldCalculator d = new FieldCalculator();
        d.sum(List.of(100, 200));
        System.out.println("(d) " + d.sum(List.of(300)));

        // (e)
        LocalCalculator e = new LocalCalculator();
        e.sum(List.of(100, 200));
        System.out.println("(e) " + e.sum(List.of(300)));

        // (f) 2つの窓口が、同じ合計（total）に、それぞれの人数を同時に足すときの、起こりうる順番の1つ
        int total = 10;
        int readByEast = total;         // 東の窓口が、合計を読む
        int readByWest = total;         // 西の窓口が、合計を読む
        total = readByEast + 3;         // 東の窓口が、3人を足して書く
        total = readByWest + 5;         // 西の窓口が、5人を足して書く
        System.out.println("(f) " + total);
    }
}
