package com.example.algo.day10;

import java.util.List;

/**
 * 夜間処理の結果（このファイルは変更しない）。
 *
 * @param memberTotals 会員ごとの、金額の合計
 * @param shippingFee  送料の合計（円）
 * @param shipments    便ごとの、注文番号のリスト
 * @param topOrders    金額の大きい注文
 * @param csv          注文の一覧の CSV
 */
public record NightlyResult(List<MemberTotal> memberTotals, long shippingFee, List<List<String>> shipments,
        List<SalesOrder> topOrders, String csv) {
}
