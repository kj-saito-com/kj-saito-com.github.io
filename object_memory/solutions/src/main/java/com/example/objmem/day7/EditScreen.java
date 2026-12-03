package com.example.objmem.day7;

/**
 * 注文の編集画面。担当者が画面を開くたびに、1つ作る。
 */
public class EditScreen {

    private final Order order;   // 編集中の注文

    public EditScreen(Order order) {
        this.order = order;
    }

    /** 画面を開く。 */
    public void open() {
        OrderCache.getInstance().put(order);
    }

    /** index 番目（先頭は 0）の明細の数量を変える。 */
    public void changeQuantity(int index, int quantity) {
        order.getItems().get(index).setQuantity(quantity);
    }

    /** 明細を1行足す。 */
    public void addItem(String productName, int quantity) {
        order.addItem(new OrderItem(productName, quantity));
    }

    /** 画面を閉じる。閉じたあとの画面は使わない。 */
    public String close() {
        OrderCache.getInstance().remove(order.getOrderId());
        return order.getOrderId() + "の編集を終えました";
    }
}
