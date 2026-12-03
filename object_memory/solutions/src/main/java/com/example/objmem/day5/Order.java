package com.example.objmem.day5;

/**
 * 受け付けた注文1件（このファイルは変更しない）。
 *
 * @param orderId     注文番号
 * @param productName 商品名
 * @param route       受け付けた窓口（Web・電話）
 */
public record Order(String orderId, String productName, String route) {

    @Override
    public String toString() {
        return orderId + " " + productName + "（" + route + "）";
    }
}
