package com.example.objmem.day3;

/**
 * 注文の明細1行。Day 3 の演習で使う（このファイルは変更しない）。
 * 数量は、あとから setQuantity で変えられる。
 */
public class OrderItem {

    private final String productName;
    private int quantity;

    /**
     * @param productName 商品名
     * @param quantity    数量
     */
    public OrderItem(String productName, int quantity) {
        this.productName = productName;
        this.quantity = quantity;
    }

    public String getProductName() {
        return productName;
    }

    public int getQuantity() {
        return quantity;
    }

    public void setQuantity(int quantity) {
        this.quantity = quantity;
    }

    @Override
    public String toString() {
        return productName + "×" + quantity;
    }
}
