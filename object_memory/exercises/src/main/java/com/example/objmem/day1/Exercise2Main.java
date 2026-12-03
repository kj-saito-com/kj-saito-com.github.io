package com.example.objmem.day1;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習2：(a)〜(e) の予想を確かめる（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day1.md に書く。
 * (e) の最後で例外が出て終わるのは、正しい動き。
 */
public class Exercise2Main {

    public static void main(String[] args) {
        a();
        b();
        c();
        d();
        e();
    }

    static void a() {
        int amount = 3000;
        addFee(amount);
        System.out.println("(a) " + amount);
    }

    static void addFee(int amount) {
        amount = amount + 500;
    }

    static void b() {
        Order order = new Order("A001", 3000);
        addFeeToOrder(order);
        System.out.println("(b) " + order.getAmount());
    }

    static void addFeeToOrder(Order order) {
        order.setAmount(order.getAmount() + 500);
    }

    static void c() {
        Order order = new Order("A001", 3000);
        replace(order);
        System.out.println("(c) " + order.getOrderId());
    }

    static void replace(Order order) {
        order = new Order("B001", 9000);
    }

    static void d() {
        List<Order> x = new ArrayList<>();
        x.add(new Order("A001", 3000));
        List<Order> y = x;
        y.add(new Order("A002", 8000));
        y = new ArrayList<>();
        System.out.println("(d) x は " + x.size() + "件、y は " + y.size() + "件");
    }

    static void e() {
        Order first = new Order("A001", 3000);
        Order second = first;
        first = null;
        System.out.println("(e-1) " + second.getAmount());
        System.out.println("(e-2) " + first.getAmount());
    }
}
