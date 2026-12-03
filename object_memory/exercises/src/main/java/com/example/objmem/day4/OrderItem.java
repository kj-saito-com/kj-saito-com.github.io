package com.example.objmem.day4;

/**
 * 注文の明細1行。数量と包装の指定は、あとから変えられる。
 */
public class OrderItem {

    private final String productName;
    private int quantity;
    private boolean giftWrap;

    /**
     * 包装なしの明細を作る。包装するときは、あとで setGiftWrap(true) を呼ぶ。
     *
     * @param productName 商品名
     * @param quantity    数量
     */
    public OrderItem(String productName, int quantity) {
        this.productName = productName;
        this.quantity = quantity;
    }

    // TODO: 演習1 ここに、other と同じ内容の明細を作るコピーコンストラクタ OrderItem(OrderItem other) を足す

    public String getProductName() {
        return productName;
    }

    public int getQuantity() {
        return quantity;
    }

    public void setQuantity(int quantity) {
        this.quantity = quantity;
    }

    public boolean isGiftWrap() {
        return giftWrap;
    }

    public void setGiftWrap(boolean giftWrap) {
        this.giftWrap = giftWrap;
    }

    @Override
    public String toString() {
        return productName + "×" + quantity + (giftWrap ? "（包装）" : "");
    }
}
