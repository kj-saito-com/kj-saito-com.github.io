package com.example.algo.day10;

/**
 * 会員の表の1行。演習3で使う（このファイルは変更しない）。
 *
 * @param memberId 会員 ID（主キーなので重ならない）
 * @param name     会員の名前
 */
public record Member(String memberId, String name) {
}
