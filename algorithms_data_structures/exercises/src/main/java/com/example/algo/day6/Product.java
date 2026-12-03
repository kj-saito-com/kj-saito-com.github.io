package com.example.algo.day6;

import java.util.Objects;

/**
 * 商品。演習2・演習4で使う（このファイルは変更しない）。
 *
 * @param code  商品コード（例：P-0000012）。商品ごとに違い、重ならない
 * @param name  商品名
 * @param price 価格（円）
 */
public record Product(String code, String name, int price) {

    public Product {
        Objects.requireNonNull(code, "商品コードに null は渡せません");
        Objects.requireNonNull(name, "商品名に null は渡せません");
    }
}
