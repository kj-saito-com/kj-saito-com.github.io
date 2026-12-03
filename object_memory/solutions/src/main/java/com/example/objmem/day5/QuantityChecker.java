package com.example.objmem.day5;

/**
 * 数量が1以上かを調べる。
 */
public class QuantityChecker {

    private final ErrorList errors;

    /**
     * @param errors 見つけたエラーを足す入れ物
     */
    public QuantityChecker(ErrorList errors) {
        this.errors = errors;
    }

    /** 1行を調べ、間違いがあればエラーの入れ物に足す。 */
    public void check(OrderRow row) {
        if (row.quantity() < 1) {
            errors.add(row.lineNumber(), "数量は1以上にしてください");
        }
    }
}
