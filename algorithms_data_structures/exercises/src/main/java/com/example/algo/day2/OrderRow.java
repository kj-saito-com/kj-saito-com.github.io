package com.example.algo.day2;

/**
 * 注文一覧の1行。演習3で使う（このファイルは変更しない）。
 *
 * @param orderId   注文番号
 * @param cancelled キャンセルされた注文なら true
 */
public record OrderRow(String orderId, boolean cancelled) {
}
