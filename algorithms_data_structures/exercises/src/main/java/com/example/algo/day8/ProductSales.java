package com.example.algo.day8;

import java.util.Objects;

/**
 * 商品1つの売上。演習3-2 で使う（このファイルは変更しない）。
 *
 * @param productCode 商品コード（重ならない）
 * @param amount      売上の合計（円）
 */
public record ProductSales(String productCode, int amount) {

    public ProductSales {
        Objects.requireNonNull(productCode, "商品コードに null は渡せません");
    }
}
