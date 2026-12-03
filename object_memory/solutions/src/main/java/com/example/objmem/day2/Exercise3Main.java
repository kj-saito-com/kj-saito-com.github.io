package com.example.objmem.day2;

/**
 * 演習3：(a)〜(f) の予想を確かめる（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day2.md に書く。
 */
public class Exercise3Main {

    public static void main(String[] args) {
        int number = 1;
        String typed = "A00" + number;
        String saved = "A001";
        System.out.println("(a) " + (typed == saved));
        System.out.println("(b) " + typed.equals(saved));

        Integer x = 100;
        Integer y = 100;
        System.out.println("(c) " + (x == y));

        OrderId p = new OrderId("A001");
        OrderId q = new OrderId("A001");
        OrderId r = p;
        System.out.println("(d) " + (p == q));
        System.out.println("(e) " + (p == r));

        Long memberNo = 1L;
        System.out.println("(f) " + memberNo.equals(1));
    }
}
