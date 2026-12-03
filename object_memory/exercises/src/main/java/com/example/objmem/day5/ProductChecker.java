package com.example.objmem.day5;

/**
 * 商品名が書かれているかを調べる。
 */
public class ProductChecker {

    // TODO: 演習1 エラーの入れ物を自分で作らず、コンストラクタで受け取るように直す
    private final ErrorList errors = new ErrorList();

    /** 1行を調べ、間違いがあればエラーの入れ物に足す。 */
    public void check(OrderRow row) {
        if (row.productName().isBlank()) {
            errors.add(row.lineNumber(), "商品名がありません");
        }
    }
}
