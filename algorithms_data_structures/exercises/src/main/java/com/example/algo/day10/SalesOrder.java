package com.example.algo.day10;

import java.util.Objects;

/**
 * 受け付けた注文1件（このファイルは変更しない）。
 * 注文番号と会員 ID に使う文字は、半角の英数字とハイフンだけ（カンマや改行は入らない）。
 *
 * @param orderNo  注文番号
 * @param memberId 注文した会員の会員 ID
 * @param amount   金額（円。0以上）
 */
public record SalesOrder(String orderNo, String memberId, int amount) {

    public SalesOrder {
        Objects.requireNonNull(orderNo, "注文番号に null は渡せません");
        Objects.requireNonNull(memberId, "会員 ID に null は渡せません");
    }
}
