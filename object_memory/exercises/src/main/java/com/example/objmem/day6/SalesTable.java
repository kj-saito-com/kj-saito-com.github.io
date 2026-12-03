package com.example.objmem.day6;

import java.util.Map;

/**
 * 店ごとの売上の表（このファイルは変更しない）。作ったあとは、中身が変わらない。
 * 本物のアプリなら、データベースから読む。
 */
public class SalesTable {

    private final Map<String, Integer> thisMonth = Map.of("東京店", 120, "大阪店", 80);
    private final Map<String, Integer> lastMonth = Map.of("東京店", 100, "大阪店", 90);

    /** 今月の売上（万円）を返す。 */
    public int thisMonth(String shopName) {
        return thisMonth.get(shopName);
    }

    /** 先月の売上（万円）を返す。 */
    public int lastMonth(String shopName) {
        return lastMonth.get(shopName);
    }
}
