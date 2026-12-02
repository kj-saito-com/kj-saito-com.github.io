package com.example.algo.day1;

/**
 * 注文。演習2で使う（このファイルは変更しない）。
 *
 * @param orderId  注文番号（例：O-00001）
 * @param memberId 注文した会員の会員ID（例：M-00042）
 */
public record Order(String orderId, String memberId) {
}
