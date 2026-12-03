package com.example.objmem.day7;

/**
 * 注文の明細1行（このファイルは変更しない）。
 *
 * @param productName 商品名
 * @param quantity 数量
 */
public record OrderItem(String productName, int quantity) {

    @Override
    public String toString() {
        return productName + "×" + quantity;
    }
}
