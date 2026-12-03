package com.example.algo.day4;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 演習3-2：売上を「店舗と商品の組」ごとに合計する。
 */
public class SalesSummary {

    /**
     * 売上を、店舗と商品の組ごとに合計して返す。
     * 返す Map を順に見ると、sales に最初に出てきた組から順に並んでいる。sales は変更しない。
     *
     * @param sales 売上の一覧（DB から ORDER BY で販売日時の順に取ったもの）
     */
    public Map<SalesKey, Long> totalByKey(List<Sale> sales) {
        // LinkedHashMap は、キーを最初に入れた順を覚えている（HashMap は覚えていない）
        Map<SalesKey, Long> totals = new LinkedHashMap<>();
        for (Sale sale : sales) {
            // merge：キーがなければ金額をそのまま入れ、あれば今の値に足す。
            // 合計は int の上限（約21億）を超えることがあるので、long で足す
            totals.merge(new SalesKey(sale.storeId(), sale.productCode()), (long) sale.amount(), Long::sum);
        }
        return totals;
    }
}
