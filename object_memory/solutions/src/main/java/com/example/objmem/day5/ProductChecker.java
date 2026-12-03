package com.example.objmem.day5;

/**
 * 商品名が書かれているかを調べる。
 */
public class ProductChecker {

    private final ErrorList errors;

    /**
     * @param errors 見つけたエラーを足す入れ物
     */
    public ProductChecker(ErrorList errors) {
        this.errors = errors;
    }

    /** 1行を調べ、間違いがあればエラーの入れ物に足す。 */
    public void check(OrderRow row) {
        if (row.productName().isBlank()) {
            errors.add(row.lineNumber(), "商品名がありません");
        }
    }
}
