package com.example.objmem.day3;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 演習3：(a)〜(e) の予想を確かめる（このファイルは変更しない）。
 * 実行する前に、予想と理由を notes/day3.md に書く。
 */
public class Exercise3Main {

    record Cart(String memberId, List<String> products) {
    }

    public static void main(String[] args) {
        final List<String> names = new ArrayList<>();
        names.add("ノート");
        names.add("ペン");
        System.out.println("(a) " + names.size() + "件");

        List<String> base = new ArrayList<>(List.of("ノート", "ペン", "定規"));
        List<String> view = Collections.unmodifiableList(base);
        List<String> copy = List.copyOf(base);
        base.clear();
        System.out.println("(b) view は " + view.size() + "件、copy は " + copy.size() + "件");

        List<String> products = new ArrayList<>(List.of("ノート"));
        Cart cart = new Cart("M001", products);
        products.add("ペン");
        System.out.println("(c) " + cart.products().size() + "件");

        LocalDate date = LocalDate.of(2026, 4, 1);
        date.plusDays(1);
        System.out.println("(d) " + date);

        Map<String, List<String>> productsByOrder = new HashMap<>();
        productsByOrder.put("A001", new ArrayList<>(List.of("ノート")));
        List<String> found = new ArrayList<>(productsByOrder.get("A001"));
        found.add("ペン");
        productsByOrder.get("A001").add("定規");
        productsByOrder.getOrDefault("A002", new ArrayList<>()).add("消しゴム");
        System.out.println("(e) " + productsByOrder);
    }
}
