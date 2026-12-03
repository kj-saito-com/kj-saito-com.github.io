package com.example.objmem.day1;

/**
 * 注文1件。Day 1 の演習で使う（このファイルは変更しない）。
 * 金額は、あとから setAmount で変えられる。
 */
public class Order {

    private final String orderId;
    private int amount;

    /**
     * @param orderId 注文番号
     * @param amount  金額（円）
     */
    public Order(String orderId, int amount) {
        this.orderId = orderId;
        this.amount = amount;
    }

    public String getOrderId() {
        return orderId;
    }

    public int getAmount() {
        return amount;
    }

    public void setAmount(int amount) {
        this.amount = amount;
    }

    @Override
    public String toString() {
        return orderId + "（" + amount + "円）";
    }
}
