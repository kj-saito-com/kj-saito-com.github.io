package com.example.algo.day7;

import java.time.LocalDate;
import java.util.Objects;

/**
 * 発送する注文1件。演習2・4で使う（このファイルは変更しない）。
 *
 * @param orderNo  注文番号（重ならない）
 * @param amount   金額（円）
 * @param shipDate 発送予定日。まだ決まっていなければ null
 */
public record DeliveryOrder(String orderNo, int amount, LocalDate shipDate) {

    public DeliveryOrder {
        Objects.requireNonNull(orderNo, "注文番号に null は渡せません");
    }
}
