package com.example.objmem.day5;

/**
 * 注文ファイルの1行（このファイルは変更しない）。
 *
 * @param lineNumber  何行目か
 * @param productName 商品名（書かれていないときは空の文字列。null は渡さない）
 * @param quantity    数量
 */
public record OrderRow(int lineNumber, String productName, int quantity) {
}
