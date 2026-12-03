package com.example.objmem.day5;

/**
 * 数量が1以上かを調べる。
 */
public class QuantityChecker {

    // TODO: 演習1 エラーの入れ物を自分で作らず、コンストラクタで受け取るように直す
    private final ErrorList errors = new ErrorList();

    /** 1行を調べ、間違いがあればエラーの入れ物に足す。 */
    public void check(OrderRow row) {
        if (row.quantity() < 1) {
            errors.add(row.lineNumber(), "数量は1以上にしてください");
        }
    }
}
