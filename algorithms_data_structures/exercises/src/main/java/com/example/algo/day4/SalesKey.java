package com.example.algo.day4;

import java.util.Objects;

/**
 * 演習3-1：「店舗と商品の組」を表すキー。Map のキーとして使う。
 * 店舗コードと商品コードが両方とも同じなら、別のインスタンスでも同じキーとみなす。
 */
public final class SalesKey {

    private final String storeId;
    private final String productCode;

    /** 店舗コードと商品コードに null は渡せない（NullPointerException を投げる） */
    public SalesKey(String storeId, String productCode) {
        this.storeId = Objects.requireNonNull(storeId, "店舗コードに null は渡せません");
        this.productCode = Objects.requireNonNull(productCode, "商品コードに null は渡せません");
    }

    public String getStoreId() {
        return storeId;
    }

    public String getProductCode() {
        return productCode;
    }

    // TODO: 演習3-1 equals と hashCode を書く（Eclipse の自動生成は使わずに書く）。
    //       equals は、storeId と productCode が両方とも同じときだけ true を返す。
    //       hashCode は、Objects.hash(storeId, productCode) で計算する。

    @Override
    public String toString() {
        return storeId + "/" + productCode;
    }
}
