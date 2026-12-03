package com.example.objmem.day2;

/**
 * 注文の明細1行。Day 2 の演習で使う（このファイルは変更しない）。
 * 商品名と数量が同じなら、equals で true になる。
 *
 * @param productName 商品名
 * @param quantity    数量
 */
public record OrderItem(String productName, int quantity) {

    @Override
    public String toString() {
        return productName + "×" + quantity;
    }
}
