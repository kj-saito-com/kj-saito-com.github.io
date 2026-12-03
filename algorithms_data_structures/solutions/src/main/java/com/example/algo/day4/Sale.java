package com.example.algo.day4;

/**
 * 売上1件。演習3で使う（このファイルは変更しない）。
 *
 * @param storeId     店舗コード（例：S01）
 * @param productCode 商品コード（例：P001）
 * @param amount      金額
 */
public record Sale(String storeId, String productCode, int amount) {
}
