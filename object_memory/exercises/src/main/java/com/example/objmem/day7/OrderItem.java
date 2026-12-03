package com.example.objmem.day7;

/**
 * 注文の明細1行。数量は、あとから変えられる（このファイルは変更しない）。
 */
public class OrderItem {

    private final String productName;
    private int quantity;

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
